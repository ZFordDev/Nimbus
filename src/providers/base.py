"""Metadata exposed by every Nimbus weather provider."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from src.core.weather import WeatherAttribution

# ZFordDev: keep provider imports working now that the snapshot owns attribution.
__all__ = [
    "PROVIDER_STATUS_LABELS",
    "ProviderMetadata",
    "ProviderStatus",
    "WeatherAttribution",
    "WeatherProvider",
    "status_label",
]


class ProviderStatus(StrEnum):
    PLANNED = "planned"
    COMING_SOON = "coming_soon"
    UNDER_CONSIDERATION = "under_consideration"
    AVAILABLE = "available"


# ZFordDev: one set of human labels keeps Settings and the HUD from drifting apart.
PROVIDER_STATUS_LABELS: dict[ProviderStatus, str] = {
    ProviderStatus.PLANNED: "Planned",
    ProviderStatus.COMING_SOON: "Coming soon",
    ProviderStatus.UNDER_CONSIDERATION: "Under consideration",
    ProviderStatus.AVAILABLE: "Available",
}


def status_label(status: ProviderStatus) -> str:
    return PROVIDER_STATUS_LABELS.get(status, status.value.replace("_", " ").title())


@dataclass(frozen=True, slots=True, kw_only=True)
class ProviderMetadata:
    provider_id: str
    display_name: str
    status: ProviderStatus
    # ZFordDev: keep a short footer name for providers that need more letters than the HUD has pixels.
    short_name: str | None = None
    # ZFordDev: planned providers can leave attribution empty until they have a source to credit.
    attribution_text: str | None = None
    source_url: str | None = None

    @property
    def credit(self) -> str:
        return self.attribution_text or f"Weather data by {self.display_name}"


class WeatherProvider(Protocol):
    # ZFordDev: reading provider metadata is an offline operation.
    @property
    def metadata(self) -> ProviderMetadata: ...
