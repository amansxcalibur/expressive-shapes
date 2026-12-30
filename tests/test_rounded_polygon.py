import pytest

from conftest import PRESETS
from expressive_shapes import CornerRounding, Point, RoundedPolygon
from expressive_shapes.shapes import circle, heart

ROUND = CornerRounding(0.3)
SHARP = CornerRounding()


def assert_closed(cubics):
    for i, c in enumerate(cubics):
        assert c.p3.dist_to(cubics[(i + 1) % len(cubics)].p0) < 1e-9, (
            f"gap after curve {i}"
        )


@pytest.mark.parametrize("name", sorted(PRESETS))
def test_preset_outline_is_closed(name):
    assert_closed(PRESETS[name].get_cubics())


def test_corner_with_uneven_room_stays_closed():
    big, small = CornerRounding(1.0), CornerRounding(0.1)
    points = [
        ((0.1, 0.1), big),
        ((0.9, 0.1), big),
        ((0.9, 0.9), small),
        ((0.1, 0.9), small),
    ]
    assert_closed(RoundedPolygon(points).get_cubics())


def test_repeated_point_does_not_shrink_its_neighbours():
    points = [(0.1, 0.1), (0.9, 0.1), (0.9, 0.1), (0.9, 0.9), (0.1, 0.9)]
    corner = RoundedPolygon([(p, ROUND) for p in points]).get_cubics()[0]
    tip = Point(0.1, 0.1)
    assert corner.p0.dist_to(tip) == pytest.approx(0.3)
    assert corner.p3.dist_to(tip) == pytest.approx(0.3)


def test_every_point_needs_a_rounding():
    with pytest.raises(TypeError):
        RoundedPolygon([(0, 0), (1, 0), (1, 1)])


def test_center_is_where_the_shape_balances():
    # an L made of a 2x1 and a 1x1 block, with an extra point that changes nothing
    points = [(0, 0), (1, 0), (2, 0), (2, 1), (1, 1), (1, 2), (0, 2)]
    center = RoundedPolygon([(p, SHARP) for p in points]).get_center()
    assert center.dist_to(Point(2.5 / 3, 2.5 / 3)) < 1e-9


def test_center_of_a_circle():
    center = RoundedPolygon(circle).get_center()
    assert center.dist_to(Point(0.5, 0.5)) < 1e-9


def test_preset_is_left_alone():
    before = list(heart)
    RoundedPolygon(heart)
    assert heart == before


def test_too_few_points_are_rejected():
    with pytest.raises(ValueError):
        RoundedPolygon([((0, 0), SHARP), ((1, 1), SHARP)])
