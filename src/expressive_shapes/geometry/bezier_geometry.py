import math
from dataclasses import dataclass


@dataclass
class Point:
    x: float
    y: float

    def __sub__(self, other):
        return Point(self.x - other.x, self.y - other.y)

    def __add__(self, other):
        return Point(self.x + other.x, self.y + other.y)

    def __mul__(self, scalar):
        return Point(self.x * scalar, self.y * scalar)

    def __truediv__(self, scalar):
        return Point(self.x / scalar, self.y / scalar)

    def dot_product(self, other):
        return self.x * other.x + self.y * other.y

    def get_length(self):
        return math.hypot(self.x, self.y)

    def dist_to(self, other):
        return math.hypot((self.x - other.x), (self.y - other.y))

    def get_direction(self):
        d = self.get_length()
        return self / d if d > 0 else Point(0, 0)

    @staticmethod
    def interpolate(p1, p2, t):
        return Point(p1.x + (p2.x - p1.x) * t, p1.y + (p2.y - p1.y) * t)


@dataclass
class Cubic:
    """A cubic Bezier from p0 to p3, with p1 and p2 as its control points."""

    p0: Point
    p1: Point
    p2: Point
    p3: Point

    def split(self, t: float) -> tuple["Cubic", "Cubic"]:
        """Split the cubic at t, where t is in [0, 1]."""
        p01 = Point.interpolate(self.p0, self.p1, t)
        p12 = Point.interpolate(self.p1, self.p2, t)
        p23 = Point.interpolate(self.p2, self.p3, t)
        p012 = Point.interpolate(p01, p12, t)
        p123 = Point.interpolate(p12, p23, t)
        middle = Point.interpolate(p012, p123, t)
        return Cubic(self.p0, p01, p012, middle), Cubic(middle, p123, p23, self.p3)

    def point_at(self, t: float) -> Point:
        """Return the point on the cubic at t, where t is in [0, 1]."""
        a, b, c, d = get_weights(t)
        return self.p0 * a + self.p1 * b + self.p2 * c + self.p3 * d


def to_complex(c: Cubic) -> tuple[complex, complex, complex, complex]:
    return (
        complex(c.p0.x, c.p0.y),
        complex(c.p1.x, c.p1.y),
        complex(c.p2.x, c.p2.y),
        complex(c.p3.x, c.p3.y),
    )


def get_weights(t: float) -> tuple[float, float, float, float]:
    u = 1 - t
    return u**3, 3 * u * u * t, 3 * u * t * t, t**3
