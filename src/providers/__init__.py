"""Shared weather provider interfaces."""

from . import bom, nimbus_core, open_meteo
from .base import ProviderMetadata, ProviderStatus, WeatherAttribution, WeatherProvider, status_label

# ZFordDev: keep the default first so Settings can show it at the top.
PROVIDERS: tuple[WeatherProvider, ...] = (nimbus_core, open_meteo, bom)
DEFAULT_PROVIDER_ID = nimbus_core.metadata.provider_id


def get_provider_metadata(provider_id: str | None) -> ProviderMetadata:
    # ZFordDev: settings validation normally keeps this valid, the default is just a seatbelt.
    for provider in PROVIDERS:
        if provider.metadata.provider_id == provider_id:
            return provider.metadata
    return PROVIDERS[0].metadata


__all__ = [
    "DEFAULT_PROVIDER_ID",
    "PROVIDERS",
    "ProviderMetadata",
    "ProviderStatus",
    "WeatherAttribution",
    "WeatherProvider",
    "get_provider_metadata",
    "status_label",
]
