"""Permanent provider attribution line at the bottom of the HUD."""

from __future__ import annotations

from typing import Any

from PyQt6.QtCore import QRect, Qt
from PyQt6.QtGui import QFont, QFontMetrics, QPainter

from src.core.theme import color
from src.providers import ProviderMetadata, ProviderStatus, WeatherAttribution, status_label

FOOTER_HEIGHT = 16
FOOTER_INSET = 12
FOOTER_FONT_SIZE = 7
FOOTER_OPACITY = 0.45


def content_rect(rect: QRect) -> QRect:
    # ZFordDev: the footer is permanent, so widgets get everything above it.
    return rect.adjusted(0, 0, 0, -FOOTER_HEIGHT)


def footer_text(provider: ProviderMetadata, attribution: WeatherAttribution | None) -> str:
    # ZFordDev: cached forecasts carry their own credit, so only use the selected provider when data is absent.
    if attribution is not None:
        return attribution.text
    name = provider.short_name or provider.display_name
    if provider.status == ProviderStatus.AVAILABLE:
        return f"{name} · Unavailable"
    return f"{name} · {status_label(provider.status)}"


def paint_footer(
    painter: QPainter,
    rect: QRect,
    theme: dict[str, Any],
    text: str,
    *,
    reserved_right: int = 0,
) -> None:
    if not text:
        return
    font = QFont(theme.get("font", "Sans Serif"), FOOTER_FONT_SIZE)
    painter.setFont(font)
    faded = color(theme, "text", "#F0F0F0")
    # ZFordDev: fade the theme's own text colour instead of inventing another colour slot.
    faded.setAlphaF(faded.alphaF() * FOOTER_OPACITY)
    painter.setPen(faded)
    width = max(0, rect.width() - 2 * FOOTER_INSET - reserved_right)
    label = QFontMetrics(font).elidedText(text, Qt.TextElideMode.ElideRight, width)
    area = QRect(rect.left() + FOOTER_INSET, rect.bottom() - FOOTER_HEIGHT + 1, width, FOOTER_HEIGHT)
    painter.drawText(area, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, label)
