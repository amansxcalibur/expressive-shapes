from expressive_shapes import RoundedPolygon
from expressive_shapes.shapes import heart

curves = RoundedPolygon(heart).get_cubics()

path = f"M {curves[0].p0.x} {curves[0].p0.y}"
for c in curves:
    path += f" C {c.p1.x} {c.p1.y} {c.p2.x} {c.p2.y} {c.p3.x} {c.p3.y}"

with open("heart.svg", "w") as file:
    file.write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1" width="400">'
        f'<path fill="#848c9e" d="{path} Z"/></svg>'
    )
