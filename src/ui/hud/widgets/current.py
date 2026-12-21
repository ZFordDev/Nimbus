"""Current weather in the compact desktop HUD."""

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QFont, QPainter

from src.core.theme import color
from src.core.weather import BRISBANE_SAMPLE

from .base import BaseWidget


class CurrentConditionsWidget(BaseWidget):
    widget_type = "current_conditions"
    default_width = 256
    default_height = 60

    def draw(self, painter: QPainter) -> None:
        area = self.bounds
        family = self.theme.get("font", "Sans Serif")
        painter.save()
        painter.setClipRect(area, Qt.ClipOperation.IntersectClip)
        painter.setPen(color(self.theme, "text", "#F0F0F0"))
        painter.setFont(QFont(family, 10))
        forecast = self.forecast
        if forecast is None or forecast.current is None:
            painter.drawText(area, Qt.AlignmentFlag.AlignCenter, self.weather_status)
            painter.restore()
            return

        # ZFordDev: show the place we asked for, even when the provider uses a nearby grid point.
        location = forecast.requested_location
        place = "Brisbane" if location == BRISBANE_SAMPLE else f"{location.latitude:.2f}, {location.longitude:.2f}"
        painter.drawText(QRectF(area.left(), area.top(), area.width(), 18), Qt.AlignmentFlag.AlignLeft, place)
        current = forecast.current
        temperature = "N/A" if current.temperature_c is None else f"{current.temperature_c:.1f}°C"
        painter.setFont(QFont(family, 21))
        painter.drawText(
            QRectF(area.left(), area.top() + 18, area.width(), 38),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            temperature,
        )
        details_left = area.left() + 110
        details_width = max(0.0, area.width() - 110)
        condition = current.condition.value.replace("_", " ").capitalize() if current.condition else "Unavailable"
        painter.setFont(QFont(family, 9))
        painter.drawText(
            QRectF(details_left, area.top() + 22, details_width, 16),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            condition,
        )
        painter.setFont(QFont(family, 8))
        detail = f"{self.weather_status} {current.valid_at:%H:%M}"
        painter.drawText(
            QRectF(details_left, area.top() + 39, details_width, 16),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            detail,
        )
        painter.restore()
