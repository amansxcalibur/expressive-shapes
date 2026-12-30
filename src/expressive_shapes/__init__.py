from .morph.morph import Morph
from .geometry.bezier_geometry import Cubic, Point
from .geometry.rounded_polygon import RoundedPolygon
from .geometry.corner_rounding import CornerRounding

__all__ = ["CornerRounding", "Cubic", "Morph", "Point", "RoundedPolygon"]


def __getattr__(name):
    if name != "__version__":
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

    # importing this is slower than the rest of the library
    from importlib.metadata import PackageNotFoundError, version

    try:
        return version("expressive-shapes")
    except PackageNotFoundError:  # running from a checkout
        return "0+unknown"
