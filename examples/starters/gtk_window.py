"""
Needs GTK 4 from your system's packages.

pip install expressive-shapes PyGObject pycairo
"""

import time

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk

from expressive_shapes import Morph, RoundedPolygon
from expressive_shapes.shapes import circle, cookie_8, heart, star

MORPH_SECONDS = 0.6
PAUSE_SECONDS = 0.4
SHAPES = [RoundedPolygon(preset) for preset in (circle, cookie_8, heart, star)]

# from each shape to the next, and from the last back to the first
MORPHS = [Morph(a, b) for a, b in zip(SHAPES, SHAPES[1:] + SHAPES[:1])]


def get_curves(seconds):
    turn, seconds = divmod(seconds, MORPH_SECONDS + PAUSE_SECONDS)
    t = min(seconds / MORPH_SECONDS, 1)
    return MORPHS[int(turn) % len(MORPHS)].get_cubics(t * t * (3 - 2 * t))


class MorphingShape(Gtk.DrawingArea):
    def __init__(self):
        super().__init__(content_width=300, content_height=300)
        self.started_at = time.monotonic()
        self.set_draw_func(self.draw)
        self.add_tick_callback(self.tick)

    def tick(self, widget, clock):
        self.queue_draw()
        return True  # keep going

    def draw(self, widget, ctx, width, height):
        size = min(width, height)
        ctx.translate((width - size) / 2, (height - size) / 2)
        ctx.scale(size, size)

        curves = get_curves(time.monotonic() - self.started_at)
        ctx.move_to(curves[0].p0.x, curves[0].p0.y)
        for c in curves:
            ctx.curve_to(c.p1.x, c.p1.y, c.p2.x, c.p2.y, c.p3.x, c.p3.y)
        ctx.close_path()
        ctx.set_source_rgb(0.52, 0.55, 0.62)
        ctx.fill()


def open_window(app):
    Gtk.ApplicationWindow(application=app, child=MorphingShape()).present()


app = Gtk.Application()
app.connect("activate", open_window)
app.run()
