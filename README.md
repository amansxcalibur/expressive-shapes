# expressive-shapes

A pure-Python library for rounding polygons and morphing between them, using cubic Bezier curves.

<p align="center">
  <img src="https://amansxcalibur.github.io/zenith-resources/cairo-shapes/morph-0.3.0.gif" width="320" alt="Presets morphing into each other on blurred glass"/>
</p>
<p align="center"><i>"I like the dots and shapes, and I think they like me too"</i></p>

<p align="center">
  <a href="https://amansxcalibur.github.io/expressive-shapes/demo.html">Demo</a> · <a href="https://amansxcalibur.github.io/expressive-shapes/examples.html">Examples</a> · <a href="https://amansxcalibur.github.io/expressive-shapes/">API docs</a>
</p>

## Features

- **Rounded polygons** - Set the radius and smoothing of every corner, from plain arcs to squircles
- **Smooth morphing** - Corners are matched in order, and joints that are smooth in both shapes stay smooth on every frame
- **Rotation-aware** - If one shape is turned, the morph rotates through it instead of shrinking and growing back
- **40 built-in presets** - Circle, star, heart, clover, ghost, pixel shapes, and more
- **Renderer-agnostic** - Outputs cubic Bezier curves to draw with Cairo, SVG, Canvas, or any path-based renderer
- **Zero dependencies** - Pure Python, no external packages required

## Installation

PLEASE use a venv. Pretty please.

```bash
python3 -m venv venv
source venv/bin/activate    # venv\Scripts\activate on Windows
pip install expressive-shapes
```

Needs Python 3.10 or newer and nothing else.

## Quick Start

```python
from expressive_shapes import CornerRounding, Morph, RoundedPolygon
from expressive_shapes.shapes import heart

SOFT = CornerRounding(radius=0.2, smoothing=0.6)

# every corner is a point and its rounding
triangle = RoundedPolygon([
    ((0.5, 0.1), SOFT),
    ((0.9, 0.9), SOFT),
    ((0.1, 0.9), SOFT),
])

morph = Morph(triangle, RoundedPolygon(heart))  # once
curves = morph.get_cubics(0.5)                  # every frame, from 0 to 1
```

You get a list of Bezier curves, and the drawing is up to you. With Cairo it looks like this:

```python
ctx.move_to(curves[0].p0.x, curves[0].p0.y)
for c in curves:
    ctx.curve_to(c.p1.x, c.p1.y, c.p2.x, c.p2.y, c.p3.x, c.p3.y)
ctx.close_path()
ctx.fill()
```

For a whole program to copy and run, see the [examples](https://amansxcalibur.github.io/expressive-shapes/examples.html). There is one each for SVG, animated SVG, PNG, GTK, Fabric and Qt.

To see what the points, roundings and twist do, play with the [demo](https://amansxcalibur.github.io/expressive-shapes/demo.html).

## Presets

<p align="center">
  <a href="https://amansxcalibur.github.io/expressive-shapes/presets.html"><img src="https://raw.githubusercontent.com/amansxcalibur/expressive-shapes/main/docs/presets.svg" width="800" alt="Every preset with its name"/></a>
</p>

They are plain lists of points from 0 to 1, so they are easy to change:

```python
squashed = RoundedPolygon([((x, y * 0.8), rounding) for (x, y), rounding in heart])
```

## License

Licensed under [GPL-3.0](https://github.com/amansxcalibur/expressive-shapes/blob/main/LICENSE).

---

<table align="center">
  <tr>
    <td align="center">
      <b> sᴜᴘᴘᴏʀᴛ ᴛʜᴇ ᴘʀᴏᴊᴇᴄᴛ ~ ᴅʀᴏᴘ ᴀ ⭐️ ᴏʀ ᴀ <a href="https://ko-fi.com/amansxcalibur">☕</a></b>
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="https://user-images.githubusercontent.com/74038190/212259366-1e33063f-1384-459b-9ea5-8ee5e25b63dc.jpg" height="300" alt="Heya!" />
    </td>
  </tr>
</table>
