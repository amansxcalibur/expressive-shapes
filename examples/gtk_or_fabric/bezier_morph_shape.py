import cairo
import threading

from expressive_shapes import Morph, RoundedPolygon
from expressive_shapes.shapes import (
    fan,
    gem,
    bun,
    pill,
    oval,
    arch,
    boom,
    star,
    drop,
    heart,
    arrow,
    sunny,
    burst,
    puffy,
    flower,
    shield,
    circle,
    square,
    slanted,
    diamond,
    triangle,
    pentagon,
    cookie_4,
    cookie_8,
    cookie_6,
    cookie_7,
    cookie_9,
    clamshell,
    ghost_ish,
    cookie_12,
    soft_boom,
    very_sunny,
    semicircle,
    soft_burst,
    pixel_circle,
    organic_blob,
    leaf_clover_4,
    leaf_clover_8,
    puffy_diamond,
    pixel_triangle,
)

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib


MORPH_SECONDS = 0.5
PAUSE_SECONDS = 0.3


def trace_outline(widget, ctx: cairo.Context, curves):
    # shapes live in a 1x1 space, so scale the drawing and not the points
    width = widget.get_allocated_width()
    height = widget.get_allocated_height()
    side = min(width, height)
    ctx.translate((width - side) / 2, (height - side) / 2)
    ctx.scale(side, side)

    ctx.move_to(curves[0].p0.x, curves[0].p0.y)
    for c in curves:
        ctx.curve_to(c.p1.x, c.p1.y, c.p2.x, c.p2.y, c.p3.x, c.p3.y)
    ctx.close_path()


class BezierShapeMorph(Gtk.DrawingArea):
    """Moves one step every time you press Enter in the terminal."""

    def __init__(self):
        super().__init__()
        self.set_hexpand(True)
        self.set_vexpand(True)

        self.alpha = 0.0
        self.direction = 1
        self.morph = Morph(RoundedPolygon(square), RoundedPolygon(fan))

        self.connect("draw", self.on_draw)
        threading.Thread(target=self.wait_for_enter, daemon=True).start()
        self.show_all()

    def wait_for_enter(self):
        while True:
            input()
            GLib.idle_add(self.step)

    def step(self):
        self.alpha += 0.1 * self.direction

        if self.alpha >= 1.0:
            self.alpha = 1.0
            self.direction = -1
        elif self.alpha <= 0.0:
            self.alpha = 0.0
            self.direction = 1

        self.queue_draw()
        return False  # run once

    def on_draw(self, widget, ctx: cairo.Context):
        trace_outline(self, ctx, self.morph.get_cubics(self.alpha))
        ctx.set_source_rgb(0.52, 0.55, 0.62)
        ctx.set_line_width(ctx.device_to_user_distance(1, 1)[0])
        ctx.stroke()
        return False


class AnimateShapeMorph(Gtk.DrawingArea):
    """Cycles through every preset."""

    def __init__(self):
        super().__init__()
        self.set_hexpand(True)
        self.set_vexpand(True)

        self.presets = [
            circle,
            oval,
            pill,
            semicircle,
            square,
            slanted,
            arch,
            fan,
            triangle,
            arrow,
            diamond,
            shield,
            pentagon,
            gem,
            clamshell,
            star,
            cookie_4,
            cookie_6,
            cookie_7,
            cookie_8,
            cookie_9,
            cookie_12,
            very_sunny,
            sunny,
            burst,
            soft_burst,
            boom,
            soft_boom,
            flower,
            leaf_clover_4,
            leaf_clover_8,
            puffy_diamond,
            puffy,
            bun,
            ghost_ish,
            organic_blob,
            heart,
            drop,
            pixel_circle,
            pixel_triangle,
        ]
        self.current_idx = 0

        self.progress = 0.0
        self.started_at = None

        self._prepare_next_morph()

        self.connect("draw", self.on_draw)
        self.add_tick_callback(self.on_tick)
        self.show_all()

    def _prepare_next_morph(self):
        next_idx = (self.current_idx + 1) % len(self.presets)

        # matching the shapes is the slow part, so do it once and not every frame
        self.morph = Morph(
            RoundedPolygon(self.presets[self.current_idx]),
            RoundedPolygon(self.presets[next_idx]),
        )

    @staticmethod
    def _cubic_bezier(x1, y1, x2, y2):
        def _sample_x(t):
            return 3.0 * x1 * t * (1 - t) ** 2 + 3.0 * x2 * t**2 * (1 - t) + t**3

        def _sample_y(t):
            return 3.0 * y1 * t * (1 - t) ** 2 + 3.0 * y2 * t**2 * (1 - t) + t**3

        def _dx_dt(t):
            return (
                3.0 * x1 * (1 - t) ** 2
                + 6.0 * (x2 - x1) * t * (1 - t)
                + 3.0 * (1 - x2) * t**2
            )

        def easing(x):
            if x <= 0.0:
                return 0.0
            if x >= 1.0:
                return 1.0

            # Newton-Raphson: solve _sample_x(t) = x for t
            t = x  # initial guess
            for _ in range(8):
                dx = _dx_dt(t)
                if abs(dx) < 1e-12:
                    break
                t -= (_sample_x(t) - x) / dx
                t = max(0.0, min(1.0, t))

            # Bisection fallback if Newton didn't converge
            if abs(_sample_x(t) - x) > 1e-6:
                lo, hi = 0.0, 1.0
                for _ in range(20):
                    t = (lo + hi) / 2.0
                    if _sample_x(t) < x:
                        lo = t
                    else:
                        hi = t

            return _sample_y(t)

        return easing

    def material_easing(self, t):
        if not hasattr(self, "_m3_ease_in"):
            self._m3_ease_in = self._cubic_bezier(0.05, 0.0, 0.133333, 0.06)
            self._m3_ease_out = self._cubic_bezier(0.208333, 0.82, 0.25, 1.0)

        if t < 0.4:
            return self._m3_ease_in(t / 0.4) * 0.2
        else:
            return 0.2 + self._m3_ease_out((t - 0.4) / 0.6) * 0.8

    def on_tick(self, widget, frame_clock):
        now = frame_clock.get_frame_time() / 1_000_000
        if self.started_at is None:
            self.started_at = now
        elapsed = now - self.started_at

        if elapsed >= MORPH_SECONDS + PAUSE_SECONDS:
            self.current_idx = (self.current_idx + 1) % len(self.presets)
            self._prepare_next_morph()
            self.started_at = now
            elapsed = 0.0

        progress = min(elapsed / MORPH_SECONDS, 1.0)
        if progress != self.progress:
            self.progress = progress
            self.queue_draw()
        return True

    def on_draw(self, widget, ctx: cairo.Context):
        alpha = self.material_easing(self.progress)
        trace_outline(self, ctx, self.morph.get_cubics(alpha))
        ctx.set_source_rgb(0.52, 0.55, 0.62)
        ctx.fill()
        return False
