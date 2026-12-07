from .base import BaseWidget

# ZFordDev: weather widgets will register here when they're ready.
WIDGET_TYPES: dict[str, type[BaseWidget]] = {}

__all__ = ["WIDGET_TYPES", "BaseWidget"]
