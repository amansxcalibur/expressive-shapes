from importlib.metadata import PackageNotFoundError, version

from .morph.morph import Morph
from .geometry.bezier_geometry import Cubic, Point
from .geometry.rounded_polygon import RoundedPolygon
from .geometry.corner_rounding import CornerRounding

try:
    __version__ = version("expressive-shapes")
except PackageNotFoundError:  # running from a checkout
    __version__ = "0+unknown"

__all__ = ["CornerRounding", "Cubic", "Morph", "Point", "RoundedPolygon"]
