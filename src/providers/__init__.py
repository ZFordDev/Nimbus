"""Shared weather provider interfaces."""

from . import bom, nimbus_core, open_meteo
from .base import ProviderMetadata, ProviderStatus, WeatherAttribution, WeatherProvider, status_label

# ZFordDev: start with the provider that can actually tell us if it's raining.
PROVIDERS: tuple[WeatherProvider, ...] = (open_meteo, nimbus_core, bom)
DEFAULT_PROVIDER_ID = open_meteo.metadata.provider_id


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
