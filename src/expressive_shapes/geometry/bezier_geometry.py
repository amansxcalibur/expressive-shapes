import math
from dataclasses import dataclass


@dataclass
class Point:
    """
    A point or vector. Add, subtract, or scale it with + - * /.

    Attributes:
        x: The horizontal position.
        y: The vertical position. It grows downwards, as on a screen.
    """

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

    def dot_product(self, other: "Point") -> float:
        """
        Return the dot product with another vector.

        Args:
            other: The other vector.
        """
        return self.x * other.x + self.y * other.y

    def get_length(self) -> float:
        """Return the distance from (0, 0)."""
        return math.hypot(self.x, self.y)

    def dist_to(self, other: "Point") -> float:
        """
        Return the distance to another point.

        Args:
            other: The point to measure to.
        """
        return math.hypot((self.x - other.x), (self.y - other.y))

    def get_direction(self) -> "Point":
        """Return the same direction with a length of 1, or (0, 0) if there is none."""
        d = self.get_length()
        return self / d if d > 0 else Point(0, 0)

    @staticmethod
    def interpolate(p1: "Point", p2: "Point", t: float) -> "Point":
        """
        Return a point on the straight line between two points.

        Args:
            p1: The point at t = 0.
            p2: The point at t = 1.
            t: How far to go from p1 to p2, from 0 to 1.
        """
        return Point(p1.x + (p2.x - p1.x) * t, p1.y + (p2.y - p1.y) * t)


@dataclass
class Cubic:
    """
    A cubic Bezier from p0 to p3, with p1 and p2 as its control points.

    Attributes:
        p0: Where the curve starts.
        p1: The control point that sets how it leaves p0.
        p2: The control point that sets how it arrives at p3.
        p3: Where the curve ends.
    """

    p0: Point
    p1: Point
    p2: Point
    p3: Point

    def split(self, t: float) -> tuple["Cubic", "Cubic"]:
        """
        Split the cubic into two.

        Args:
            t: Where to split it, from 0 at p0 to 1 at p3.

        Returns:
            The part before t, then the part after it.
        """
        p01 = Point.interpolate(self.p0, self.p1, t)
        p12 = Point.interpolate(self.p1, self.p2, t)
        p23 = Point.interpolate(self.p2, self.p3, t)
        p012 = Point.interpolate(p01, p12, t)
        p123 = Point.interpolate(p12, p23, t)
        middle = Point.interpolate(p012, p123, t)
        return Cubic(self.p0, p01, p012, middle), Cubic(middle, p123, p23, self.p3)

    def point_at(self, t: float) -> Point:
        """
        Return a point on the cubic.

        Args:
            t: Where on the curve, from 0 at p0 to 1 at p3. 0.5 is not always
                halfway along its length.
        """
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
