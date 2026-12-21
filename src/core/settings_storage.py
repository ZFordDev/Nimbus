"""Versioned JSON settings with validation and platform-native storage."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QStandardPaths
from PyQt6.QtGui import QColor

from src.core.theme import THEME_COLOR_KEYS
from src.core.weather import BRISBANE_SAMPLE
from src.providers import DEFAULT_PROVIDER_ID, PROVIDERS, nimbus_core

DEFAULT_SETTINGS: dict[str, Any] = {
    "schema_version": 2,
    "opacity": 1.0,
    "theme": "default",
    "layout": "default",
    "weather_provider_id": DEFAULT_PROVIDER_ID,
    "weather_location": {"latitude": BRISBANE_SAMPLE.latitude, "longitude": BRISBANE_SAMPLE.longitude},
    "check_updates": False,
    "custom_theme": {},
    "window": {"x": None, "y": None},
}


def config_dir() -> Path:
    root = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppConfigLocation)
    path = Path(root or Path.home() / ".config" / "Nimbus")
    path.mkdir(parents=True, exist_ok=True)
    return path


def _validated(data: object) -> dict[str, Any]:
    # ZFordDev: read the frame preferences from older settings and skip retired fields.
    result = deepcopy(DEFAULT_SETTINGS)
    if not isinstance(data, dict):
        return result
    opacity = data.get("opacity")
    if isinstance(opacity, (int, float)) and 0.2 <= opacity <= 1:
        result["opacity"] = float(opacity)
    for key in ("theme", "layout"):
        if isinstance(data.get(key), str) and data[key]:
            result[key] = data[key]
    # ZFordDev: give installs with the old placeholder default real weather on upgrade.
    provider_id = data.get("weather_provider_id")
    if data.get("schema_version", 1) == 1 and provider_id == nimbus_core.metadata.provider_id:
        provider_id = DEFAULT_PROVIDER_ID
    if any(provider.metadata.provider_id == provider_id for provider in PROVIDERS):
        result["weather_provider_id"] = provider_id
    location = data.get("weather_location")
    if isinstance(location, dict):
        latitude = location.get("latitude")
        longitude = location.get("longitude")
        if (
            isinstance(latitude, (int, float))
            and not isinstance(latitude, bool)
            and -90 <= latitude <= 90
            and isinstance(longitude, (int, float))
            and not isinstance(longitude, bool)
            and -180 <= longitude <= 180
        ):
            result["weather_location"] = {"latitude": float(latitude), "longitude": float(longitude)}
    if isinstance(data.get("check_updates"), bool):
        result["check_updates"] = data["check_updates"]
    custom = data.get("custom_theme")
    if isinstance(custom, dict):
        for key, value in custom.items():
            if key not in THEME_COLOR_KEYS or not isinstance(value, str):
                continue
            parsed = QColor(value)
            if parsed.isValid():
                result["custom_theme"][key] = parsed.name(QColor.NameFormat.HexArgb)
    window = data.get("window")
    if isinstance(window, dict):
        for coordinate in ("x", "y"):
            value = window.get(coordinate)
            if value is None or isinstance(value, int):
                result["window"][coordinate] = value
    return result


def load_settings(path: Path | None = None) -> dict[str, Any]:
    target = path or config_dir() / "settings.json"
    try:
        return _validated(json.loads(target.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError):
        return deepcopy(DEFAULT_SETTINGS)


def save_settings(settings: dict[str, Any], path: Path | None = None) -> dict[str, Any]:
    target = path or config_dir() / "settings.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    clean = _validated(settings)
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(clean, indent=2) + "\n", encoding="utf-8")
    temporary.replace(target)
    return clean
