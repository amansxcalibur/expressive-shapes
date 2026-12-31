import json
import shutil
import random
import subprocess
from pathlib import Path

import pytest

from expressive_shapes import CornerRounding, RoundedPolygon

ROUNDING_JS = Path(__file__).parents[1] / "docs" / "static" / "rounding.js"
SCRIPT = """
import { getCurves } from "./rounding.mjs";
import { readFileSync } from "node:fs";
const shapes = JSON.parse(readFileSync(0));
console.log(JSON.stringify(shapes.map((shape) => getCurves(...shape))));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node")
def test_demo_rounds_corners_like_the_library(tmp_path):
    shapes = get_random_shapes(500)
    shutil.copy(ROUNDING_JS, tmp_path / "rounding.mjs")
    (tmp_path / "main.mjs").write_text(SCRIPT)
    result = subprocess.run(
        ["node", "main.mjs"],
        cwd=tmp_path,
        input=json.dumps(shapes),
        capture_output=True,
        check=True,
        text=True,
    )

    for shape, drawn in zip(shapes, json.loads(result.stdout), strict=True):
        points, radius, smoothing = shape
        rounding = CornerRounding(radius, smoothing)
        cubics = RoundedPolygon([(p, rounding) for p in points]).get_cubics()
        expected = [
            v for c in cubics for p in (c.p0, c.p1, c.p2, c.p3) for v in (p.x, p.y)
        ]
        actual = [v for curve in drawn for point in curve for v in point]
        assert actual == pytest.approx(expected, abs=1e-9), shape


def get_random_shapes(count):
    rng = random.Random(1)
    shapes = []
    for i in range(count):
        digits = 1 if i % 3 == 0 else 6  # coarse ones overlap and line up
        points = [
            [round(rng.random(), digits), round(rng.random(), digits)]
            for _ in range(rng.randint(3, 8))
        ]
        shapes.append([points, rng.choice([0, 0.15, 0.3, 1]), rng.choice([0, 0.6, 1])])
    return shapes
