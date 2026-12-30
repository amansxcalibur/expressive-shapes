import math
import cmath
from dataclasses import dataclass

from .bezier_geometry import Cubic, Point

_MAX_EASE = math.radians(70)  # one cubic can't follow a longer ease
_MIN_TURN = 1e-3  # flatter corners (and full U-turns) stay sharp
_TINY = 1e-9  # share of the perimeter that counts as nothing


@dataclass
class CornerRounding:
    """
    Defines how a corner is rounded.

    Attributes:
        radius: The radius of the corner's circular arc before smoothing. Corners
            that don't fit are made smaller.
        smoothing: Controls the transition from a circular arc (0) to a
            fully eased corner (1), producing a squircle-like shape.
    """

    radius: float = 0.0
    smoothing: float = 0.0


def round_corners(
    vertices: list[Point], roundings: list[CornerRounding]
) -> list[tuple[list[Cubic], bool]]:
    z = [complex(p.x, p.y) for p in vertices]
    n = len(z)
    edges = [z[(i + 1) % n] - z[i] for i in range(n)]
    lengths = [abs(e) for e in edges]
    tiny = _TINY * sum(lengths)
    winding = sum((z[i].conjugate() * z[(i + 1) % n]).imag for i in range(n))

    turns, shapes = [], []
    for i in range(n):
        has_edges = lengths[i - 1] > tiny and lengths[i] > tiny
        turn = cmath.phase(edges[i] / edges[i - 1]) if has_edges else 0.0
        can_round = (
            roundings[i].radius > 0 and _MIN_TURN < abs(turn) < math.pi - _MIN_TURN
        )
        turns.append(turn)
        shapes.append(
            _CornerShape(abs(turn), roundings[i].smoothing) if can_round else None
        )

    wanted = [r.radius * s.reach if s else 0.0 for r, s in zip(roundings, shapes)]
    cuts = _share_edges(wanted, lengths)

    corners = []
    for i, shape in enumerate(shapes):
        is_spike = abs(turns[i]) >= math.pi - _MIN_TURN
        is_convex = is_spike or turns[i] * winding >= 0
        if shape is None or cuts[i] <= tiny:
            tip = vertices[i]
            corners.append(([Cubic(tip, tip, tip, tip)], is_convex))
            continue

        heading = edges[i - 1] / lengths[i - 1]
        start = z[i] - heading * cuts[i]
        step = heading * cuts[i] / shape.reach
        curves = []
        for curve in shape.get_curves():
            if turns[i] < 0:
                curve = [w.conjugate() for w in curve]
            placed = [start + step * w for w in curve]
            curves.append(Cubic(*(Point(w.real, w.imag) for w in placed)))
        corners.append((curves, is_convex))
    return corners


def _share_edges(wanted: list[float], edges: list[float]) -> list[float]:
    # corners grow together until they get what they want or bump into a neighbour
    n = len(wanted)
    given = [None if w > 0 else 0.0 for w in wanted]
    while None in given:
        stops = {i: 1.0 for i in range(n) if given[i] is None}
        for i, length in enumerate(edges):
            ends = (i, (i + 1) % n)
            growing = [k for k in ends if given[k] is None]
            if growing:
                room = length - sum(given[k] or 0.0 for k in ends)
                share = max(0.0, room / sum(wanted[k] for k in growing))
                for k in growing:
                    stops[k] = min(stops[k], share)
        share = min(stops.values())
        for k, stop in stops.items():
            if stop <= share + 1e-12:
                given[k] = wanted[k] * share
    return given


class _CornerShape:
    # radius 1, starts at 0 heading along +x and turns left

    def __init__(self, turn: float, smoothing: float):
        smoothing = max(0.0, min(1.0, smoothing))
        self.turn = turn
        self.ease = min(smoothing * turn / 2, _MAX_EASE)
        # this power is what makes a fully smoothed square a squircle
        ease_end = _get_ease_end(self.ease, power=1 + smoothing)
        self.center = ease_end + 1j * cmath.exp(1j * self.ease)

        arc_depth = 1 / math.cos(turn / 2) - 1
        depth = self.center.imag / math.cos(turn / 2) - 1
        self.scale = arc_depth / depth
        self.reach = self.scale * (
            self.center.real + self.center.imag * math.tan(turn / 2)
        )

    def get_curves(self) -> list[list[complex]]:
        start, end = self.ease, self.turn - self.ease
        sweep = end - start
        handle = 4 / 3 * math.tan(sweep / 4)
        p0, p3 = self._get_arc_point(start), self._get_arc_point(end)
        arc = [
            p0,
            p0 + handle * cmath.exp(1j * start),
            p3 - handle * cmath.exp(1j * end),
            p3,
        ]
        if self.ease < 1e-6:
            return [self._scale(arc)]

        # handle2 sits where the edge meets the arc's tangent, so the bend starts at 0
        to_arc = p0.imag / math.sin(self.ease)
        handle2 = p0.real - to_arc * math.cos(self.ease)
        # handle1 is solved so the bend ends equal to the arc's
        bend = 1.0
        if sweep > 1e-4:
            bend = 2 / 3 * (1 - math.cos(sweep) - handle * math.sin(sweep)) / handle**2
        handle1 = handle2 - 1.5 * bend * to_arc**2 / math.sin(self.ease)
        ease_in = [0j, complex(handle1), complex(handle2), p0]

        mirror = cmath.exp(1j * self.turn)
        exit_point = p3 + p0.conjugate() * mirror
        ease_out = [exit_point - w.conjugate() * mirror for w in reversed(ease_in)]
        return [self._scale(curve) for curve in (ease_in, arc, ease_out)]

    def _get_arc_point(self, heading: float) -> complex:
        return self.center - 1j * cmath.exp(1j * heading)

    def _scale(self, curve: list[complex]) -> list[complex]:
        return [self.scale * w for w in curve]


def _get_ease_end(angle: float, power: float) -> complex:
    # power series of a spiral whose bend grows as distance ** power, up to 1
    total = 0j
    term = complex((power + 1) * angle)
    for k in range(16):
        total += term / (k * (power + 1) + 1)
        term *= 1j * angle / (k + 1)
    return total
