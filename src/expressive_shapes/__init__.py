"""
Round polygons and morph between them.

1. Make a `RoundedPolygon` from points, each with a `CornerRounding`, or from one of
   the presets in `expressive_shapes.shapes`.
2. Make a `Morph` between two of them.
3. Call `get_cubics` on either one and draw the `Cubic` curves.
"""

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
