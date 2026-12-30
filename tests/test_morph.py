import itertools

import pytest

from conftest import PRESETS, max_turn_degrees
from expressive_shapes import Morph, Point, RoundedPolygon
from expressive_shapes.shapes import SHARP
from expressive_shapes.morph.morph import _get_corners, _match_corners

ALL_PAIRS = list(itertools.permutations(sorted(PRESETS), 2))
SMOOTH = sorted(n for n, p in PRESETS.items() if max_turn_degrees(p.get_cubics()) < 25)
KINK_DEGREES = 25.0


class _OutlineIndex:
    def __init__(self, curves, samples=200, cell=0.02):
        self.cell = cell
        self.grid = {}
        for c in curves:
            for s in range(samples + 1):
                p = c.point_at(s / samples)
                self.grid.setdefault(self._key(p), []).append(p)

    def _key(self, p):
        return (int(p.x // self.cell), int(p.y // self.cell))

    def distance(self, point):
        kx, ky = self._key(point)
        near = [
            q
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
            for q in self.grid.get((kx + dx, ky + dy), ())
        ]
        return min((point.dist_to(q) for q in near), default=float("inf"))


def test_every_preset_pair_builds():
    for a, b in ALL_PAIRS:
        morph = Morph(PRESETS[a], PRESETS[b])
        assert morph.get_cubics(0.5), (a, b)


@pytest.mark.parametrize("a,b", ALL_PAIRS[::23])
@pytest.mark.parametrize("t", [0.0, 1.0])
def test_endpoints_reproduce_the_shapes(a, b, t):
    target = _OutlineIndex((PRESETS[a] if t == 0.0 else PRESETS[b]).get_cubics())
    curves = Morph(PRESETS[a], PRESETS[b]).get_cubics(t)
    worst = max(target.distance(c.point_at(s / 4)) for c in curves for s in range(4))
    assert worst < 5e-3


@pytest.mark.parametrize("t", [0.0, 0.3, 0.5, 0.7, 1.0])
def test_outline_is_watertight(t):
    for a, b in ALL_PAIRS[::7]:
        curves = Morph(PRESETS[a], PRESETS[b]).get_cubics(t)
        for i, c in enumerate(curves):
            assert c.p3.dist_to(curves[(i + 1) % len(curves)].p0) < 1e-9, (a, b, i)


def test_no_kinks_between_smooth_shapes():
    kinked = []
    for a, b in itertools.permutations(SMOOTH, 2):
        morph = Morph(PRESETS[a], PRESETS[b])
        for t in (0.25, 0.5, 0.75):
            turn = max_turn_degrees(morph.get_cubics(t))
            if turn > KINK_DEGREES:
                kinked.append((a, b, t, round(turn, 1)))
    assert not kinked, kinked[:10]


@pytest.mark.parametrize(
    "a,b", [("leaf_clover_4", "puffy_diamond"), ("triangle", "heart")]
)
def test_handles_line_up_at_smooth_joints(a, b):
    morph = Morph(PRESETS[a], PRESETS[b])
    curves = morph.get_cubics(0.5)
    assert morph._smooth_joints
    for i in morph._smooth_joints:
        c, d = curves[i], curves[(i + 1) % len(curves)]
        handle_in, handle_out = c.p3 - c.p2, d.p1 - d.p0
        if min(handle_in.get_length(), handle_out.get_length()) > 1e-4:
            u, v = handle_in.get_direction(), handle_out.get_direction()
            assert u.dist_to(v) < 1e-6


def test_morph_to_itself_is_static():
    poly = PRESETS["cookie_8"]
    morph = Morph(poly, poly)
    reference = morph.get_cubics(0.0)
    for t in (0.25, 0.5, 1.0):
        for c, r in zip(morph.get_cubics(t), reference):
            assert c.p0.dist_to(r.p0) < 1e-9 and c.p3.dist_to(r.p3) < 1e-9


def test_corner_matching_preserves_order_and_convexity():
    for a, b in ALL_PAIRS[::5]:
        ca, cb = _get_corners(PRESETS[a]), _get_corners(PRESETS[b])
        matches = _match_corners(ca, cb, max_distance=1.0, twist=0)
        for i, j in matches:
            assert ca[i].is_convex == cb[j].is_convex
        bs = [j for _, j in matches]
        wraps = sum(1 for x, y in itertools.pairwise(bs) if y < x)
        assert wraps <= 1
        assert [i for i, _ in matches] == sorted(i for i, _ in matches)


@pytest.mark.parametrize("twist", [None, 0, 1])
def test_shape_can_collapse_to_a_dot(twist):
    dot = RoundedPolygon([((5, 5), SHARP)] * 3)
    morph = Morph(PRESETS["square"], dot, twist=twist)
    assert all(c.p0.dist_to(Point(5, 5)) < 1e-9 for c in morph.get_cubics(1))
