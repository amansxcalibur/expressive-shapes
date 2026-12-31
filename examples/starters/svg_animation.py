from expressive_shapes import Morph, RoundedPolygon
from expressive_shapes.shapes import cookie_8, heart

FRAMES = 30
SECONDS = 2


def get_path(curves):
    path = f"M{curves[0].p0.x:.4f} {curves[0].p0.y:.4f}"
    for c in curves:
        path += f"C{c.p1.x:.4f} {c.p1.y:.4f} {c.p2.x:.4f} {c.p2.y:.4f} {c.p3.x:.4f} {c.p3.y:.4f}"
    return path + "Z"


def ease(t):
    return t * t * (3 - 2 * t)


morph = Morph(RoundedPolygon(heart), RoundedPolygon(cookie_8))
frames = [get_path(morph.get_cubics(ease(i / FRAMES))) for i in range(FRAMES + 1)]
frames += reversed(frames)  # and back again

with open("morph.svg", "w") as file:
    file.write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1" width="400">'
        f'<path fill="#848c9e" d="{frames[0]}">'
        f'<animate attributeName="d" dur="{SECONDS}s" repeatCount="indefinite" values="{";".join(frames)}"/>'
        "</path></svg>"
    )
