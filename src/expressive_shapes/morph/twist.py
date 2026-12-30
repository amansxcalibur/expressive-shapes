import cmath
from collections.abc import Callable

from ..geometry.bezier_geometry import Cubic, Point

_MIN_TWIST = 1e-4  # the path is a straight line below this


def fit_twist(pairs: list[tuple[Cubic, Cubic]]) -> float:
    if not pairs:
        return 0.0
    samples = _get_samples(pairs)
    ca, cb = _get_centers(samples)
    total = sum((q - cb) * (p - ca).conjugate() * w for p, q, w in samples)
    return cmath.phase(total) if abs(total) > 1e-12 else 0.0


def get_centers(pairs: list[tuple[Cubic, Cubic]]) -> tuple[complex, complex]:
    return _get_centers(_get_samples(pairs))


def get_mover(
    centers: tuple[complex, complex], progress: float, twist: float
) -> Callable[[Point, Point], Point]:
    # the centre moves straight, everything else swings around it
    ca, cb = centers
    w_start, w_end = _get_weights(progress, twist)
    offset = ca + (cb - ca) * progress - w_start * ca - w_end * cb

    def move(p: Point, q: Point) -> Point:
        z = w_start * complex(p.x, p.y) + w_end * complex(q.x, q.y) + offset
        return Point(z.real, z.imag)

    return move


def _get_samples(
    pairs: list[tuple[Cubic, Cubic]],
) -> list[tuple[complex, complex, float]]:
    samples = []
    for a, b in pairs:
        weight = a.p0.dist_to(a.p3) + b.p0.dist_to(b.p3)
        for t in (0.0, 0.5):
            p, q = a.point_at(t), b.point_at(t)
            samples.append((complex(p.x, p.y), complex(q.x, q.y), weight))
    return samples


def _get_centers(
    samples: list[tuple[complex, complex, float]],
) -> tuple[complex, complex]:
    total = sum(w for _, _, w in samples)
    if total == 0:
        return samples[0][0], samples[0][1]
    return (
        sum(p * w for p, _, w in samples) / total,
        sum(q * w for _, q, w in samples) / total,
    )


def _get_weights(progress: float, twist: float) -> tuple[complex, complex]:
    if abs(twist) < _MIN_TWIST:
        return complex(1.0 - progress), complex(progress)
    w_end = (1 - cmath.exp(1j * twist * progress)) / (1 - cmath.exp(1j * twist))
    return 1 - w_end, w_end
