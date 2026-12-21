"""Painter-rendered widget primitives."""

from __future__ import annotations

from typing import Any

from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QPainter

from src.core.weather import ForecastSnapshot


class BaseWidget:
    widget_type = "base"
    default_width = 216
    default_height = 38

    def __init__(self, x: int = 22, y: int = 22, width: int = 216, height: int = 38, **options: Any) -> None:
        self.bounds = QRectF(x, y, width, height)
        self.options = options
        self.theme: dict[str, Any] = {}
        self.forecast: ForecastSnapshot | None = None
        self.weather_status = ""

    def set_theme(self, theme: dict[str, Any]) -> None:
        self.theme = theme

    def set_weather(self, forecast: ForecastSnapshot | None, status: str) -> None:
        # ZFordDev: every view reads the same forecast, even just after it was added to the layout.
        self.forecast = forecast
        self.weather_status = status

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
