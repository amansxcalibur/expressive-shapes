"""
pip install expressive-shapes PySide6
"""

import time

from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor, QPainter, QPainterPath
from PySide6.QtWidgets import QApplication, QWidget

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


class MorphingShape(QWidget):
    def __init__(self):
        super().__init__()
        self.resize(300, 300)
        self.started_at = time.monotonic()
        self.timer = QTimer(self, interval=16)  # about 60 times a second
        self.timer.timeout.connect(self.update)
        self.timer.start()

    def paintEvent(self, event):
        curves = get_curves(time.monotonic() - self.started_at)
        path = QPainterPath()
        path.moveTo(curves[0].p0.x, curves[0].p0.y)
        for c in curves:
            path.cubicTo(c.p1.x, c.p1.y, c.p2.x, c.p2.y, c.p3.x, c.p3.y)

        size = min(self.width(), self.height())
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.translate((self.width() - size) / 2, (self.height() - size) / 2)
        painter.scale(size, size)
        painter.fillPath(path, QColor("#848c9e"))


app = QApplication()
window = MorphingShape()
window.show()
app.exec()
