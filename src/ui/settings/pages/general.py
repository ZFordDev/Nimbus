"""General settings page."""

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QCheckBox, QFormLayout, QWidget


class GeneralPage(QWidget):
    changed = pyqtSignal()

    def __init__(self, settings: dict) -> None:
        super().__init__()
        self.update_notify = QCheckBox("Show a yellow dot when an update is available")
        self.update_notify.setChecked(settings.get("check_updates", False))
        self.update_notify.toggled.connect(self._emit_changed)
        form = QFormLayout(self)
        form.addRow("Check for updates", self.update_notify)

    def apply_to(self, settings: dict) -> None:
        settings["check_updates"] = self.update_notify.isChecked()

    def _emit_changed(self, *_args: object) -> None:
        self.changed.emit()
