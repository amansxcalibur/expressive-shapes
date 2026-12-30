"""Run with: python -m unittest discover -s tests"""

import math
import unittest

from expressive_shapes import CornerRounding, Morph, RoundedPolygon
from expressive_shapes.morph.twist import get_motion

SQUARE = [(-0.4, -0.4), (0.4, -0.4), (0.4, 0.4), (-0.4, 0.4)]


def polygon(points, degrees=0.0, dx=0.0):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    turned = [(c * x - s * y + dx, s * x + c * y) for x, y in points]
    return RoundedPolygon([(p, CornerRounding(0.1)) for p in turned])


def move(p, q, centers, progress, twist):
    w_start, w_end, offset = get_motion(centers, progress, twist)
    return w_start * p + w_end * q + offset


def area(curves):
    pts = [c.point_at(i / 16) for c in curves for i in range(16)]
    return abs(sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def flat(curves):
    return [v for c in curves for p in (c.p0, c.p1, c.p2, c.p3) for v in (p.x, p.y)]


class TwistTest(unittest.TestCase):
    def assertSame(self, a, b):
        self.assertEqual(len(a), len(b))
        for x, y in zip(flat(a), flat(b)):
            self.assertAlmostEqual(x, y, places=9)

    def test_rotated_square_keeps_its_area(self):
        a, b = polygon(SQUARE), polygon(SQUARE, 40)
        turning, straight = Morph(a, b), Morph(a, b, twist=0)
        self.assertAlmostEqual(math.degrees(turning._twist), 40, places=3)
        full = area(turning.get_cubics(0.0))
        self.assertLess(area(straight.get_cubics(0.5)), 0.9 * full)
        for t in (0.25, 0.5, 0.75):
            self.assertAlmostEqual(area(turning.get_cubics(t)), full, places=5)

    def test_ends_do_not_depend_on_twist(self):
        p, q, centers = 0.3 + 0.1j, -0.2 + 0.7j, (0.1 + 0.2j, 0.5 - 0.1j)
        for twist in (-3.0, 0.0, 0.5, 3.0):
            for t, end in ((0.0, p), (1.0, q)):
                self.assertLess(abs(move(p, q, centers, t, twist) - end), 1e-9)

    def test_full_turn_is_rejected(self):
        with self.assertRaises(ValueError):
            Morph(polygon(SQUARE), polygon(SQUARE), twist=-2 * math.pi)

    def test_tiny_twist_meets_straight_path(self):
        p, q, centers = 0.3 + 0.1j, -0.2 + 0.7j, (0.1 + 0.2j, 0.5 - 0.1j)
        straight, tiny = (move(p, q, centers, 0.3, x) for x in (0.0, 1.1e-4))
        self.assertLess(abs(straight - tiny), 1e-4)

    def test_centre_moves_straight(self):
        mid = Morph(polygon(SQUARE), polygon(SQUARE, 40, dx=0.2)).get_cubics(0.5)
        ys = [c.p0.y for c in mid]
        self.assertAlmostEqual((min(ys) + max(ys)) / 2, 0.0, delta=1e-3)

    def test_outline_stays_joined(self):
        curves = Morph(polygon(SQUARE), polygon(SQUARE[:3], 70)).get_cubics(0.4)
        for a, b in zip(curves, curves[1:] + curves[:1]):
            self.assertLess(a.p3.dist_to(b.p0), 1e-9)


if __name__ == "__main__":
    unittest.main()
