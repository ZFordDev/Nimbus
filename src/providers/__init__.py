"""Shared weather provider interfaces."""

from . import bom, nimbus_core, open_meteo
from .base import ProviderMetadata, ProviderStatus, WeatherProvider

# ZFordDev: keep the default first so Settings can show it at the top.
PROVIDERS: tuple[WeatherProvider, ...] = (nimbus_core, open_meteo, bom)
DEFAULT_PROVIDER_ID = nimbus_core.metadata.provider_id

__all__ = ["DEFAULT_PROVIDER_ID", "PROVIDERS", "ProviderMetadata", "ProviderStatus", "WeatherProvider"]
