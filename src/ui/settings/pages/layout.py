"""Weather layout page."""

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFormLayout, QLabel, QPushButton, QWidget


class LayoutPage(QWidget):
    changed = pyqtSignal()
    edit_requested = pyqtSignal()

    def __init__(self, settings: dict) -> None:
        super().__init__()
        # ZFordDev: Current Conditions is ready to move, resize or give the day off.
        edit_button = QPushButton("Edit HUD layout")
        edit_button.clicked.connect(self.edit_requested)
        layout = QFormLayout(self)
        layout.addRow(QLabel("Drag or resize views on the HUD. Right-click to add or remove a view."))
        layout.addRow(edit_button)

    def apply_to(self, settings: dict) -> None:
        pass
