import math

import pytest

from expressive_shapes import RoundedPolygon
from expressive_shapes.shapes import shape_presets


def preset_to_polygon(preset) -> RoundedPolygon:
    vertices, rounding = [], []
    for (x, y), corner_rounding in preset:
        vertices += [x, y]
        rounding.append(corner_rounding)
    return RoundedPolygon.create(vertices, per_vertex_rounding=rounding)


PRESETS = {
    name: preset_to_polygon(value)
    for name, value in vars(shape_presets).items()
    if isinstance(value, list) and name[0].islower()
}


def outline_points(curves, samples=24, min_step=2e-3):
    """Dense polyline of a closed outline, skipping sub-pixel steps."""
    points = []
    for c in curves:
        for k in range(samples):
            p = c.point_at(k / samples)
            if not points or p.dist_to(points[-1]) > min_step:
                points.append(p)
    while len(points) > 2 and points[0].dist_to(points[-1]) <= min_step:
        points.pop()
    return points


def max_turn_degrees(curves) -> float:
    """Largest turning angle between consecutive outline chords: a kink detector."""
    pts = outline_points(curves)
    worst = 0.0
    for i in range(len(pts)):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
        u, v = b - a, c - b
        cos = u.dot_product(v) / (u.get_distance() * v.get_distance())
        worst = max(worst, math.degrees(math.acos(max(-1.0, min(1.0, cos)))))
    return worst


@pytest.fixture(scope="session")
def presets():
    return PRESETS
