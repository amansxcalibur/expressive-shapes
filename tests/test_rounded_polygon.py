import pytest

from conftest import PRESETS
from expressive_shapes import CornerRounding, Point, RoundedPolygon


@pytest.mark.parametrize("name", sorted(PRESETS))
def test_preset_outline_is_continuous(name):
    """Every curve must start exactly where the previous one ended."""
    curves = PRESETS[name].get_all_curves()
    for i, c in enumerate(curves):
        nxt = curves[(i + 1) % len(curves)]
        assert c.p3.dist_to(nxt.p0) < 1e-9, f"gap after curve {i}"


def test_corner_with_uneven_room_connects_to_its_edges():
    # A big radius next to a small one: the big corner has less room on one side
    # than the other and must be cut equally on both sides.
    poly = RoundedPolygon.create(
        [0.1, 0.1, 0.9, 0.1, 0.9, 0.9, 0.1, 0.9],
        per_vertex_rounding=[
            CornerRounding(1.0),
            CornerRounding(1.0),
            CornerRounding(0.1),
            CornerRounding(0.1),
        ],
    )
    curves = poly.get_all_curves()
    for i, c in enumerate(curves):
        assert c.p3.dist_to(curves[(i + 1) % len(curves)].p0) < 1e-9


def test_repeated_vertex_does_not_shrink_its_neighbours():
    # The repeated point has no room to round, so it must not claim any of the edge.
    poly = RoundedPolygon.create(
        [0.1, 0.1, 0.9, 0.1, 0.9, 0.1, 0.9, 0.9, 0.1, 0.9],
        rounding=CornerRounding(0.3),
    )
    corner = poly.get_all_features()[0]
    tip = Point(0.1, 0.1)
    assert corner.curves[0].p0.dist_to(tip) == pytest.approx(0.3)
    assert corner.curves[-1].p3.dist_to(tip) == pytest.approx(0.3)
