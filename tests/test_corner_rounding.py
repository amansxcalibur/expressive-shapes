import math

import pytest

from expressive_shapes import CornerRounding, Point, RoundedPolygon

SQUARE = [-1, -1, 1, -1, 1, 1, -1, 1]
TURNS = [10, 45, 60, 90, 120, 144, 170]
SMOOTHINGS = [0.05, 0.3, 0.5, 0.8, 1.0]


def corner(turn_degrees, smoothing, radius=1.0):
    """The curves of one corner with plenty of room. Its sharp tip is at the origin."""
    turn = math.radians(turn_degrees)
    far = 100.0
    poly = RoundedPolygon.create(
        [0, 0, far * math.cos(turn), far * math.sin(turn), -far, 0],
        per_vertex_rounding=[CornerRounding(radius, smoothing), CornerRounding(), CornerRounding()],
    )
    return poly.get_all_features()[0].curves


def bend(c, t):
    """Signed curvature of a cubic at t."""
    d = (c.p1 - c.p0) * (3 * (1 - t) ** 2) + (c.p2 - c.p1) * (6 * (1 - t) * t) + (c.p3 - c.p2) * (3 * t * t)
    e = (c.p2 - c.p1 * 2 + c.p0) * (6 * (1 - t)) + (c.p3 - c.p2 * 2 + c.p1) * (6 * t)
    return (d.x * e.y - d.y * e.x) / d.get_distance() ** 3


def is_point(c):
    return c.p0.dist_to(c.p3) < 1e-6


def samples(curves, n=200):
    return [c.point_at(k / n) for c in curves for k in range(n + 1)]


def share_of_width_from_squircle(poly, n=5):
    """Largest distance from |x|^n + |y|^n = 1, measured from the middle."""
    worst = 0.0
    for p in samples(poly.get_all_curves(), 24):
        r = p.get_distance()
        worst = max(worst, abs(r - (abs(p.x / r) ** n + abs(p.y / r) ** n) ** (-1 / n)))
    return worst / 2


@pytest.mark.parametrize("turn", TURNS)
@pytest.mark.parametrize("smoothing", SMOOTHINGS)
def test_bend_has_no_jumps(turn, smoothing):
    curves = [c for c in corner(turn, smoothing) if not is_point(c)]
    assert bend(curves[0], 0) == pytest.approx(0, abs=1e-6)
    assert bend(curves[-1], 1) == pytest.approx(0, abs=1e-6)
    for a, b in zip(curves, curves[1:]):
        assert a.p3.dist_to(b.p0) < 1e-9
        assert bend(a, 1) == pytest.approx(bend(b, 0), rel=1e-6)


@pytest.mark.parametrize("turn", TURNS)
@pytest.mark.parametrize("smoothing", SMOOTHINGS)
def test_bend_builds_up_steadily(turn, smoothing):
    ease_in = corner(turn, smoothing)[0]
    bends = [bend(ease_in, k / 40) for k in range(41)]
    assert min(bends) > -1e-6
    for a, b in zip(bends, bends[1:]):
        assert b > a - 0.02 * max(bends)


@pytest.mark.parametrize("turn", TURNS)
def test_smoothing_does_not_change_the_depth(turn):
    depth = 1 / math.cos(math.radians(turn) / 2) - 1  # a plain arc of radius 1
    for smoothing in [0.0, *SMOOTHINGS]:
        nearest = min(p.get_distance() for p in samples(corner(turn, smoothing)))
        assert nearest == pytest.approx(depth, rel=1e-3)


def test_no_smoothing_is_a_plain_arc():
    (arc,) = corner(90, 0.0, radius=0.5)
    assert arc.p0.dist_to(Point(-0.5, 0)) < 1e-9
    for p in samples([arc]):
        assert p.dist_to(Point(-0.5, 0.5)) == pytest.approx(0.5, rel=1e-3)


def test_full_radius_square_is_a_circle():
    poly = RoundedPolygon.create(SQUARE, rounding=CornerRounding(1.0))
    for p in samples(poly.get_all_curves(), 24):
        assert p.get_distance() == pytest.approx(1.0, rel=1e-3)


def test_fully_smoothed_square_is_a_squircle():
    poly = RoundedPolygon.create(SQUARE, rounding=CornerRounding(0.442, 1.0))
    assert share_of_width_from_squircle(poly) < 0.0005


def test_a_corner_without_room_shrinks_as_a_whole():
    # Past the largest radius that fits, asking for more changes nothing: the smoothing
    # is kept, so the square doesn't turn into a circle.
    big, bigger = (
        RoundedPolygon.create(SQUARE, rounding=CornerRounding(r, 1.0)).get_all_curves()
        for r in (1.0, 5.0)
    )
    for a, b in zip(big, bigger):
        assert a.p0.dist_to(b.p0) < 1e-9 and a.p1.dist_to(b.p1) < 1e-9
    assert max(p.get_distance() for p in samples(big)) > 1.1


def test_corners_share_a_full_edge_in_proportion():
    # The top edge is 2 long and its corners want 3 and 1. The others are free.
    r = [CornerRounding(3.0), CornerRounding(1.0), CornerRounding(), CornerRounding()]
    poly = RoundedPolygon.create([0, 0, 2, 0, 2, 9, 0, 9], per_vertex_rounding=r)
    first, second = poly.get_all_features()[0], poly.get_all_features()[2]
    assert first.curves[-1].p3.x == pytest.approx(1.5)
    assert second.curves[0].p0.x == pytest.approx(1.5)


def test_direction_of_the_outline_does_not_matter():
    points = [(0, 0), (4, 0), (4, 3), (2, 1), (0, 3)]
    forward = RoundedPolygon.create([v for p in points for v in p], rounding=CornerRounding(0.4, 0.6))
    backward = RoundedPolygon.create([v for p in points[::-1] for v in p], rounding=CornerRounding(0.4, 0.6))
    there = forward.get_all_features()[::2]
    back = backward.get_all_features()[::2][::-1]
    assert [f.is_convex for f in there] == [True, True, True, False, True]
    for a, b in zip(there, back):
        assert a.is_convex == b.is_convex
        assert a.curves[0].p0.dist_to(b.curves[-1].p3) < 1e-9
        assert a.curves[0].p1.dist_to(b.curves[-1].p2) < 1e-9


def test_scale_does_not_matter():
    small = RoundedPolygon.create([v * 1e-4 for v in SQUARE], rounding=CornerRounding(0.4e-4, 0.5))
    large = RoundedPolygon.create([v * 1e4 for v in SQUARE], rounding=CornerRounding(0.4e4, 0.5))
    for a, b in zip(small.get_all_curves(), large.get_all_curves()):
        assert (a.p1 * 1e8).dist_to(b.p1) < 1e-6


def test_the_tip_of_a_spike_is_convex():
    poly = RoundedPolygon.create([0, 0, 2, 0, 2, 1, 3, 1, 2, 1, 2, 2, 0, 2], rounding=CornerRounding(0.1))
    tip = poly.get_all_features()[6]
    assert tip.curves[0].p0 == Point(3, 1)
    assert tip.is_convex
