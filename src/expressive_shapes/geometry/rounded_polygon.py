from dataclasses import dataclass

from .bezier_geometry import Point, Cubic
from .corner_rounding import CornerRounding, round_corners


@dataclass
class Feature:
    """Represents a segment of the polygon (either a Corner or an Edge)"""

    curves: list[Cubic]
    type: str  # "corner" or "edge"
    is_convex: bool = True

    # to make it hashable for set()
    def __hash__(self):
        return id(self)

    def __eq__(self, other):
        return self is other


class RoundedPolygon:
    def __init__(self, features: list[Feature], center_x: float, center_y: float):
        self.features = features
        self.center_x = center_x
        self.center_y = center_y

    @classmethod
    def create(
        cls,
        vertices: list[float],
        rounding: CornerRounding = CornerRounding.UNROUNDED(),
        per_vertex_rounding: list[CornerRounding] | None = None,
        center_x: float | None = None,
        center_y: float | None = None,
    ) -> "RoundedPolygon":

        n_floats = len(vertices)
        if n_floats < 6 or n_floats % 2 != 0:
            raise ValueError("Vertices must be even and at least 6 (3 points).")

        n = n_floats // 2  # number of polygon vertices
        if per_vertex_rounding and len(per_vertex_rounding) != n:
            raise ValueError("per_vertex_rounding size must match number of vertices.")

        points = [Point(vertices[2 * i], vertices[2 * i + 1]) for i in range(n)]
        corners = round_corners(points, per_vertex_rounding or [rounding] * n)

        # each corner is followed by the straight edge that leads to the next one
        features = []
        for i, (curves, is_convex) in enumerate(corners):
            features.append(Feature(curves=curves, type="corner", is_convex=is_convex))
            start = curves[-1].p3
            end = corners[(i + 1) % n][0][0].p0
            edge_line = Cubic.straight_line(start.x, start.y, end.x, end.y)
            features.append(Feature(curves=[edge_line], type="edge"))

        if center_x is None or center_y is None:
            center_x, center_y = cls._calculate_center(vertices)

        return cls(features, center_x, center_y)

    @staticmethod
    def _calculate_center(vertices: list[float]) -> tuple[float, float]:
        # arithmetic mean of all vertices
        n = len(vertices) // 2
        return (sum(vertices[0::2]) / n, sum(vertices[1::2]) / n)

    def get_all_curves(self) -> list[Cubic]:
        return [curve for f in self.features for curve in f.curves]

    def get_all_features(self) -> list[Feature]:
        return self.features
