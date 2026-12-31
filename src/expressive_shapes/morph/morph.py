from __future__ import annotations

import math
import cmath
from bisect import bisect_left
from dataclasses import dataclass
from functools import cached_property

from ..geometry.bezier_geometry import Cubic, Point, get_weights, to_complex
from ..geometry.rounded_polygon import RoundedPolygon
from .twist import fit_twist, get_motion

_MIN_LENGTH = 1e-5  # shorter curves count as points
_SAME_CUT = 1e-4
_SMOOTH_DEGREES = 3.0
_LENGTH_SAMPLES = 16
_SAMPLE_WEIGHTS = [
    get_weights(i / _LENGTH_SAMPLES) for i in range(1, _LENGTH_SAMPLES + 1)
]

_MAX_MATCH_DISTANCE = 0.5  # share of the shapes' size
_TURN_STEPS = 24
_TURN_CANDIDATES = 4
_TURN_PENALTY = 0.02  # a bigger turn has to match this much better

_Curve = tuple[complex, complex, complex, complex]


class Morph:
    """
    Morphs one shape into another. Create it once and call get_cubics every frame.

    Args:
        start: The shape at progress 0.
        end: The shape at progress 1.
        twist: How far to turn on the way, in radians. Positive is clockwise on
            screen. Leave it out to find the best turn, or use 0 for straight lines.
            Turns of up to about 60 degrees look best.

    Raises:
        ValueError: If twist is a full turn (2 * pi) or more, either way.
    """

    def __init__(
        self,
        start: RoundedPolygon,
        end: RoundedPolygon,
        *,
        twist: float | None = None,
    ):
        if twist is not None and abs(twist) >= 2 * math.pi:
            raise ValueError("twist must be less than a full turn (2 * pi)")

        self._pairs = _build_pairs(start, end, twist)
        fitted, self._centers = fit_twist(self._pairs)
        self._twist = fitted if twist is None else twist
        self._smooth_joints = _get_smooth_joints(self._pairs)

    def get_cubics(self, progress: float) -> list[Cubic]:
        """
        Return the outline partway through the morph.

        Args:
            progress: How far the morph is, from 0 at start to 1 at end.

        Returns:
            The curves in order. Each one starts where the one before it ends.
        """
        if not self._pairs:
            return []
        w_start, w_end, offset = get_motion(self._centers, progress, self._twist)
        leaving, arriving, ends = [], [], []
        for (_, a1, a2, a3), (_, b1, b2, b3) in self._pairs:
            leaving.append(w_start * a1 + w_end * b1 + offset)
            arriving.append(w_start * a2 + w_end * b2 + offset)
            ends.append(w_start * a3 + w_end * b3 + offset)
        for i in self._smooth_joints:
            _align_handles(leaving, arriving, ends, i)

        joints = [_to_point(z) for z in ends]
        return [
            Cubic(joints[i - 1], _to_point(p1), _to_point(p2), joints[i])
            for i, (p1, p2) in enumerate(zip(leaving, arriving))
        ]


def _build_pairs(
    start: RoundedPolygon, end: RoundedPolygon, twist: float | None
) -> list[tuple[_Curve, _Curve]]:
    corners_a, corners_b = _get_corners(start), _get_corners(end)
    max_distance = _MAX_MATCH_DISTANCE * _get_size(start, end)
    if twist is None:
        matches = _match_best_turn(corners_a, corners_b, max_distance)
    else:
        matches = _match_corners(corners_a, corners_b, max_distance, twist)

    if not matches:
        xs = _clean([to_complex(c) for c in start.get_cubics()])
        ys = _start_nearest(_clean([to_complex(c) for c in end.get_cubics()]), xs)
        anchor_x = xs[0][0] if xs else 0j
        anchor_y = ys[0][0] if ys else 0j
        return _pair_curves(xs, ys, anchor_x, anchor_y)

    pairs = []
    for k, (i, j) in enumerate(matches):
        next_i, next_j = matches[(k + 1) % len(matches)]
        pairs += _pair_curves(
            _get_span(corners_a, i, next_i),
            _get_span(corners_b, j, next_j),
            corners_a[i].apex,
            corners_b[j].apex,
        )
    return pairs


@dataclass
class _Corner:
    curves: list[_Curve]
    before_apex: list[_Curve]
    after_apex: list[_Curve]
    edge: _Curve
    apex: complex
    is_convex: bool


