"""Settings window for runtime preferences."""

from copy import deepcopy

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from src.core.theme import THEME_COLOR_KEYS, load_theme, load_themes
from src.providers import DEFAULT_PROVIDER_ID, PROVIDERS, ProviderStatus

_COLOR_LABELS = {
    "background": "Background",
    "overlay_top": "Top highlight",
    "overlay_bottom": "Bottom highlight",
    "border": "Border",
    "text": "Text",
    "warning": "Warning accent",
}

# ZFordDev: keep the labels readable and save the provider IDs separately.
_PROVIDER_STATUS_LABELS = {
    ProviderStatus.PLANNED: "Planned",
    ProviderStatus.COMING_SOON: "Coming soon",
    ProviderStatus.UNDER_CONSIDERATION: "Under consideration",
    ProviderStatus.AVAILABLE: "Available",
}


class SettingsWindow(QWidget):
    settings_changed = pyqtSignal(dict)

    def __init__(self, settings: dict) -> None:
        # This must remain top-level instead of becoming a panel owned by the
        # frameless HUD.
        super().__init__(windowTitle="Nimbus Settings")
        self.settings = deepcopy(settings)
        self.resize(600, 500)
        outer_layout = QVBoxLayout(self)
        layout = QHBoxLayout()
        self.navigation = QListWidget()
        self.navigation.addItems(["General", "Appearance", "Weather Location", "Weather Provider", "Layout"])
        self.pages = QStackedWidget()
        general = QWidget()
        form = QFormLayout(general)
        self.update_notify = QCheckBox("Show a yellow dot when an update is available")
        self.update_notify.setChecked(settings.get("check_updates", False))
        form.addRow("Check for updates", self.update_notify)
        appearance = QWidget()
        outer_form = QFormLayout()
        self.opacity = QSpinBox(minimum=20, maximum=100, suffix=" %", value=round(settings["opacity"] * 100))
        self.theme = QComboBox()
        self.theme.addItems(load_themes().keys())
        self.theme.setCurrentText(settings["theme"])
        outer_form.addRow("Opacity", self.opacity)
        outer_form.addRow("Theme", self.theme)
        self.overrides = dict(settings.get("custom_theme", {}))
        self._base_theme = load_theme(self.theme.currentText())
        self._rows: list[tuple[str, QPushButton, QLabel]] = []
        colors_group = QGroupBox("Custom colors")
        colors_layout = QVBoxLayout(colors_group)
        for key in THEME_COLOR_KEYS:
            colors_layout.addWidget(self._make_color_row(key))
        self._refresh_rows()
        reset_all = QPushButton("Reset all to theme defaults")
        reset_all.clicked.connect(self._reset_all)
        colors_layout.addWidget(reset_all)
        colors_scroll = QScrollArea()
        colors_scroll.setWidgetResizable(True)
        colors_scroll.setWidget(colors_group)
        appearance_layout = QVBoxLayout(appearance)
        appearance_layout.addLayout(outer_form)
        appearance_layout.addWidget(colors_scroll, 1)
        # ZFordDev: give location setup a home while the weather is still on its way.
        weather_location = QWidget()
        location_layout = QFormLayout(weather_location)
        location_layout.addRow(QLabel("Location setup coming soon"))
        weather_provider = QWidget()
        provider_layout = QFormLayout(weather_provider)
        self.weather_provider = QComboBox()
        for provider in PROVIDERS:
            metadata = provider.metadata
            status = _PROVIDER_STATUS_LABELS[metadata.status]
            if metadata.provider_id == DEFAULT_PROVIDER_ID:
                status = f"Default, {status.lower()}"
            self.weather_provider.addItem(f"{metadata.display_name} ({status})", metadata.provider_id)
        # ZFordDev: this is a signpost until custom providers are ready.
        self.weather_provider.addItem("Add a provider...")
        self.weather_provider.model().item(self.weather_provider.count() - 1).setEnabled(False)
        saved_index = self.weather_provider.findData(settings.get("weather_provider_id") or DEFAULT_PROVIDER_ID)
        default_index = self.weather_provider.findData(DEFAULT_PROVIDER_ID)
        self.weather_provider.setCurrentIndex(saved_index if saved_index >= 0 else default_index)
        provider_layout.addRow("Weather provider", self.weather_provider)
        # ZFordDev: save the editor for when there are weather widgets to arrange.
        weather_layout = QWidget()
        layout_form = QFormLayout(weather_layout)
        layout_form.addRow(QLabel("Layout editing coming soon"))
        for page in (general, appearance, weather_location, weather_provider, weather_layout):
            self.pages.addWidget(page)
        layout.addWidget(self.navigation)
        layout.addWidget(self.pages)
        outer_layout.addLayout(layout)
        self.navigation.currentRowChanged.connect(self.pages.setCurrentIndex)
        self.navigation.setCurrentRow(0)
        self.opacity.valueChanged.connect(self._emit)
        self.theme.currentTextChanged.connect(self._on_theme_changed)
        self.update_notify.toggled.connect(self._emit)
        self.weather_provider.currentIndexChanged.connect(self._emit)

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
        reset.clicked.connect(lambda _checked=False, k=key: self._reset_override(k))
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
        self._emit()

    def _reset_override(self, key: str) -> None:
        self.overrides.pop(key, None)
        self._update_row(key, self._base_color(key))
        self._emit()

    def _reset_all(self) -> None:
        self.overrides.clear()
        self._refresh_rows()
        self._emit()

    def _on_theme_changed(self, name: str) -> None:
        self._base_theme = load_theme(name)
        self._refresh_rows()
        self._emit()

    def _emit(self) -> None:
        self.settings["opacity"] = self.opacity.value() / 100
        self.settings["theme"] = self.theme.currentText()
        self.settings["check_updates"] = self.update_notify.isChecked()
        self.settings["weather_provider_id"] = self.weather_provider.currentData()
        self.settings["custom_theme"] = dict(self.overrides)
        self.settings_changed.emit(deepcopy(self.settings))
