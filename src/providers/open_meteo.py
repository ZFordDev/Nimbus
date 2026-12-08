"""Fetch Open-Meteo forecasts and convert them into Nimbus weather data."""

import json
from collections.abc import Iterable
from datetime import date, datetime, timedelta, timezone
from math import isfinite
from typing import Any
from urllib.parse import urlencode
from urllib.request import urlopen

from src.core.weather import (
    Coordinates,
    CurrentConditions,
    DailyForecast,
    ForecastSnapshot,
    HourlyForecast,
    WeatherAttribution,
    WeatherCondition,
)

from .base import ProviderMetadata, ProviderStatus

# ZFordDev: the terminal can pull forecasts while the desktop integration is still coming soon.
metadata = ProviderMetadata(
    provider_id="open_meteo",
    display_name="Open-Meteo",
    status=ProviderStatus.COMING_SOON,
    attribution_text="Weather data by Open-Meteo",
    source_url="https://open-meteo.com/en/docs",
)

# ZFordDev: keep Open-Meteo's weather codes at the provider boundary.
_CONDITIONS = {
    0: WeatherCondition.CLEAR,
    1: WeatherCondition.MAINLY_CLEAR,
    2: WeatherCondition.PARTLY_CLOUDY,
    3: WeatherCondition.OVERCAST,
    45: WeatherCondition.FOG,
    48: WeatherCondition.FOG,
    51: WeatherCondition.DRIZZLE,
    53: WeatherCondition.DRIZZLE,
    55: WeatherCondition.DRIZZLE,
    56: WeatherCondition.FREEZING_DRIZZLE,
    57: WeatherCondition.FREEZING_DRIZZLE,
    61: WeatherCondition.RAIN,
    63: WeatherCondition.RAIN,
    65: WeatherCondition.RAIN,
    66: WeatherCondition.FREEZING_RAIN,
    67: WeatherCondition.FREEZING_RAIN,
    71: WeatherCondition.SNOW,
    73: WeatherCondition.SNOW,
    75: WeatherCondition.SNOW,
    77: WeatherCondition.SNOW,
    80: WeatherCondition.RAIN_SHOWERS,
    81: WeatherCondition.RAIN_SHOWERS,
    82: WeatherCondition.RAIN_SHOWERS,
    85: WeatherCondition.SNOW_SHOWERS,
    86: WeatherCondition.SNOW_SHOWERS,
    95: WeatherCondition.THUNDERSTORM,
    96: WeatherCondition.THUNDERSTORM_WITH_HAIL,
    97: WeatherCondition.THUNDERSTORM,
    99: WeatherCondition.THUNDERSTORM_WITH_HAIL,
}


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
    _decode_forecast(payload)
    return payload


def _decode_forecast(payload: bytes) -> dict[str, Any]:
    parsed = json.loads(payload)
    if not isinstance(parsed, dict) or parsed.get("error"):
        raise ValueError("Expected an Open-Meteo forecast object")
    return parsed