def _get_corners(polygon: RoundedPolygon) -> list[_Corner]:
    corners = []
    for (cubics, is_convex), edge in zip(polygon._corners, polygon._edges):
        curves = [to_complex(c) for c in cubics]
        mid = len(curves) // 2
        first_half, second_half = _split(curves[mid], 0.5)
        corners.append(
            _Corner(
                curves=curves,
                before_apex=[*curves[:mid], first_half],
                after_apex=[second_half, *curves[mid + 1 :]],
                edge=to_complex(edge),
                apex=first_half[3],
                is_convex=is_convex,
            )
        )
    return corners


def _split(curve: _Curve, t: float) -> tuple[_Curve, _Curve]:
    p0, p1, p2, p3 = curve
    p01, p12, p23 = p0 + (p1 - p0) * t, p1 + (p2 - p1) * t, p2 + (p3 - p2) * t
    p012, p123 = p01 + (p12 - p01) * t, p12 + (p23 - p12) * t
    middle = p012 + (p123 - p012) * t
    return (p0, p01, p012, middle), (middle, p123, p23, p3)


def _get_size(*polygons: RoundedPolygon) -> float:
    points = [
        p for s in polygons for c in s.get_cubics() for p in (c.p0, c.p1, c.p2, c.p3)
    ]
    xs, ys = [p.x for p in points], [p.y for p in points]
    return math.hypot(max(xs) - min(xs), max(ys) - min(ys)) or 1.0


def _match_best_turn(
    a: list[_Corner], b: list[_Corner], max_distance: float
) -> list[tuple[int, int]]:
    za, zb = [c.apex for c in a], [c.apex for c in b]
    center_a, center_b = sum(za) / len(za), sum(zb) / len(zb)
    limit = max_distance**2
    perfect = limit * min(len(a), len(b))

    apexes_by_kind = {
        kind: [w for w, c in zip(zb, b) if c.is_convex == kind]
        for kind in (True, False)
    }

    def get_rough_score(angle: float) -> float:
        total = 0.0
        for z, corner in zip(_turn_onto(za, zb, angle), a):
            apexes = apexes_by_kind[corner.is_convex]
            if apexes:
                total += limit - min([abs(z - w) for w in apexes]) ** 2
        return total / (limit * len(a)) - _TURN_PENALTY * angle**2

    best_score, best_pairs = _align_corners(a, b, max_distance, za)
    best_score /= perfect
    fitted_angles = set()

    angles = [
        2 * math.pi * k / _TURN_STEPS - math.pi for k in range(1, _TURN_STEPS + 1)
    ]
    for angle in sorted(angles, key=get_rough_score, reverse=True)[:_TURN_CANDIDATES]:
        for is_last in (False, True):  # second round uses the turn the first one found
            penalty = _TURN_PENALTY * angle**2
            needed = (best_score + penalty) * perfect if is_last else 0.0
            apexes = _turn_onto(za, zb, angle)
            score, pairs = _align_corners(a, b, max_distance, apexes, needed)
            score = score / perfect - penalty
            if score > best_score + 1e-9:
                best_score, best_pairs = score, pairs
            if is_last:
                break
            fit = sum(
                (zb[j] - center_b) * (za[i] - center_a).conjugate() for i, j in pairs
            )
            if abs(fit) < 1e-12:
                break
            angle = cmath.phase(fit)
            if angle in fitted_angles:
                break
            fitted_angles.add(angle)
    return best_pairs


def _match_corners(
    a: list[_Corner], b: list[_Corner], max_distance: float, twist: float
) -> list[tuple[int, int]]:
    apexes = _turn_onto([c.apex for c in a], [c.apex for c in b], twist)
    return _align_corners(a, b, max_distance, apexes)[1]


def _turn_onto(za: list[complex], zb: list[complex], angle: float) -> list[complex]:
    # turns za around its center and puts it on top of zb
    center_a, center_b = sum(za) / len(za), sum(zb) / len(zb)
    r = cmath.exp(1j * angle)
    return [(z - center_a) * r + center_b for z in za]


