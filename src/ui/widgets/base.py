"""Painter-rendered widget primitives."""

from __future__ import annotations

from typing import Any

from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QPainter


class BaseWidget:
    widget_type = "base"

    def __init__(self, x: int = 22, y: int = 22, width: int = 216, height: int = 38, **options: Any) -> None:
        self.bounds = QRectF(x, y, width, height)
        self.options = options
        self.theme: dict[str, Any] = {}

    def set_theme(self, theme: dict[str, Any]) -> None:
        self.theme = theme

    def serialize(self) -> dict[str, Any]:
        return {
            "type": self.widget_type,
            "x": int(self.bounds.x()),
            "y": int(self.bounds.y()),
            "width": int(self.bounds.width()),
            "height": int(self.bounds.height()),
            **self.options,
        }

    def draw(self, painter: QPainter) -> None:
        raise NotImplementedError
