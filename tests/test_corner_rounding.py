import math
from itertools import pairwise

import pytest

from expressive_shapes import CornerRounding, Point, RoundedPolygon

SQUARE = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
TURNS = [10, 45, 60, 90, 120, 144, 170]
SHARP = CornerRounding()
SMOOTHINGS = [0.05, 0.3, 0.5, 0.8, 1.0]


def polygon(points, rounding):
    return RoundedPolygon([(p, rounding) for p in points])


def corner(turn_degrees, smoothing, radius=1.0):
    # tip at the origin, with plenty of room
    turn = math.radians(turn_degrees)
    far = 100.0
    tip = ((0, 0), CornerRounding(radius, smoothing))
    after = ((far * math.cos(turn), far * math.sin(turn)), SHARP)
    return get_corner(RoundedPolygon([tip, after, ((-far, 0), SHARP)]), 0)


def get_corner(poly, i):
    return poly._corners[i][0]


def bend(c, t):
    d = (
        (c.p1 - c.p0) * (3 * (1 - t) ** 2)
        + (c.p2 - c.p1) * (6 * (1 - t) * t)
        + (c.p3 - c.p2) * (3 * t * t)
    )
    e = (c.p2 - c.p1 * 2 + c.p0) * (6 * (1 - t)) + (c.p3 - c.p2 * 2 + c.p1) * (6 * t)
    return (d.x * e.y - d.y * e.x) / d.get_length() ** 3


def is_point(c):
    return c.p0.dist_to(c.p3) < 1e-6


def samples(curves, n=200):
    return [c.point_at(k / n) for c in curves for k in range(n + 1)]


def share_of_width_from_squircle(poly, n=5):
    # compared with |x|^n + |y|^n = 1
    worst = 0.0
    for p in samples(poly.get_cubics(), 24):
        r = p.get_length()
        worst = max(worst, abs(r - (abs(p.x / r) ** n + abs(p.y / r) ** n) ** (-1 / n)))
    return worst / 2


@pytest.mark.parametrize("turn", TURNS)
@pytest.mark.parametrize("smoothing", SMOOTHINGS)
def test_bend_has_no_jumps(turn, smoothing):
    curves = [c for c in corner(turn, smoothing) if not is_point(c)]
    assert bend(curves[0], 0) == pytest.approx(0, abs=1e-6)
    assert bend(curves[-1], 1) == pytest.approx(0, abs=1e-6)
    for a, b in pairwise(curves):
        assert a.p3.dist_to(b.p0) < 1e-9
        assert bend(a, 1) == pytest.approx(bend(b, 0), rel=1e-6)


@pytest.mark.parametrize("turn", TURNS)
@pytest.mark.parametrize("smoothing", SMOOTHINGS)
def test_bend_builds_up_steadily(turn, smoothing):
    ease_in = corner(turn, smoothing)[0]
    bends = [bend(ease_in, k / 40) for k in range(41)]
    assert min(bends) > -1e-6
    for a, b in pairwise(bends):
        assert b > a - 0.02 * max(bends)


@pytest.mark.parametrize("turn", TURNS)
def test_smoothing_does_not_change_the_depth(turn):
    depth = 1 / math.cos(math.radians(turn) / 2) - 1
    for smoothing in [0.0, *SMOOTHINGS]:
        nearest = min(p.get_length() for p in samples(corner(turn, smoothing)))
        assert nearest == pytest.approx(depth, rel=1e-3)


def test_no_smoothing_is_a_plain_arc():
    (arc,) = corner(90, 0.0, radius=0.5)
    assert arc.p0.dist_to(Point(-0.5, 0)) < 1e-9
    for p in samples([arc]):
        assert p.dist_to(Point(-0.5, 0.5)) == pytest.approx(0.5, rel=1e-3)


def test_full_radius_square_is_a_circle():
    poly = polygon(SQUARE, CornerRounding(1.0))
    for p in samples(poly.get_cubics(), 24):
        assert p.get_length() == pytest.approx(1.0, rel=1e-3)


def test_fully_smoothed_square_is_a_squircle():
    poly = polygon(SQUARE, CornerRounding(0.442, 1.0))
    assert share_of_width_from_squircle(poly) < 0.0005


def test_a_corner_without_room_shrinks_as_a_whole():
    # keeps its smoothing, so it never turns into a circle
    big, bigger = (
        polygon(SQUARE, CornerRounding(r, 1.0)).get_cubics() for r in (1.0, 5.0)
    )
    for a, b in zip(big, bigger):
        assert a.p0.dist_to(b.p0) < 1e-9 and a.p1.dist_to(b.p1) < 1e-9
    assert max(p.get_length() for p in samples(big)) > 1.1


def test_corners_share_a_full_edge_in_proportion():
    # they want 3 and 1 of an edge that is 2 long
    poly = RoundedPolygon(
        [
            ((0, 0), CornerRounding(3.0)),
            ((2, 0), CornerRounding(1.0)),
            ((2, 9), SHARP),
            ((0, 9), SHARP),
        ]
    )
    assert get_corner(poly, 0)[-1].p3.x == pytest.approx(1.5)
    assert get_corner(poly, 1)[0].p0.x == pytest.approx(1.5)


def test_direction_of_the_outline_does_not_matter():
    points = [(0, 0), (4, 0), (4, 3), (2, 1), (0, 3)]
    there = polygon(points, CornerRounding(0.4, 0.6))._corners
    back = polygon(points[::-1], CornerRounding(0.4, 0.6))._corners[::-1]
    assert [is_convex for _, is_convex in there] == [True, True, True, False, True]
    for (a, a_convex), (b, b_convex) in zip(there, back):
        assert a_convex == b_convex
        assert a[0].p0.dist_to(b[-1].p3) < 1e-9
        assert a[0].p1.dist_to(b[-1].p2) < 1e-9


def test_scale_does_not_matter():
    small = polygon(
        [(x * 1e-4, y * 1e-4) for x, y in SQUARE], CornerRounding(0.4e-4, 0.5)
    )
    large = polygon([(x * 1e4, y * 1e4) for x, y in SQUARE], CornerRounding(0.4e4, 0.5))
    for a, b in zip(small.get_cubics(), large.get_cubics()):
        assert (a.p1 * 1e8).dist_to(b.p1) < 1e-6


def test_the_tip_of_a_spike_is_convex():
    points = [(0, 0), (2, 0), (2, 1), (3, 1), (2, 1), (2, 2), (0, 2)]
    curves, is_convex = polygon(points, CornerRounding(0.1))._corners[3]
    assert curves[0].p0 == Point(3, 1)
    assert is_convex
