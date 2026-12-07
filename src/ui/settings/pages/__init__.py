"""Individual settings pages, one module per tab."""

from .appearance import AppearancePage
from .general import GeneralPage
from .layout import LayoutPage
from .location import LocationPage
from .provider import ProviderPage

__all__ = [
    "AppearancePage",
    "GeneralPage",
    "LayoutPage",
    "LocationPage",
    "ProviderPage",
]
