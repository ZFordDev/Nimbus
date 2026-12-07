"""Weather provider page."""

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QComboBox, QFormLayout, QWidget

from src.providers import DEFAULT_PROVIDER_ID, PROVIDERS, status_label


class ProviderPage(QWidget):
    changed = pyqtSignal()

    def __init__(self, settings: dict) -> None:
        super().__init__()
        self.selector = QComboBox()
        for provider in PROVIDERS:
            metadata = provider.metadata
            status = status_label(metadata.status)
            if metadata.provider_id == DEFAULT_PROVIDER_ID:
                status = f"Default, {status.lower()}"
            self.selector.addItem(f"{metadata.display_name} ({status})", metadata.provider_id)
        # ZFordDev: this is a signpost until custom providers are ready.
        self.selector.addItem("Add a provider...")
        self.selector.model().item(self.selector.count() - 1).setEnabled(False)
        saved_index = self.selector.findData(settings.get("weather_provider_id") or DEFAULT_PROVIDER_ID)
        default_index = self.selector.findData(DEFAULT_PROVIDER_ID)
        self.selector.setCurrentIndex(saved_index if saved_index >= 0 else default_index)
        self.selector.currentIndexChanged.connect(self._emit_changed)
        form = QFormLayout(self)
        form.addRow("Weather provider", self.selector)

    def apply_to(self, settings: dict) -> None:
        settings["weather_provider_id"] = self.selector.currentData()

    def _emit_changed(self, *_args: object) -> None:
        self.changed.emit()
