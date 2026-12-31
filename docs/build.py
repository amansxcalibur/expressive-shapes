"""Draws presets.svg for the README and builds the docs site. Needs jinja2."""

import ast
import inspect
import json
import re
import shutil
from pathlib import Path
from textwrap import dedent

from jinja2 import Environment, FileSystemLoader

import demo
from expressive_shapes import (
    CornerRounding,
    Cubic,
    Morph,
    Point,
    RoundedPolygon,
    __version__,
    shapes,
)

DOCS = Path(__file__).resolve().parent
SITE = DOCS / "site"
STARTERS = DOCS.parent / "examples" / "starters"

CLASSES = [RoundedPolygon, CornerRounding, Morph, Cubic, Point]
PRESETS = [
    name
    for name, value in vars(shapes).items()
    if isinstance(value, list) and not name.startswith("_")
]
ROUNDINGS = {
    name: value
    for name, value in vars(shapes).items()
    if isinstance(value, CornerRounding) and not name.endswith("_ROUNDING")
}
EXAMPLES = {
    "SVG image": "svg_image.py",
    "Animated SVG": "svg_animation.py",
    "PNG image": "png_image.py",
    "GTK window": "gtk_window.py",
    "Fabric window": "fabric_window.py",
    "Qt window": "qt_window.py",
}

COLOR = "#848c9e"  # GitHub shows it on white and on black
COLUMNS = 8
CELL = 100
LABEL = 24


def build_site():
    shutil.rmtree(SITE, ignore_errors=True)
    shutil.copytree(DOCS / "static", SITE)
    figures = demo.draw_all()
    env = Environment(
        loader=FileSystemLoader(DOCS / "templates"),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals.update(
        version=__version__,
        classes=[describe_class(cls) for cls in CLASSES],
        examples=[describe_example(*item) for item in EXAMPLES.items()],
        presets=PRESETS,
        roundings=ROUNDINGS,
        draw_preset=draw_preset,
        corners=demo.CORNERS,
        soft=demo.SOFT,
        square=demo.SQUARE,
        CornerRounding=CornerRounding,
        get_outline=demo.get_outline,
        get_lines=demo.get_lines,
        curve_count=len(demo.CURVES),
        figures={
            **figures["Curves"]["1"],
            **figures["Morphing"]["best"],
        },
    )
    for name in ("index.html", "examples.html", "presets.html", "demo.html"):
        (SITE / name).write_text(env.get_template(name).render(page=name))
    for cls in env.globals["classes"]:
        name = f"{cls['name']}.html"
        (SITE / name).write_text(
            env.get_template("class.html").render(page=name, cls=cls)
        )

    (SITE / "demo.json").write_text(json.dumps(figures))


def describe_class(cls):
    return {
        **describe(cls),
        "methods": [
            {
                **describe(getattr(cls, name)),
                "kind": get_kind(method),
                "returns": get_type(
                    inspect.signature(getattr(cls, name)).return_annotation
                ),
            }
            for name, method in vars(cls).items()
            if not name.startswith("_") and callable(getattr(cls, name))
        ],
    }


def describe(function):
    doc = inspect.getdoc(function)
    texts = get_section(doc, "Args") or get_section(doc, "Attributes")
    return {
        "name": function.__name__,
        "summary": doc.partition("\n\n")[0],
        "signature": get_signature(function),
        "parameters": [
            {
                "name": name,
                "type": get_type(parameter.annotation),
                "text": texts[name],
            }
            for name, parameter in inspect.signature(function).parameters.items()
            if name != "self"
        ],
        "raises": get_section(doc, "Raises"),
        "returned": get_section(doc, "Returns"),
    }


def get_kind(method):
    if isinstance(method, classmethod):
        return "class"
    return "static" if isinstance(method, staticmethod) else ""


def get_section(doc, title):
    """Return the text of a docstring section, as {name: text} if it lists names."""
    found = re.search(rf"^{title}:\n((?: {{4}}.+\n?)+)", doc, re.MULTILINE)
    if not found:
        return {}
    text = dedent(found[1])
    if title == "Returns":
        return " ".join(text.split())
    entries = re.findall(r"^(\w+): (.+(?:\n +.+)*)", text, re.MULTILINE)
    return {name: " ".join(entry.split()) for name, entry in entries}


def get_signature(function):
    parameters = [
        p.replace(annotation=p.empty)
        for name, p in inspect.signature(function).parameters.items()
        if name != "self"
    ]
    return str(inspect.Signature(parameters))


def get_type(annotation):
    return link_classes(inspect.formatannotation(annotation))


def link_classes(text):
    text = re.sub(r"([a-z_]\w*\.)+|['\"]", "", text)  # module names and quotes
    names = "|".join(cls.__name__ for cls in CLASSES)
    return re.sub(rf"\b({names})\b", r'<a href="\1.html">\1</a>', text)


def describe_example(title, file):
    source = (STARTERS / file).read_text()
    docstring = ast.get_docstring(ast.parse(source)) or ""
    needs, _, install = docstring.rpartition("\n\n")
    return {
        "title": title,
        "file": file,
        "needs": needs,
        "install": install,
        "code": source.split('"""')[-1].strip(),
    }


def draw_gallery():
    rows = -(-len(PRESETS) // COLUMNS)
    width, height = COLUMNS * CELL, rows * (CELL + LABEL)
    cells = []
    for i, name in enumerate(PRESETS):
        x, y = i % COLUMNS * CELL, i // COLUMNS * (CELL + LABEL)
        cells.append(
            f'<g transform="translate({x + 10} {y + 5})">{draw_preset(name, CELL - 20)}</g>'
            f'<text x="{x + CELL / 2:g}" y="{y + CELL + 4}">{name}</text>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">\n'
        f"<style>path {{ fill: {COLOR} }} text {{ font: 12px sans-serif; fill: #767d8c; text-anchor: middle }}</style>\n"
        + "\n".join(cells)
        + "\n</svg>\n"
    )


def draw_preset(name, size=CELL):
    curves = RoundedPolygon(getattr(shapes, name)).get_cubics()
    return f'<path d="{demo.get_path(curves, size)}"/>'


if __name__ == "__main__":
    (DOCS / "presets.svg").write_text(draw_gallery())
    build_site()
