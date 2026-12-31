import math
import cairo
from pathlib import Path

from expressive_shapes import RoundedPolygon
from expressive_shapes.shapes import (
    star,
    organic_blob,
    pill,
    shield,
    cookie_12,
    cookie_8,
    fan,
)

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"


def draw_material_shape(unit_data, filename="shape.png", size=1000, margin=0):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    ctx = cairo.Context(surface)
    ctx.set_source_rgb(0, 0, 0)  # black BG
    ctx.paint()

    # shapes live in a 1x1 space, so scale the drawing and not the points
    draw_area = size - margin * 2
    ctx.translate(margin, margin)
    ctx.scale(draw_area, draw_area)
    pixel = 1 / draw_area

    curves = RoundedPolygon(unit_data).get_cubics()
    ctx.move_to(curves[0].p0.x, curves[0].p0.y)
    for c in curves:
        ctx.curve_to(c.p1.x, c.p1.y, c.p2.x, c.p2.y, c.p3.x, c.p3.y)
    ctx.close_path()

    ctx.set_source_rgb(1.0, 1.0, 1.0)
    ctx.set_line_width(2 * pixel)
    ctx.stroke()

    dot_radius = 6 * pixel
    for c in curves:
        # lines from the handles to their anchors
        ctx.set_source_rgba(0.5, 0.5, 0.5, 0.5)
        ctx.move_to(c.p0.x, c.p0.y)
        ctx.line_to(c.p1.x, c.p1.y)
        ctx.move_to(c.p3.x, c.p3.y)
        ctx.line_to(c.p2.x, c.p2.y)
        ctx.stroke()

        ctx.set_source_rgba(0.0, 0.8, 1.0, 0.7)  # cyan
        for handle in (c.p1, c.p2):
            ctx.arc(handle.x, handle.y, dot_radius, 0, 2 * math.pi)
            ctx.stroke()

        ctx.set_source_rgb(0.0, 0.4, 1.0)  # blue
        for anchor in (c.p0, c.p3):
            ctx.arc(anchor.x, anchor.y, dot_radius, 0, 2 * math.pi)
            ctx.fill()

    ctx.set_source_rgb(1.0, 0.0, 0.5)  # pink
    for (x, y), _ in unit_data:
        ctx.arc(x, y, dot_radius + 2 * pixel, 0, 2 * math.pi)
        ctx.fill()

    output_path = OUTPUT_DIR / filename
    surface.write_to_png(str(output_path))
    print(f"Saved as {output_path}")


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    draw_material_shape(star, "star.png")
    draw_material_shape(organic_blob, "blob.png")
    draw_material_shape(pill, "pill.png")
    draw_material_shape(shield, "shield.png")
    draw_material_shape(cookie_12, "cookie_12.png")
    draw_material_shape(cookie_8, "cookie_8.png")
    draw_material_shape(fan, "fan.png")
