from itertools import pairwise
from collections.abc import Iterable

from .bezier_geometry import Cubic, Point, get_weights, to_complex
from .corner_rounding import CornerRounding, round_corners

_CENTER_SAMPLES = 16
_CENTER_WEIGHTS = [get_weights(i / _CENTER_SAMPLES) for i in range(_CENTER_SAMPLES + 1)]


class RoundedPolygon:
    """
    A polygon with rounded corners.

    Args:
        points: The corners in order, each as ((x, y), CornerRounding).

    Raises:
        ValueError: If there are fewer than 3 points.
    """

    def __init__(self, points: Iterable[tuple[tuple[float, float], CornerRounding]]):
        vertices, roundings = [], []
        for (x, y), rounding in points:
            vertices.append(Point(x, y))
            roundings.append(rounding)
        if len(vertices) < 3:
            raise ValueError("a polygon needs at least 3 points")

        # (curves, is_convex) for each corner, and the edge that follows it
        self._corners = round_corners(vertices, roundings)
        self._edges = []
        for i, (curves, _) in enumerate(self._corners):
            start = curves[-1].p3
            end = self._corners[(i + 1) % len(vertices)][0][0].p0
            self._edges.append(Cubic(start, start, end, end))

    def get_cubics(self) -> list[Cubic]:
        """
        Return the outline as a closed loop of cubics.

        Returns:
            The curves in order. Each one starts where the one before it ends.
        """
        cubics = []
        for (curves, _), edge in zip(self._corners, self._edges):
            cubics += [*curves, edge]
        return cubics

    def get_center(self) -> Point:
        """Return the center of the shape's area."""
        points = []
        for curves, _ in self._corners:
            for c in curves:
                p0, p1, p2, p3 = to_complex(c)
                points += [
                    p0 * w0 + p1 * w1 + p2 * w2 + p3 * w3
                    for w0, w1, w2, w3 in _CENTER_WEIGHTS
                ]
        origin = points[0]
        area, center = 0.0, 0j
        for point, following in pairwise([*points, origin]):
            u, v = point - origin, following - origin
            cross = (u.conjugate() * v).imag
            area += cross
            center += (u + v) * cross
        if area:
            origin += center / (3 * area)
        return Point(origin.real, origin.imag)
