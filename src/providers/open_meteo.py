"""Metadata for the future Open-Meteo integration."""

from .base import ProviderMetadata, ProviderStatus

# ZFordDev: register the name now and connect the forecast later.
metadata = ProviderMetadata(
    provider_id="open_meteo",
    display_name="Open-Meteo",
    status=ProviderStatus.COMING_SOON,
)
