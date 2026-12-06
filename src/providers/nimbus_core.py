"""Metadata for the planned Nimbus weather service."""

from .base import ProviderMetadata, ProviderStatus

# ZFordDev: Nimbus Core has a seat at the table while its service is still on the drawing board.
metadata = ProviderMetadata(
    provider_id="nimbus_core",
    display_name="Nimbus Core",
    status=ProviderStatus.PLANNED,
)
