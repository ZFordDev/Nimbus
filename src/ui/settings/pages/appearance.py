"""Appearance settings: opacity, theme choice, and custom color overrides."""

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QColorDialog,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from src.core.theme import THEME_COLOR_KEYS, load_theme, load_themes

_COLOR_LABELS = {
    "background": "Background",
    "overlay_top": "Top highlight",
    "overlay_bottom": "Bottom highlight",
    "border": "Border",
    "text": "Text",
    "warning": "Warning accent",
}


class AppearancePage(QWidget):
    changed = pyqtSignal()

    def __init__(self, settings: dict) -> None:
        super().__init__()
        self.overrides = dict(settings.get("custom_theme", {}))
        self._rows: list[tuple[str, QPushButton, QLabel]] = []
        outer_form = QFormLayout()
        self.opacity = QSpinBox(minimum=20, maximum=100, suffix=" %", value=round(settings["opacity"] * 100))
        self.theme = QComboBox()
        self.theme.addItems(load_themes().keys())
        self.theme.setCurrentText(settings["theme"])
        outer_form.addRow("Opacity", self.opacity)
        outer_form.addRow("Theme", self.theme)
        self._base_theme = load_theme(self.theme.currentText())
        colors_group = QGroupBox("Custom colors")
        colors_layout = QVBoxLayout(colors_group)
        for key in THEME_COLOR_KEYS:
            colors_layout.addWidget(self._make_color_row(key))
        self._refresh_rows()
        reset_all = QPushButton("Reset all to theme defaults")
        reset_all.clicked.connect(self.reset_all)
        colors_layout.addWidget(reset_all)
        colors_scroll = QScrollArea()
        colors_scroll.setWidgetResizable(True)
        colors_scroll.setWidget(colors_group)
        layout = QVBoxLayout(self)
        layout.addLayout(outer_form)
        layout.addWidget(colors_scroll, 1)
        self.opacity.valueChanged.connect(self._emit_changed)
        self.theme.currentTextChanged.connect(self._on_theme_changed)

    def apply_to(self, settings: dict) -> None:
        settings["opacity"] = self.opacity.value() / 100
        settings["theme"] = self.theme.currentText()
        settings["custom_theme"] = dict(self.overrides)

    def _emit_changed(self, *_args: object) -> None:
        self.changed.emit()

    @staticmethod
    def _swatch_style(value: QColor) -> str:
        return (
            f"background-color: rgba({value.red()}, {value.green()}, {value.blue()}, {value.alpha()});"
            " border: 1px solid #555; border-radius: 3px;"
        )

    def _make_color_row(self, key: str) -> QWidget:
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        swatch = QPushButton()
        swatch.setFixedSize(44, 18)
        swatch.setAccessibleName(key)
        swatch.clicked.connect(lambda _checked=False, k=key: self._open_picker(k))
        name = QLabel(_COLOR_LABELS[key])
        name.setMinimumWidth(110)
        hex_label = QLabel()
        hex_label.setStyleSheet("color: #888;")
        reset = QToolButton()
        reset.setText("×")
        reset.setToolTip("Reset to theme default")
        reset.clicked.connect(lambda _checked=False, k=key: self.reset_override(k))
        layout.addWidget(swatch)
        layout.addWidget(name)
        layout.addWidget(hex_label, 1)
        layout.addWidget(reset)
        self._rows.append((key, swatch, hex_label))
        return widget

    def _base_color(self, key: str) -> QColor:
        return QColor(self._base_theme.get("colors", {}).get(key, "#FFFFFF"))

    def _effective_color(self, key: str) -> QColor:
        override = self.overrides.get(key)
        return QColor(override) if override else self._base_color(key)

    def _update_row(self, key: str, value: QColor) -> None:
        for row_key, swatch, hex_label in self._rows:
            if row_key == key:
                swatch.setStyleSheet(self._swatch_style(value))
                hex_label.setText(value.name(QColor.NameFormat.HexArgb))
                return

    def _refresh_rows(self) -> None:
        for key, _swatch, _label in self._rows:
            self._update_row(key, self._effective_color(key))

    def _open_picker(self, key: str) -> None:
        self._picker = QColorDialog(self._effective_color(key), self)
        self._picker.setOption(QColorDialog.ColorDialogOption.ShowAlphaChannel)
        self._picker.colorSelected.connect(lambda value, k=key: self.apply_override(k, value))
        self._picker.show()

    def apply_override(self, key: str, value: QColor) -> None:
        self.overrides[key] = value.name(QColor.NameFormat.HexArgb)
        self._update_row(key, value)
        self.changed.emit()

    def reset_override(self, key: str) -> None:
        self.overrides.pop(key, None)
        self._update_row(key, self._base_color(key))
        self.changed.emit()

    def reset_all(self) -> None:
        self.overrides.clear()
        self._refresh_rows()
        self.changed.emit()

    def _on_theme_changed(self, name: str) -> None:
        self._base_theme = load_theme(name)
        self._refresh_rows()
        self.changed.emit()
