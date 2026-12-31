# Changelog

All notable changes to this project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.3.0] - 2027-01-01

New rounding, new morphing and a simpler API. Code written for 0.2.0 needs small changes.

### Changed

- BREAKING: `RoundedPolygon` takes points directly, in the same format as the presets. `get_cubics()` replaces `get_all_curves()`.

  ```python
  RoundedPolygon.create([0, 0, 1, 0, 1, 1], rounding=r)     # before
  RoundedPolygon([((0, 0), r), ((1, 0), r), ((1, 1), r)])   # after

  RoundedPolygon.create(flat_points, per_vertex_rounding=roundings)  # before
  RoundedPolygon(heart)                                              # after
  ```

- BREAKING: `Morph` has a new algorithm that keeps smooth outlines smooth and rotates turned shapes instead of shrinking them.

  ```python
  pairs = Morph.match(a, b)            # before
  curves = Morph.as_cubics(pairs, t)

  morph = Morph(a, b)                  # after
  curves = morph.get_cubics(t)
  ```

- `Morph` takes a `twist` in radians to choose how far the shape turns on the way. It finds the best turn if you leave it out.
- BREAKING: `get_center()` replaces `center_x` and `center_y`. It is the center of the area, not the average of the points.
- BREAKING: `get_distance()` on `Point` is now `get_length()`. Use `dist_to()` between two points.
- BREAKING: Import classes from `expressive_shapes` and presets from `expressive_shapes.shapes`.
- BREAKING: Python 3.10 or newer is required. Earlier releases listed 3.9 but needed 3.10.
- BREAKING: `GEM_ROUND`, `BUN_ROUND` and `BOOM_VALLEY` are now `GEM_ROUNDING`, `BUN_ROUNDING` and `BOOM_ROUNDING`.
- New corner rounding. Corners ease in and out of their bend, and a fully smoothed square is a squircle.
- Corners without enough room keep their smoothing and shrink as a whole, so a large smoothed square no longer turns into a circle. Use `smoothing=0` for a circle.
- Adjusted the look of several presets.

### Added

- 8 new presets: `cookie_6`, `cookie_7`, `cookie_9`, `burst`, `soft_burst`, `soft_boom`, `puffy` and `drop`.

### Fixed

- Gaps in the outline of some presets, such as `arch`.
- A repeated point no longer shrinks the rounding of its neighbours.
- `import expressive_shapes` works from a checkout that isn't installed.
- `examples/images/draw_imgs.py` runs again.

### Removed

- BREAKING: The `fan_16_sided` preset, which was misshapen, and `FAN_ROUNDING`.
- BREAKING: `RoundedCorner`, `Feature`, `MeasuredPolygon`, `MeasuredCubic`, `DoubleMapper`, `DEBUG`, `CornerRounding.UNROUNDED`, `Cubic.circular_arc`, `Cubic.straight_line`, `Cubic.reverse`, `Point.rotate_90`, `Point.rotate_270`, `Point.get_distance_squared` and `number * point`.
- BREAKING: `SOFT`, `SMOOTH`, `DEEP`, `SEMI_MEDIUM_ROUND_SMOOTH` and `FULL_ROUND_SMOOTH`, which no preset used.

## [0.2.0] - 2026-03-14

Improved preset shapes.

### Changed

- BREAKING: Migrated all shape_presets and CornerRounding constants to Normalized Unit Space (0.0 to 1.0).

### Added

- 11 New Presets: sunny, very_sunny, cookie_4, leaf_clover_4, leaf_clover_8, boom, puffy_diamond, flower, organic_blob, shield, fan_16_sided.
- New Rounding Styles: SMALL_ROUND, SEMI_MEDIUM_ROUND, LARGE_ROUND, FULL_ROUND, and smoothed variants

### Removed

- four_leaf_clover (now leaf_clover_4), puffy_square, concave_rectangle

## [0.1.0] - 2026-03-12

Initial release: expressive shapes and morphing for everyone!

### Added

- `RoundedPolygon` - polygons with per-vertex corner rounding and smoothing (Material Design 3 spec)
- `Morph` - feature-aware shape morphing with greedy corner mapping, arc-length measurement, and lockstep curve walking
- `CornerRounding` - per-vertex control of corner radius and smoothing
- Core geometry primitives: `Point`, `Cubic`, `Feature`
- `MeasuredPolygon` and `DoubleMapper` for arc-length-based progress mapping between shapes
- 30+ built-in shape presets (circle, star, heart, clover, ghost, pixel shapes, etc.)
- Debug mode (`expressive_shapes.DEBUG = True`) for detailed morph tracing
- Cairo and GTK/Fabric rendering examples

### Infrastructure

- GitHub Actions CI workflow for PyPI publishing
