"""Metadata exposed by every Nimbus weather provider."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class ProviderStatus(StrEnum):
    PLANNED = "planned"
    COMING_SOON = "coming_soon"
    UNDER_CONSIDERATION = "under_consideration"
    AVAILABLE = "available"


@dataclass(frozen=True, slots=True, kw_only=True)
class ProviderMetadata:
    provider_id: str
    display_name: str
    status: ProviderStatus
    # ZFordDev: planned providers can leave attribution empty until they have a source to credit.
    attribution_text: str | None = None
    source_url: str | None = None


class WeatherProvider(Protocol):
    # ZFordDev: reading provider metadata is an offline operation.
    @property
    def metadata(self) -> ProviderMetadata: ...
