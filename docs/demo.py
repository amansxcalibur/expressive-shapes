"""Draws the figures on the demo page. rounding.js takes over the first two."""

import math

from expressive_shapes import CornerRounding, Morph, RoundedPolygon, shapes

SIZE = 100
STEPS = 20  # drawn between the start and end of a morph
FRAMES = 7
TRAIL_STEPS = 24
TRAIL_EVERY = 3  # joints

SOFT = CornerRounding(radius=0.15, smoothing=0.6)
CORNERS = [(0.5, 0.02), (0.95, 0.4), (0.62, 0.55), (0.75, 0.98), (0.08, 0.7)]
SQUARE = [(0.1, 0.1), (0.9, 0.1), (0.9, 0.9), (0.1, 0.9)]
TRIANGLE = [(0.5, 0.05), (0.98, 0.92), (0.02, 0.92)]
CURVES = RoundedPolygon([(p, CornerRounding(0.18)) for p in TRIANGLE]).get_cubics()


def draw_all():
    """Return {section: {control value: {element id: content}}}."""
    return {
        "Curves": {str(i + 1): draw_curve(i) for i in range(len(CURVES))},
        "Morphing": {
            "best": draw_morph(None),
            **{str(degrees): draw_morph(degrees) for degrees in range(-180, 181, 15)},
        },
    }


def get_outline(points, rounding):
    return get_path(RoundedPolygon([(p, rounding) for p in points]).get_cubics())


def draw_curve(index):
    curve = CURVES[index]
    points = {"p0": curve.p0, "p1": curve.p1, "p2": curve.p2, "p3": curve.p3}
    joints = "".join(draw_dot(c.p0, "joint") for c in CURVES)
    handles = get_lines([(p.x, p.y) for p in (curve.p0, curve.p1)])
    handles += get_lines([(p.x, p.y) for p in (curve.p2, curve.p3)])
    lines = "\n".join(
        f"    {name}=Point(x={p.x:.2f}, y={p.y:.2f})," for name, p in points.items()
    )
    return {
        "curves-figure": (
            f'<path class="shape" d="{get_path(CURVES)}"/>{joints}'
            f'<path class="chosen" d="{get_path([curve], close=False)}"/>'
            f'<path class="handle-line" d="{handles}"/>'
            + "".join(draw_dot(points[name], name) for name in ("p1", "p2", "p0", "p3"))
        ),
        "curves-code": (
            f"curves = shape.get_cubics()  # {len(CURVES)} of them\n\n"
            f"curves[{index}] == Cubic(\n{lines}\n)"
        ),
    }


def draw_morph(degrees):
    twist = None if degrees is None else math.radians(degrees)
    morph = Morph(
        RoundedPolygon(shapes.heart), RoundedPolygon(shapes.arrow), twist=twist
    )
    turn = "" if degrees is None else f", twist=math.radians({degrees})"
    note = f"  # turns {math.degrees(morph._twist):.0f}°" if degrees is None else ""
    return {
        "steps": [get_path(morph.get_cubics(i / STEPS)) for i in range(STEPS + 1)],
        "morph-trails": draw_trails(morph),
        "morph-frames": draw_frames(morph),
        "morph-code": (
            "start = RoundedPolygon(heart)\nend = RoundedPolygon(arrow)\n\n"
            f"morph = Morph(start, end{turn}){note}\n"
            'curves = morph.get_cubics(<span id="progress">0.40</span>)'
        ),
    }


def draw_trails(morph):
    steps = [morph.get_cubics(i / TRAIL_STEPS) for i in range(TRAIL_STEPS + 1)]
    trails = "".join(
        get_lines([(c.p0.x, c.p0.y) for c in joint])
        for joint in list(zip(*steps))[::TRAIL_EVERY]
    )
    return (
        f'<path class="trail" d="{trails}"/>'
        f'<path class="guide" d="{get_path(steps[0])}"/>'
        f'<path class="guide" d="{get_path(steps[-1])}"/>'
    )


def draw_frames(morph):
    return "".join(
        f'<svg viewBox="0 0 {SIZE} {SIZE}">'
        f'<path class="shape" d="{get_path(morph.get_cubics(i / (FRAMES - 1)))}"/></svg>'
        for i in range(FRAMES)
    )


def draw_dot(point, name):
    x, y = point.x * SIZE, point.y * SIZE
    return f'<circle class="{name}" cx="{x:.4g}" cy="{y:.4g}"/>'


def get_path(curves, size=SIZE, close=True):
    path = f"M{get_position(curves[0].p0, size)}"
    for c in curves:
        path += "C" + " ".join(get_position(p, size) for p in (c.p1, c.p2, c.p3))
    return path + "Z" * close


def get_position(point, size):
    return f"{round(point.x * size, 2):g},{round(point.y * size, 2):g}"


def get_lines(points):
    return "M" + "L".join(f"{x * SIZE:.4g},{y * SIZE:.4g}" for x, y in points)
