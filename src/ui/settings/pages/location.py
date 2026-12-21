"""Weather location page."""

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QDoubleSpinBox, QFormLayout, QLabel, QPushButton, QWidget

from src.core.settings_storage import DEFAULT_SETTINGS


class LocationPage(QWidget):
    changed = pyqtSignal()

    def __init__(self, settings: dict) -> None:
        super().__init__()
        # ZFordDev: apply the coordinates together so editing one field doesn't send a half-finished location.
        self._location = dict(settings.get("weather_location", DEFAULT_SETTINGS["weather_location"]))
        self.latitude = QDoubleSpinBox(minimum=-90, maximum=90, decimals=5, value=self._location["latitude"])
        self.longitude = QDoubleSpinBox(minimum=-180, maximum=180, decimals=5, value=self._location["longitude"])
        apply_location = QPushButton("Use this location")
        apply_location.clicked.connect(self._apply_location)
        layout = QFormLayout(self)
        layout.addRow(QLabel("Enter forecast coordinates. The starting location is Brisbane."))
        layout.addRow("Latitude", self.latitude)
        layout.addRow("Longitude", self.longitude)
        layout.addRow(apply_location)

    def apply_to(self, settings: dict) -> None:
        settings["weather_location"] = dict(self._location)

    def _apply_location(self) -> None:
        self._location = {"latitude": self.latitude.value(), "longitude": self.longitude.value()}
        self.changed.emit()
