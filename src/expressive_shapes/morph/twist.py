import cmath

_MIN_TWIST = 1e-4  # the path is a straight line below this


def fit_twist(
    pairs: list[tuple[tuple[complex, ...], tuple[complex, ...]]],
) -> tuple[float, tuple[complex, complex]]:
    # the best turn, and the centers it turns around
    if not pairs:
        return 0.0, (0j, 0j)
    samples = _get_samples(pairs)
    ca, cb = _get_centers(samples)
    total = sum((q - cb) * (p - ca).conjugate() * w for p, q, w in samples)
    return cmath.phase(total) if abs(total) > 1e-12 else 0.0, (ca, cb)


def get_motion(
    centers: tuple[complex, complex], progress: float, twist: float
) -> tuple[complex, complex, complex]:
    # start and end weights plus an offset. The centre moves straight, the rest swings around it
    ca, cb = centers
    w_start, w_end = _get_weights(progress, twist)
    return w_start, w_end, ca + (cb - ca) * progress - w_start * ca - w_end * cb


def _get_samples(
    pairs: list[tuple[tuple[complex, ...], tuple[complex, ...]]],
) -> list[tuple[complex, complex, float]]:
    samples = []
    for a, b in pairs:
        weight = abs(a[3] - a[0]) + abs(b[3] - b[0])
        samples.append((a[0], b[0], weight))
        samples.append((_get_middle(*a), _get_middle(*b), weight))
    return samples


def _get_middle(p0: complex, p1: complex, p2: complex, p3: complex) -> complex:
    return (p0 + 3 * (p1 + p2) + p3) / 8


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
