"""Metadata for the Bureau of Meteorology candidate."""

from .base import ProviderMetadata, ProviderStatus

# ZFordDev: keep BOM listed as a candidate while we look into the integration.
metadata = ProviderMetadata(
    provider_id="bom",
    display_name="Bureau of Meteorology",
    status=ProviderStatus.UNDER_CONSIDERATION,
)
