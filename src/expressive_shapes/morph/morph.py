from __future__ import annotations

import math
import cmath
from dataclasses import dataclass

from ..geometry.bezier_geometry import Cubic, Point
from ..geometry.rounded_polygon import RoundedPolygon
from .twist import fit_twist, get_centers, get_mover

_MIN_LENGTH = 1e-5  # shorter curves count as points
_SAME_CUT = 1e-4
_SMOOTH_DEGREES = 3.0
_LENGTH_SAMPLES = 16

_MAX_MATCH_DISTANCE = 0.5  # share of the shapes' size
_TURN_STEPS = 24
_TURN_CANDIDATES = 4
_TURN_PENALTY = 0.02  # a bigger turn has to match this much better


class Morph:
    """
    Morphs one shape into another. Create it once and call get_cubics every frame.

    Args:
        start: The shape at progress 0.
        end: The shape at progress 1.
        twist: How far to turn on the way, in radians. Positive is clockwise on
            screen. Leave it out to find the best turn, or use 0 for straight lines.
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
        self._twist = fit_twist(self._pairs) if twist is None else twist
        self._centers = get_centers(self._pairs) if self._pairs else (0j, 0j)
        self._smooth_joints = self._find_smooth_joints()

    def get_cubics(self, progress: float) -> list[Cubic]:
        """Return the outline at progress, where progress is in [0, 1]."""
        move = get_mover(self._centers, progress, self._twist)
        curves = [
            Cubic(
                move(a.p0, b.p0), move(a.p1, b.p1), move(a.p2, b.p2), move(a.p3, b.p3)
            )
            for a, b in self._pairs
        ]
        n = len(curves)
        for i in range(n):
            following = curves[(i + 1) % n]
            curves[(i + 1) % n] = Cubic(
                curves[i].p3, following.p1, following.p2, following.p3
            )
        for i in self._smooth_joints:
            _align_handles(curves, i, (i + 1) % n)
        return curves

    def _find_smooth_joints(self) -> list[int]:
        starts = [a for a, _ in self._pairs]
        ends = [b for _, b in self._pairs]
        return [
            i
            for i in range(len(self._pairs))
            if _is_smooth_at(starts, i) and _is_smooth_at(ends, i)
        ]


def _build_pairs(
    start: RoundedPolygon, end: RoundedPolygon, twist: float | None
) -> list[tuple[Cubic, Cubic]]:
    corners_a, corners_b = _get_corners(start), _get_corners(end)
    max_distance = _MAX_MATCH_DISTANCE * _get_size(start, end)
    if twist is None:
        matches = _match_best_turn(corners_a, corners_b, max_distance)
    else:
        matches = _match_corners(corners_a, corners_b, max_distance, twist)

    if not matches:
        xs = _clean(start.get_cubics())
        ys = _start_nearest(_clean(end.get_cubics()), xs)
        anchor_x = xs[0].p0 if xs else Point(0.0, 0.0)
        anchor_y = ys[0].p0 if ys else Point(0.0, 0.0)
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
    curves: list[Cubic]
    before_apex: list[Cubic]
    after_apex: list[Cubic]
    edge: Cubic
    apex: Point
    is_convex: bool


def _get_corners(polygon: RoundedPolygon) -> list[_Corner]:
    corners = []
    for (curves, is_convex), edge in zip(polygon._corners, polygon._edges):
        mid = len(curves) // 2
        first_half, second_half = curves[mid].split(0.5)
        corners.append(
            _Corner(
                curves=curves,
                before_apex=[*curves[:mid], first_half],
                after_apex=[second_half, *curves[mid + 1 :]],
                edge=edge,
                apex=first_half.p3,
                is_convex=is_convex,
            )
        )
    return corners


def _get_size(*polygons: RoundedPolygon) -> float:
    points = [
        p for s in polygons for c in s.get_cubics() for p in (c.p0, c.p1, c.p2, c.p3)
    ]
    xs, ys = [p.x for p in points], [p.y for p in points]
    return math.hypot(max(xs) - min(xs), max(ys) - min(ys)) or 1.0


def _match_best_turn(
    a: list[_Corner], b: list[_Corner], max_distance: float
) -> list[tuple[int, int]]:
    za, zb = _get_apexes(a), _get_apexes(b)
    center_a, center_b = sum(za) / len(za), sum(zb) / len(zb)
    limit = max_distance**2
    perfect = limit * min(len(a), len(b))

    def get_rough_score(angle: float) -> float:
        total = 0.0
        for z, corner in zip(_turn_onto(za, zb, angle), a):
            total += max(
                (
                    limit - abs(z - w) ** 2
                    for w, c in zip(zb, b)
                    if c.is_convex == corner.is_convex
                ),
                default=0.0,
            )
        return total / (limit * len(a)) - _TURN_PENALTY * angle**2

    best_score, best_pairs = _align_corners(a, b, max_distance, za)
    best_score /= perfect

    angles = [
        2 * math.pi * k / _TURN_STEPS - math.pi for k in range(1, _TURN_STEPS + 1)
    ]
    for angle in sorted(angles, key=get_rough_score, reverse=True)[:_TURN_CANDIDATES]:
        for _ in range(2):  # second round uses the turn the first one found
            apexes = _turn_onto(za, zb, angle)
            score, pairs = _align_corners(a, b, max_distance, apexes)
            score = score / perfect - _TURN_PENALTY * angle**2
            if score > best_score + 1e-9:
                best_score, best_pairs = score, pairs
            fit = sum(
                (zb[j] - center_b) * (za[i] - center_a).conjugate() for i, j in pairs
            )
            if abs(fit) < 1e-12:
                break
            angle = cmath.phase(fit)
    return best_pairs


def _match_corners(
    a: list[_Corner], b: list[_Corner], max_distance: float, twist: float
) -> list[tuple[int, int]]:
    apexes = _turn_onto(_get_apexes(a), _get_apexes(b), twist)
    return _align_corners(a, b, max_distance, apexes)[1]


def _get_apexes(corners: list[_Corner]) -> list[complex]:
    return [complex(c.apex.x, c.apex.y) for c in corners]


def _turn_onto(za: list[complex], zb: list[complex], angle: float) -> list[complex]:
    # turns za around its center and puts it on top of zb
    center_a, center_b = sum(za) / len(za), sum(zb) / len(zb)
    r = cmath.exp(1j * angle)
    return [(z - center_a) * r + center_b for z in za]


def _align_corners(
    a: list[_Corner], b: list[_Corner], max_distance: float, apexes: list[complex]
) -> tuple[float, list[tuple[int, int]]]:
    # sequence alignment, once for every corner of b it could start from
    n, m = len(a), len(b)
    limit = max_distance**2
    scores = []
    for ca, apex in zip(a, apexes):
        row = []
        for cb in b:
            dx, dy = apex.real - cb.apex.x, apex.imag - cb.apex.y
            is_same_kind = ca.is_convex == cb.is_convex
            row.append(limit - (dx * dx + dy * dy) if is_same_kind else -1.0)
        scores.append(row)

    best_score, best_pairs = 0.0, []
    for shift in range(m):
        totals = [[0.0] * (m + 1) for _ in range(n + 1)]
        moves = [[""] * (m + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            row, above = totals[i], totals[i - 1]
            for j in range(1, m + 1):
                best, move = above[j], "skip a"
                if row[j - 1] > best:
                    best, move = row[j - 1], "skip b"
                score = scores[i - 1][(j - 1 + shift) % m]
                if score > 0.0 and above[j - 1] + score > best:
                    best, move = above[j - 1] + score, "match"
                row[j], moves[i][j] = best, move

        if totals[n][m] > best_score:
            best_score, best_pairs = totals[n][m], []
            i, j = n, m
            while i > 0 and j > 0:
                move = moves[i][j]
                if move == "match":
                    best_pairs.append((i - 1, (j - 1 + shift) % m))
                if move != "skip b":
                    i -= 1
                if move != "skip a":
                    j -= 1
            best_pairs.reverse()
    return best_score, best_pairs


def _start_nearest(curves: list[Cubic], target: list[Cubic]) -> list[Cubic]:
    if not curves or not target:
        return curves
    k = min(range(len(curves)), key=lambda i: curves[i].p0.dist_to(target[0].p0))
    return curves[k:] + curves[:k]


def _get_span(corners: list[_Corner], start: int, stop: int) -> list[Cubic]:
    # apex to apex, all the way around when start == stop
    n = len(corners)
    curves = [*corners[start].after_apex, corners[start].edge]
    i = (start + 1) % n
    while i != stop:
        curves += [*corners[i].curves, corners[i].edge]
        i = (i + 1) % n
    return _clean(curves + corners[stop].before_apex)


def _pair_curves(
    xs: list[Cubic], ys: list[Cubic], x_anchor: Point, y_anchor: Point
) -> list[tuple[Cubic, Cubic]]:
    # cuts both runs at each other's joints, measured along the outline
    if not xs:
        return [(Cubic(x_anchor, x_anchor, x_anchor, x_anchor), y) for y in ys]
    if not ys:
        return [(x, Cubic(y_anchor, y_anchor, y_anchor, y_anchor)) for x in xs]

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
            pairs.append((x.cubic, y.cubic))
            return pairs

        is_same_cut = abs(end_x - end_y) < _SAME_CUT
        take_x = not is_last_x and (is_last_y or is_same_cut or end_x < end_y)
        take_y = not is_last_y and (is_last_x or is_same_cut or end_y < end_x)

        if take_x and take_y:
            pairs.append((x.cubic, y.cubic))
        elif take_x:
            head, tail = y.split(
                (end_x - start_y) / (end_y - start_y) if end_y > start_y else 0.0
            )
            pairs.append((x.cubic, head))
            y, start_y = _Measured(tail), end_x
        else:
            head, tail = x.split(
                (end_y - start_x) / (end_x - start_x) if end_x > start_x else 0.0
            )
            pairs.append((head, y.cubic))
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
    def __init__(self, cubic: Cubic):
        self.cubic = cubic
        self.lengths = [0.0]
        previous = cubic.p0
        for i in range(1, _LENGTH_SAMPLES + 1):
            point = cubic.point_at(i / _LENGTH_SAMPLES)
            self.lengths.append(self.lengths[-1] + previous.dist_to(point))
            previous = point
        self.length = self.lengths[-1]

    def split(self, fraction: float) -> tuple[Cubic, Cubic]:
        return self.cubic.split(self._get_t(fraction * self.length))

    def _get_t(self, length: float) -> float:
        if length <= 0.0:
            return 0.0
        for i in range(1, len(self.lengths)):
            before, after = self.lengths[i - 1], self.lengths[i]
            if after >= length:
                return (i - 1 + (length - before) / (after - before)) / _LENGTH_SAMPLES
        return 1.0


def _clean(curves: list[Cubic]) -> list[Cubic]:
    return [_add_handles(c) for c in curves if not _is_point(c)]


def _add_handles(c: Cubic) -> Cubic:
    # straight lines have their handles on the ends, which would squash the curve they morph into
    if c.p0.dist_to(c.p1) >= _MIN_LENGTH or c.p2.dist_to(c.p3) >= _MIN_LENGTH:
        return c
    p1, p2 = Point.interpolate(c.p0, c.p3, 1 / 3), Point.interpolate(c.p0, c.p3, 2 / 3)
    return Cubic(c.p0, p1, p2, c.p3)


def _is_point(c: Cubic) -> bool:
    return c.p0.dist_to(c.p1) + c.p1.dist_to(c.p2) + c.p2.dist_to(c.p3) <= _MIN_LENGTH


def _is_smooth_at(curves: list[Cubic], i: int) -> bool:
    n = len(curves)
    before = next(
        (curves[i - k] for k in range(n) if not _is_point(curves[i - k])), None
    )
    after = next(
        (
            curves[(i + k) % n]
            for k in range(1, n + 1)
            if not _is_point(curves[(i + k) % n])
        ),
        None,
    )
    if before is None or after is None:
        return False
    u = _get_tangent(before.p3 - p for p in (before.p2, before.p1, before.p0))
    v = _get_tangent(p - after.p0 for p in (after.p1, after.p2, after.p3))
    lengths = u.get_length() * v.get_length()
    if lengths == 0.0:
        return False
    cos = max(-1.0, min(1.0, u.dot_product(v) / lengths))
    return math.degrees(math.acos(cos)) < _SMOOTH_DEGREES


def _get_tangent(candidates) -> Point:
    return next(
        (d for d in candidates if d.get_length() > _MIN_LENGTH), Point(0.0, 0.0)
    )


def _align_handles(curves: list[Cubic], i: int, j: int) -> None:
    joint = curves[i].p3
    handle_in, handle_out = joint - curves[i].p2, curves[j].p1 - joint
    length_in, length_out = handle_in.get_length(), handle_out.get_length()
    if length_in < _MIN_LENGTH or length_out < _MIN_LENGTH:
        return
    direction = (handle_in / length_in + handle_out / length_out).get_direction()
    if direction.get_length() == 0.0:
        return
    c = curves[i]
    curves[i] = Cubic(c.p0, c.p1, joint - direction * length_in, joint)
    d = curves[j]  # same curve as c when the outline has only one
    curves[j] = Cubic(joint, joint + direction * length_out, d.p2, d.p3)
