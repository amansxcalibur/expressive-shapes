from itertools import pairwise

from .bezier_geometry import Cubic, Point
from .corner_rounding import round_corners

_CENTER_SAMPLES = 16


class RoundedPolygon:
    """
    A polygon with rounded corners.

    Args:
        points: The corners in order, each as ((x, y), CornerRounding).
    """

    def __init__(self, points):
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
        """Return the outline as a closed loop of cubics."""
        cubics = []
        for (curves, _), edge in zip(self._corners, self._edges):
            cubics += [*curves, edge]
        return cubics

    def get_center(self) -> Point:
        """Return the center of the shape's area."""
        points = [
            cubic.point_at(i / _CENTER_SAMPLES)
            for cubic in self.get_cubics()
            for i in range(_CENTER_SAMPLES)
        ]
        origin = points[0]
        area, center = 0.0, Point(0.0, 0.0)
        for point, following in pairwise([*points, origin]):
            u, v = point - origin, following - origin
            cross = u.x * v.y - u.y * v.x
            area += cross
            center += (u + v) * cross
        return origin + center / (3 * area) if area else origin