def _align_corners(
    a: list[_Corner],
    b: list[_Corner],
    max_distance: float,
    apexes: list[complex],
    needed: float = 0.0,
) -> tuple[float, list[tuple[int, int]]]:
    # sequence alignment, from whichever corner of b scores best. Gives up below needed
    m = len(b)
    limit = max_distance**2
    targets = [(j, c.apex.real, c.apex.imag, c.is_convex) for j, c in enumerate(b)]
    near = []  # for each corner of a, the corners of b it could match, twice around
    for corner, apex in zip(a, apexes):
        x, y, is_convex = apex.real, apex.imag, corner.is_convex
        row = [
            (j, score)
            for j, bx, by, kind in targets
            if kind == is_convex
            and (score := limit - ((x - bx) * (x - bx) + (y - by) * (y - by))) > 0.0
        ]
        near.append(row + [(j + m, score) for j, score in row])

    best_score, best_shift, best_table = 0.0, 0, []
    bounds = [math.inf] * m  # the most each shift could score
    for shift in range(m):
        if bounds[shift] <= best_score or bounds[shift] < needed:
            continue
        table = _get_totals(near, shift, 2 * m - 1)
        totals = table[-1]
        if totals[m] > best_score:
            best_score, best_shift, best_table = totals[m], shift, table
        # a longer run of b can only score more
        for later, total in enumerate(totals[m:], shift):
            bounds[later] = min(bounds[later], total)

    matches = [(i, (j + best_shift) % m) for i, j in _trace_matches(best_table, m)]
    return best_score, matches


def _get_totals(
    near: list[list[tuple[int, float]]], start: int, stop: int
) -> list[list[float]]:
    # the best score for the first i corners of a against each length of b[start:stop]
    totals = [0.0] * (stop - start + 1)
    table = [totals]
    for row in near:
        previous, totals, best = totals, totals[:], 0.0
        for j, score in row[bisect_left(row, (start,)) : bisect_left(row, (stop,))]:
            k = j - start
            total = previous[k] + score
            if total > best and total > previous[k + 1]:
                best = total
                end = bisect_left(previous, total, k + 1)
                totals[k + 1 : end] = [total] * (end - k - 1)
        table.append(totals)
    return table


def _trace_matches(table: list[list[float]], m: int) -> list[tuple[int, int]]:
    matches = []
    i, j = len(table) - 1, m
    while i > 0 and j > 0:
        total = table[i][j]
        if total == table[i - 1][j]:
            i -= 1
        elif total == table[i][j - 1]:
            j -= 1
        else:
            i, j = i - 1, j - 1
            matches.append((i, j))
    matches.reverse()
    return matches


def _start_nearest(curves: list[_Curve], target: list[_Curve]) -> list[_Curve]:
    if not curves or not target:
        return curves
    k = min(range(len(curves)), key=lambda i: abs(curves[i][0] - target[0][0]))
    return curves[k:] + curves[:k]


def _get_span(corners: list[_Corner], start: int, stop: int) -> list[_Curve]:
    # apex to apex, all the way around when start == stop
    n = len(corners)
    curves = [*corners[start].after_apex, corners[start].edge]
    i = (start + 1) % n
    while i != stop:
        curves += [*corners[i].curves, corners[i].edge]
        i = (i + 1) % n
    return _clean(curves + corners[stop].before_apex)


def _pair_curves(
    xs: list[_Curve], ys: list[_Curve], x_anchor: complex, y_anchor: complex
) -> list[tuple[_Curve, _Curve]]:
    # cuts both runs at each other's joints, measured along the outline
    if not xs:
        return [((x_anchor,) * 4, y) for y in ys]
    if not ys:
        return [(x, (y_anchor,) * 4) for x in xs]

    mx, my = [_Measured(c) for c in xs], [_Measured(c) for c in ys]
    total_x = sum(m.length for m in mx) or 1.0
    total_y = sum(m.length for m in my) or 1.0

    pairs = []
    ix = iy = 0
    x, y = mx[0], my[0]
    start_x = start_y = 0.0
    end_x, end_y = x.length / total_x, y.length / total_y

    while True:
        is_last_x, is_last_y = ix == len(mx) - 1, iy == len(my) - 1
        if is_last_x and is_last_y:
            pairs.append((x.curve, y.curve))
            return pairs

        is_same_cut = abs(end_x - end_y) < _SAME_CUT
        take_x = not is_last_x and (is_last_y or is_same_cut or end_x < end_y)
        take_y = not is_last_y and (is_last_x or is_same_cut or end_y < end_x)

        if take_x and take_y:
            pairs.append((x.curve, y.curve))
        elif take_x:
            head, tail = y.split(
                (end_x - start_y) / (end_y - start_y) if end_y > start_y else 0.0
            )
            pairs.append((x.curve, head))
            y, start_y = _Measured(tail), end_x
        else:
            head, tail = x.split(
                (end_y - start_x) / (end_x - start_x) if end_x > start_x else 0.0
            )
            pairs.append((head, y.curve))
            x, start_x = _Measured(tail), end_y

        if take_x:
            ix += 1
            x, start_x = mx[ix], end_x
            end_x += x.length / total_x
        if take_y:
            iy += 1
            y, start_y = my[iy], end_y
            end_y += y.length / total_y