def parse_forecast(payload: bytes, *, requested_location: Coordinates, fetched_at: datetime) -> ForecastSnapshot:
    """Convert the metric ISO 8601 response from a provider pull into a snapshot."""
    data = _decode_forecast(payload)
    latitude = _measurement(data.get("latitude"))
    longitude = _measurement(data.get("longitude"))
    if latitude is None or longitude is None:
        raise ValueError("Open-Meteo is missing the forecast coordinates")
    timezone_name = data.get("timezone")
    offset_seconds = data.get("utc_offset_seconds")
    if not isinstance(timezone_name, str) or not timezone_name or type(offset_seconds) is not int:
        raise ValueError("Open-Meteo is missing the forecast time zone or UTC offset")
    if not -86400 < offset_seconds < 86400:
        raise ValueError("Open-Meteo reported an invalid UTC offset")

    # ZFordDev: Open-Meteo's ISO timestamps share the offset reported for the entire response.
    offset = timezone(timedelta(seconds=offset_seconds))
    _check_units(data, "current", temperature_2m="°C", relative_humidity_2m="%", wind_speed_10m="km/h")
    _check_units(data, "hourly", temperature_2m="°C", precipitation_probability="%")
    _check_units(data, "daily", temperature_2m_max="°C", temperature_2m_min="°C")
    current = _section(data, "current")
    hourly = tuple(
        HourlyForecast(
            valid_at=_timestamp(time, offset),
            temperature_c=_measurement(temperature),
            precipitation_probability_percent=_measurement(probability),
            condition=_condition(code),
        )
        for time, temperature, probability, code in _rows(
            _section(data, "hourly"), "temperature_2m", "precipitation_probability", "weather_code"
        )
    )
    daily = tuple(
        DailyForecast(
            local_date=_local_date(day),
            high_c=_measurement(high),
            low_c=_measurement(low),
            condition=_condition(code),
        )
        for day, high, low, code in _rows(
            _section(data, "daily"), "temperature_2m_max", "temperature_2m_min", "weather_code"
        )
    )
    if not current and not hourly and not daily:
        raise ValueError("Open-Meteo returned no forecast entries")
    return ForecastSnapshot(
        requested_location=requested_location,
        forecast_point=Coordinates(latitude=latitude, longitude=longitude),
        timezone_name=timezone_name,
        fetched_at=fetched_at,
        attribution=WeatherAttribution.from_metadata(metadata),
        current=CurrentConditions(
            valid_at=_timestamp(current.get("time"), offset),
            temperature_c=_measurement(current.get("temperature_2m")),
            humidity_percent=_measurement(current.get("relative_humidity_2m")),
            wind_speed_kmh=_measurement(current.get("wind_speed_10m")),
            condition=_condition(current.get("weather_code")),
        )
        if current
        else None,
        hourly=hourly,
        daily=daily,
    )


def _section(data: dict[str, Any], key: str) -> dict[str, Any]:
    section = data.get(key, {})
    if not isinstance(section, dict):
        raise TypeError(f"Expected an Open-Meteo {key} object")
    return section


def _check_units(data: dict[str, Any], section: str, **expected: str) -> None:
    units = _section(data, f"{section}_units")
    for field, unit in expected.items():
        if field in units and units[field] != unit:
            raise ValueError(f"Unexpected Open-Meteo unit for {section}.{field}")


def _rows(section: dict[str, Any], *fields: str) -> Iterable[tuple[Any, ...]]:
    if not section:
        return ()
    times = section.get("time")
    if not isinstance(times, list):
        raise TypeError("Expected an Open-Meteo forecast time array")

    # ZFordDev: a missing column is fine, but a short column would pair readings with the wrong times.
    columns = [times]
    for field in fields:
        values = section.get(field, [None] * len(times))
        if not isinstance(values, list) or len(values) != len(times):
            raise ValueError(f"Open-Meteo {field} does not align with its forecast times")
        columns.append(values)
    return zip(*columns, strict=True)


def _measurement(value: object) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("Expected a numeric Open-Meteo reading")
    try:
        number = float(value)
    except OverflowError as error:
        raise ValueError("Open-Meteo reading is out of range") from error
    if not isfinite(number):
        raise ValueError("Open-Meteo reading must be finite")
    return number


def _condition(code: object) -> WeatherCondition | None:
    if code is None:
        return None
    if type(code) is not int:
        raise TypeError("Expected an integer Open-Meteo weather code")
    return _CONDITIONS.get(code, WeatherCondition.UNKNOWN)


def _timestamp(value: object, offset: timezone) -> datetime:
    if not isinstance(value, str) or "T" not in value:
        raise ValueError("Expected an ISO 8601 Open-Meteo forecast timestamp")
    timestamp = datetime.fromisoformat(value)
    return timestamp.replace(tzinfo=offset) if timestamp.tzinfo is None else timestamp


def _local_date(value: object) -> date:
    if not isinstance(value, str):
        raise TypeError("Expected an ISO 8601 Open-Meteo forecast date")
    return date.fromisoformat(value)
