"""Soft shaded surface behind the active settings page."""

from __future__ import annotations

from PyQt6.QtCore import QLineF, QRectF
from PyQt6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QWidget


def mix_color(first: QColor, second: QColor, amount: float) -> QColor:
    # ZFordDev: blend just enough accent into the window colour to give the panel depth.
    return QColor(
        round(first.red() * (1 - amount) + second.red() * amount),
        round(first.green() * (1 - amount) + second.green() * amount),
        round(first.blue() * (1 - amount) + second.blue() * amount),
        round(first.alpha() * (1 - amount) + second.alpha() * amount),
    )


class SettingsPanel(QWidget):
    RADIUS = 16

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._accent = self.palette().highlight().color()
        self._anchor: float | None = None

    def set_accent(self, accent: QColor, anchor: float | None = None) -> None:
        self._accent = QColor(accent)
        self._anchor = anchor
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path = QPainterPath()
        path.addRoundedRect(rect, self.RADIUS, self.RADIUS)
        base = palette.window().color()
        fill = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        fill.setColorAt(0, mix_color(base, self._accent, 0.08))
        fill.setColorAt(0.35, mix_color(base, self._accent, 0.03))
        fill.setColorAt(1, mix_color(base, palette.shadow().color(), 0.10))
        painter.fillPath(path, fill)
        border = QColor(palette.mid().color())
        border.setAlpha(90)
        painter.setPen(QPen(border, 1))
        painter.drawPath(path)
        # ZFordDev: this fading line under the active tab ties the page to the selected leaf.
        anchor = self._anchor if self._anchor is not None else rect.center().x()
        half = min(72.0, rect.width() / 4)
        left = max(rect.left() + 18, anchor - half)
        right = min(rect.right() - 18, anchor + half)
        glow = QLinearGradient(left, 0, right, 0)
        transparent = QColor(self._accent)
        transparent.setAlpha(0)
        visible = QColor(self._accent)
        visible.setAlpha(150)
        glow.setColorAt(0, transparent)
        glow.setColorAt(0.5, visible)
        glow.setColorAt(1, transparent)
        painter.setPen(QPen(QBrush(glow), 2))
        painter.drawLine(QLineF(left, rect.top() + 1, right, rect.top() + 1))
