import json
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from src.core.weather import Coordinates, CurrentConditions, DailyForecast, HourlyForecast, WeatherCondition
from src.providers import WeatherAttribution, open_meteo

# ZFordDev: a small extract from the public Brisbane pull, with credit carried by the resulting snapshot.
_BRISBANE_FIXTURE = Path(__file__).parent / "fixtures" / "open_meteo_brisbane.json"
_REQUESTED_LOCATION = Coordinates(latitude=-27.47, longitude=153.03)
_FETCHED_AT = datetime(2026, 12, 7, 5, 7, tzinfo=UTC)


def test_open_meteo_maps_all_sections_to_shared_weather_model():
    snapshot = open_meteo.parse_forecast(
        _BRISBANE_FIXTURE.read_bytes(), requested_location=_REQUESTED_LOCATION, fetched_at=_FETCHED_AT
    )

    assert snapshot.requested_location == _REQUESTED_LOCATION
    assert snapshot.forecast_point == Coordinates(latitude=-27.45167, longitude=153.02014)
    assert snapshot.timezone_name == "Australia/Brisbane"
    assert snapshot.fetched_at == _FETCHED_AT
    assert snapshot.attribution == WeatherAttribution(
        provider_id="open_meteo",
        text="Weather data by Open-Meteo",
        source_url="https://open-meteo.com/en/docs",
    )
    assert snapshot.current == CurrentConditions(
        valid_at=datetime.fromisoformat("2026-12-07T15:00+10:00"),
        temperature_c=29.6,
        humidity_percent=58,
        wind_speed_kmh=13.2,
        condition=WeatherCondition.MAINLY_CLEAR,
    )
    assert snapshot.current.valid_at.isoformat() == "2026-12-07T15:00:00+10:00"
    assert snapshot.current.valid_at < snapshot.fetched_at
    assert snapshot.hourly[-1] == HourlyForecast(
        valid_at=datetime.fromisoformat("2026-12-07T21:00+10:00"),
        temperature_c=22.3,
        precipitation_probability_percent=71,
        condition=WeatherCondition.THUNDERSTORM,
    )
    assert snapshot.daily[1] == DailyForecast(
        local_date=date(2026, 12, 8), high_c=25.5, low_c=20.7, condition=WeatherCondition.DRIZZLE
    )
    assert len(snapshot.hourly) == len(snapshot.daily) == 3


def test_open_meteo_keeps_missing_readings_distinct_from_zero():
    # ZFordDev: zero wind, zero rain chance and a clear sky are real readings.
    data = json.loads(_BRISBANE_FIXTURE.read_bytes())
    data["current"]["temperature_2m"] = None
    data["current"]["wind_speed_10m"] = 0
    data["current"]["weather_code"] = 0
    del data["hourly"]["temperature_2m"]
    data["hourly"]["precipitation_probability"] = [None, 0, 71]
    data["hourly"]["weather_code"] = [None, 999, 95]
    del data["daily"]

    snapshot = open_meteo.parse_forecast(
        json.dumps(data).encode(), requested_location=_REQUESTED_LOCATION, fetched_at=_FETCHED_AT
    )

    assert snapshot.current.temperature_c is None
    assert snapshot.current.wind_speed_kmh == 0
    assert snapshot.current.condition == WeatherCondition.CLEAR
    assert all(entry.temperature_c is None for entry in snapshot.hourly)
    assert snapshot.hourly[0].precipitation_probability_percent is None
    assert snapshot.hourly[1].precipitation_probability_percent == 0
    assert snapshot.hourly[0].condition is None
    assert snapshot.hourly[1].condition == WeatherCondition.UNKNOWN
    assert snapshot.daily == ()


@pytest.mark.parametrize(
    ("section", "field", "value", "message"),
    [
        ("hourly", "temperature_2m", [24.8], "does not align"),
        ("daily", "weather_code", [95, 51, 95, 0], "does not align"),
        ("current_units", "temperature_2m", "°F", "Unexpected Open-Meteo unit"),
    ],
)
def test_open_meteo_rejects_malformed_forecast(section, field, value, message):
    # ZFordDev: avoid assigning a reading to the wrong time or unit.
    data = json.loads(_BRISBANE_FIXTURE.read_bytes())
    data[section][field] = value
    with pytest.raises(ValueError, match=message):
        open_meteo.parse_forecast(
            json.dumps(data).encode(), requested_location=_REQUESTED_LOCATION, fetched_at=_FETCHED_AT
        )
