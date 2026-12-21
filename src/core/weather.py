"""Weather data shared by providers, storage and the HUD."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.providers.base import ProviderMetadata


class WeatherCondition(StrEnum):
    CLEAR = "clear"
    MAINLY_CLEAR = "mainly_clear"
    PARTLY_CLOUDY = "partly_cloudy"
    OVERCAST = "overcast"
    FOG = "fog"
    DRIZZLE = "drizzle"
    FREEZING_DRIZZLE = "freezing_drizzle"
    RAIN = "rain"
    FREEZING_RAIN = "freezing_rain"
    SNOW = "snow"
    RAIN_SHOWERS = "rain_showers"
    SNOW_SHOWERS = "snow_showers"
    THUNDERSTORM = "thunderstorm"
    THUNDERSTORM_WITH_HAIL = "thunderstorm_with_hail"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True, kw_only=True)
class Coordinates:
    latitude: float
    longitude: float

    def __post_init__(self) -> None:
        if not -90 <= self.latitude <= 90 or not -180 <= self.longitude <= 180:
            raise ValueError("Forecast coordinates are out of range")


# ZFordDev: use a public starting point until the user picks a location.
BRISBANE_SAMPLE = Coordinates(latitude=-27.47, longitude=153.03)


# ZFordDev: store readings in named units and let None mean the provider has no reading.
@dataclass(frozen=True, slots=True, kw_only=True)
class CurrentConditions:
    valid_at: datetime
    temperature_c: float | None = None
    humidity_percent: float | None = None
    wind_speed_kmh: float | None = None
    condition: WeatherCondition | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class HourlyForecast:
    valid_at: datetime
    temperature_c: float | None = None
    precipitation_probability_percent: float | None = None
    condition: WeatherCondition | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class DailyForecast:
    local_date: date
    high_c: float | None = None
    low_c: float | None = None
    condition: WeatherCondition | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class WeatherAttribution:
    """Credit captured when a forecast is fetched, so caches keep their source."""

    provider_id: str
    text: str
    source_url: str | None = None

    @classmethod
    def from_metadata(cls, metadata: ProviderMetadata) -> WeatherAttribution:
        # ZFordDev: freeze the credit with the forecast, changing provider later can't rewrite history.
        return cls(provider_id=metadata.provider_id, text=metadata.credit, source_url=metadata.source_url)


@dataclass(frozen=True, slots=True, kw_only=True)
class ForecastSnapshot:
    # ZFordDev: keep the location we asked for alongside the point the provider used.
    requested_location: Coordinates
    forecast_point: Coordinates
    timezone_name: str
    fetched_at: datetime
    attribution: WeatherAttribution
    current: CurrentConditions | None = None
    hourly: tuple[HourlyForecast, ...] = ()
    daily: tuple[DailyForecast, ...] = ()

    def __post_init__(self) -> None:
        if self.fetched_at.utcoffset() is None:
            raise ValueError("Forecast fetch time must include a UTC offset")
        reading_times = [entry.valid_at for entry in self.hourly]
        if self.current is not None:
            reading_times.append(self.current.valid_at)
        if any(time.utcoffset() is None for time in reading_times):
            raise ValueError("Forecast reading times must include a UTC offset")
