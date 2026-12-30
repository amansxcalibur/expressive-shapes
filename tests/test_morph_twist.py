import math

import pytest

from conftest import max_turn_degrees
from expressive_shapes import Morph, RoundedPolygon
from expressive_shapes.shapes import shape_presets as S


def polygon(preset, degrees=0.0):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    centered = [((x - 0.5, y - 0.5), rounding) for (x, y), rounding in preset]
    return RoundedPolygon(
        [((c * x - s * y, s * x + c * y), r) for (x, y), r in centered]
    )


def area(curves):
    pts = [c.point_at(i / 16) for c in curves for i in range(16)]
    return abs(sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


@pytest.mark.parametrize(
    "name,degrees",
    [("heart", 50), ("heart", 140), ("triangle", 50), ("square", 40), ("arrow", -70)],
)
def test_turned_copy_rotates_without_shrinking(name, degrees):
    preset = getattr(S, name)
    morph = Morph(polygon(preset), polygon(preset, degrees))
    assert math.degrees(morph._twist) == pytest.approx(degrees, abs=0.5)
    full = area(polygon(preset).get_cubics())
    for t in (0.25, 0.5, 0.75):
        assert area(morph.get_cubics(t)) == pytest.approx(full, rel=0.01)


def test_upright_copy_is_not_turned():
    for name in ("heart", "square", "cookie_8", "star"):
        poly = polygon(getattr(S, name))
        assert Morph(poly, poly)._twist == pytest.approx(0.0, abs=1e-6)


def test_twist_can_be_switched_off():
    a, b = polygon(S.square), polygon(S.square, 40)
    straight = Morph(a, b, twist=0)
    full = area(a.get_cubics())
    assert area(straight.get_cubics(0.5)) < 0.9 * full


@pytest.mark.parametrize("name", ["heart", "arrow", "pixel_triangle"])
def test_passing_the_found_twist_changes_nothing(name):
    a, b = polygon(getattr(S, name)), polygon(getattr(S, name), 90)
    found = Morph(a, b)
    passed = Morph(a, b, twist=found._twist)
    assert passed.get_cubics(0.5) == found.get_cubics(0.5)


@pytest.mark.parametrize("degrees", [-90, 30, 65, 200])
def test_chosen_twist_still_ends_on_the_shape(degrees):
    heart, arrow = polygon(S.heart), polygon(S.arrow)
    morph = Morph(heart, arrow, twist=math.radians(degrees))
    for t, shape in ((0.0, heart), (1.0, arrow)):
        full = area(shape.get_cubics())
        assert area(morph.get_cubics(t)) == pytest.approx(full, rel=1e-3)
        joints = [c.p0 for c in shape.get_cubics()]
        reached = [c.p0 for c in morph.get_cubics(t)]
        for joint in joints:
            assert min(joint.dist_to(p) for p in reached) < 1e-6


def test_joints_stay_smooth_while_turning():
    morph = Morph(polygon(S.arch), polygon(S.pill))
    assert abs(morph._twist) > 0.1
    for t in (0.25, 0.5, 0.75):
        assert max_turn_degrees(morph.get_cubics(t)) < 25
