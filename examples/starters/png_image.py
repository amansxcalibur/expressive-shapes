"""
pip install expressive-shapes pycairo
"""

import cairo

from expressive_shapes import CornerRounding, RoundedPolygon

SIZE = 400
SOFT = CornerRounding(radius=0.2, smoothing=0.6)
SHARP = CornerRounding()

# every corner is a point and its rounding, from 0 to 1
points = [
    ((0.5, 0.0), SOFT),
    ((0.9, 0.4), SOFT),
    ((0.5, 1.0), SHARP),
    ((0.1, 0.4), SOFT),
]

surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, SIZE, SIZE)
ctx = cairo.Context(surface)
ctx.scale(SIZE, SIZE)

curves = RoundedPolygon(points).get_cubics()
ctx.move_to(curves[0].p0.x, curves[0].p0.y)
for c in curves:
    ctx.curve_to(c.p1.x, c.p1.y, c.p2.x, c.p2.y, c.p3.x, c.p3.y)
ctx.close_path()

ctx.set_source_rgb(0.52, 0.55, 0.62)
ctx.fill()
surface.write_to_png("kite.png")
