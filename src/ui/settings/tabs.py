"""Leaf-shaped settings tabs: sharp top-left/bottom-right, curved opposites."""

from __future__ import annotations

from PyQt6.QtCore import QLineF, QRectF, QSize, Qt
from PyQt6.QtGui import QBrush, QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QTabBar


def leaf_path(rect: QRectF, radius: int) -> QPainterPath:
    # ZFordDev: two sharp corners keep it grounded; the other two keep it from looking like a browser tab.
    path = QPainterPath()
    left, top, right, bottom = rect.left(), rect.top(), rect.right(), rect.bottom()
    radius = min(radius, int(rect.width() // 2), int(rect.height() // 2))
    path.moveTo(left, top)
    path.lineTo(right - radius, top)
    path.quadTo(right, top, right, top + radius)
    path.lineTo(right, bottom)
    path.lineTo(left + radius, bottom)
    path.quadTo(left, bottom, left, bottom - radius)
    path.closeSubpath()
    return path


class LeafTabBar(QTabBar):
    """A slim row of tall leaf-shaped tabs, still using QTabBar's keyboard support."""

    TAB_HEIGHT = 46
    TAB_GAP = 7
    TAB_RADIUS = 13

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setDrawBase(False)
        self.setExpanding(True)
        self.setUsesScrollButtons(False)
        self.setElideMode(Qt.TextElideMode.ElideRight)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.setFixedHeight(self.TAB_HEIGHT)
        self._hovered = -1

    def tabSizeHint(self, index: int) -> QSize:
        # ZFordDev: equal-width tabs keep the row tidy; long labels get elided rather than grown.
        return QSize(96, self.TAB_HEIGHT)

    def mouseMoveEvent(self, event) -> None:
        hovered = self.tabAt(event.position().toPoint())
        if hovered != self._hovered:
            self._hovered = hovered
            self.update()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event) -> None:
        self._hovered = -1
        self.update()
        super().leaveEvent(event)

    @staticmethod
    def _faded_line(painter: QPainter, shape: QRectF, y: float, color: QColor, alpha: int) -> None:
        # ZFordDev: fade the line out at both ends so it reads as a soft highlight, not a stripe.
        fade = QLinearGradient(shape.left(), 0, shape.right(), 0)
        transparent = QColor(color)
        transparent.setAlpha(0)
        visible = QColor(color)
        visible.setAlpha(alpha)
        fade.setColorAt(0, transparent)
        fade.setColorAt(0.18, visible)
        fade.setColorAt(0.82, visible)
        fade.setColorAt(1, transparent)
        painter.setPen(QPen(QBrush(fade), 1))
        painter.drawLine(QLineF(shape.left(), y, shape.right(), y))

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        base_font = self.font()
        for index in range(self.count()):
            tab = QRectF(self.tabRect(index))
            shape = tab.adjusted(self.TAB_GAP / 2, 2, -self.TAB_GAP / 2, -2)
            selected = index == self.currentIndex()
            hovered = index == self._hovered
            path = leaf_path(shape, self.TAB_RADIUS)
            if selected:
                base = palette.highlight().color()
                fill = QLinearGradient(shape.topLeft(), shape.bottomLeft())
                fill.setColorAt(0, base.lighter(118))
                fill.setColorAt(0.45, base)
                fill.setColorAt(1, base.darker(112))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(fill)
            else:
                base = palette.mid().color()
                top = QColor(base)
                top.setAlpha(70 if hovered else 40)
                bottom = QColor(base)
                bottom.setAlpha(28 if hovered else 18)
                fill = QLinearGradient(shape.topLeft(), shape.bottomLeft())
                fill.setColorAt(0, top)
                fill.setColorAt(1, bottom)
                border = QColor(base)
                border.setAlpha(110 if hovered else 70)
                painter.setPen(QPen(border, 1))
                painter.setBrush(fill)
            painter.drawPath(path)
            # ZFordDev: a light top edge and darker bottom edge make the leaf feel raised off the window.
            painter.save()
            painter.setClipPath(path)
            light = palette.highlightedText().color() if selected else palette.light().color()
            self._faded_line(painter, shape, shape.top() + 5, light, 80 if selected else 40)
            self._faded_line(painter, shape, shape.bottom() - 4, palette.shadow().color(), 70 if selected else 45)
            painter.restore()
            font = QFont(base_font)
            font.setWeight(QFont.Weight.DemiBold if selected else QFont.Weight.Normal)
            painter.setFont(font)
            painter.setPen(palette.highlightedText().color() if selected else palette.text().color())
            label = QFontMetrics(font).elidedText(
                self.tabText(index), Qt.TextElideMode.ElideRight, max(0, int(shape.width()) - 16)
            )
            painter.drawText(shape, Qt.AlignmentFlag.AlignCenter, label)
