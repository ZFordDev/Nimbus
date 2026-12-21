from .base import BaseWidget
from .current import CurrentConditionsWidget

# ZFordDev: the saved ID stays the same if we ever rename the widget in the UI.
WIDGET_TYPES: dict[str, type[BaseWidget]] = {CurrentConditionsWidget.widget_type: CurrentConditionsWidget}

__all__ = ["WIDGET_TYPES", "BaseWidget", "CurrentConditionsWidget"]
