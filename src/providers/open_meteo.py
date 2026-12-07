"""Fetch raw forecasts from Open-Meteo for the provider pull command."""

import json
from urllib.parse import urlencode
from urllib.request import urlopen

from .base import ProviderMetadata, ProviderStatus

# ZFordDev: the terminal can pull forecasts while the desktop integration is still coming soon.
metadata = ProviderMetadata(
    provider_id="open_meteo",
    display_name="Open-Meteo",
    status=ProviderStatus.COMING_SOON,
    attribution_text="Weather data by Open-Meteo",
    source_url="https://open-meteo.com/en/docs",
)


def fetch_forecast(latitude: float, longitude: float) -> bytes:
    # ZFordDev: ask for a few fields across all three sections so we have real data to design around.
    query = urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
            "hourly": "temperature_2m,precipitation_probability,weather_code",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min",
            "forecast_days": 3,
            "timezone": "auto",
        }
    )
    with urlopen(f"https://api.open-meteo.com/v1/forecast?{query}", timeout=10) as response:
        payload = response.read()
    parsed = json.loads(payload)
    if not isinstance(parsed, dict) or parsed.get("error"):
        raise ValueError("Expected an Open-Meteo forecast object")
    return payload
