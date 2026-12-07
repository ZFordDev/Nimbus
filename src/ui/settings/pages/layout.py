"""Weather layout page."""

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFormLayout, QLabel, QWidget


class LayoutPage(QWidget):
    changed = pyqtSignal()

    def __init__(self, settings: dict) -> None:
        super().__init__()
        # ZFordDev: save the editor for when there are weather widgets to arrange.
        layout = QFormLayout(self)
        layout.addRow(QLabel("Layout editing coming soon"))

    def apply_to(self, settings: dict) -> None:
        pass