class _Measured:
    def __init__(self, curve: _Curve):
        self.curve = curve

    @cached_property
    def lengths(self) -> list[float]:
        p0, p1, p2, p3 = self.curve
        length, previous = 0.0, p0
        lengths = [length]
        for w0, w1, w2, w3 in _SAMPLE_WEIGHTS:
            point = p0 * w0 + p1 * w1 + p2 * w2 + p3 * w3
            length += abs(point - previous)
            lengths.append(length)
            previous = point
        return lengths

    @property
    def length(self) -> float:
        return self.lengths[-1]

    def split(self, fraction: float) -> tuple[_Curve, _Curve]:
        return _split(self.curve, self._get_t(fraction * self.length))

    def _get_t(self, length: float) -> float:
        if length <= 0.0:
            return 0.0
        for i in range(1, len(self.lengths)):
            before, after = self.lengths[i - 1], self.lengths[i]
            if after >= length:
                return (i - 1 + (length - before) / (after - before)) / _LENGTH_SAMPLES
        return 1.0


def _clean(curves: list[_Curve]) -> list[_Curve]:
    return [_add_handles(c) for c in curves if not _is_point(c)]


def _add_handles(curve: _Curve) -> _Curve:
    # straight lines have their handles on the ends, which would squash the curve they morph into
    p0, p1, p2, p3 = curve
    if abs(p1 - p0) >= _MIN_LENGTH or abs(p3 - p2) >= _MIN_LENGTH:
        return curve
    return p0, p0 + (p3 - p0) * (1 / 3), p0 + (p3 - p0) * (2 / 3), p3


def _is_point(curve: _Curve) -> bool:
    p0, p1, p2, p3 = curve
    return abs(p1 - p0) + abs(p2 - p1) + abs(p3 - p2) <= _MIN_LENGTH


def _get_smooth_joints(pairs: list[tuple[_Curve, _Curve]]) -> list[int]:
    joints = set(range(len(pairs)))
    for curves in zip(*pairs):
        joints &= _get_smooth_ends(curves)
    return sorted(joints)


def _get_smooth_ends(curves: tuple[_Curve, ...]) -> set[int]:
    solid = [i for i, c in enumerate(curves) if not _is_point(c)]
    ends = set()
    for i, following in zip(solid, solid[1:] + solid[:1]):
        if _is_smooth_between(curves[i], curves[following]):
            # points in between belong to the same joint
            gap = (following - i) % len(curves) or len(curves)
            ends.update((i + k) % len(curves) for k in range(gap))
    return ends


def _is_smooth_between(before: _Curve, after: _Curve) -> bool:
    end, start = before[3], after[0]
    u = next((end - p for p in before[2::-1] if abs(end - p) > _MIN_LENGTH), 0j)
    v = next((p - start for p in after[1:] if abs(p - start) > _MIN_LENGTH), 0j)
    lengths = abs(u) * abs(v)
    if lengths == 0.0:
        return False
    cos = max(-1.0, min(1.0, (u.conjugate() * v).real / lengths))
    return math.degrees(math.acos(cos)) < _SMOOTH_DEGREES


def _align_handles(
    leaving: list[complex], arriving: list[complex], ends: list[complex], i: int
) -> None:
    joint, following = ends[i], (i + 1) % len(ends)
    handle_in, handle_out = joint - arriving[i], leaving[following] - joint
    length_in, length_out = abs(handle_in), abs(handle_out)
    if length_in < _MIN_LENGTH or length_out < _MIN_LENGTH:
        return
    direction = handle_in / length_in + handle_out / length_out
    size = abs(direction)
    if size == 0.0:
        return
    direction /= size
    arriving[i] = joint - direction * length_in
    leaving[following] = joint + direction * length_out


def _to_point(z: complex) -> Point:
    return Point(z.real, z.imag)
