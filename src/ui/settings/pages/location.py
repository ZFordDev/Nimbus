"""Weather location page."""

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFormLayout, QLabel, QWidget


class LocationPage(QWidget):
    changed = pyqtSignal()

    def __init__(self, settings: dict) -> None:
        super().__init__()
        # ZFordDev: give location setup a home while the weather is still on its way.
        layout = QFormLayout(self)
        layout.addRow(QLabel("Location setup coming soon"))

    def apply_to(self, settings: dict) -> None:
        pass
