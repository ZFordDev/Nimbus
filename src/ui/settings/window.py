"""Settings window shell for runtime preferences."""

from copy import deepcopy

from PyQt6.QtCore import QTimer, pyqtSignal
from PyQt6.QtGui import QLinearGradient, QPainter
from PyQt6.QtWidgets import QStackedWidget, QVBoxLayout, QWidget

from .pages import AppearancePage, GeneralPage, LayoutPage, LocationPage, ProviderPage
from .panel import SettingsPanel, mix_color
from .tabs import LeafTabBar

# ZFordDev: page order lives here, so adding a tab is a one-line change and a new module.
_PAGE_LABELS = ("General", "Appearance", "Weather Location", "Weather Provider", "Layout")


class SettingsWindow(QWidget):
    settings_changed = pyqtSignal(dict)

    def __init__(self, settings: dict) -> None:
        # This must remain top-level instead of becoming a panel owned by the
        # frameless HUD.
        super().__init__(windowTitle="Nimbus Settings")
        self.settings = deepcopy(settings)
        self.resize(600, 500)
        self.general_page = GeneralPage(self.settings)
        self.appearance_page = AppearancePage(self.settings)
        self.location_page = LocationPage(self.settings)
        self.provider_page = ProviderPage(self.settings)
        self.layout_page = LayoutPage(self.settings)
        self._pages = (
            self.general_page,
            self.appearance_page,
            self.location_page,
            self.provider_page,
            self.layout_page,
        )
        self.navigation = LeafTabBar()
        self.pages = QStackedWidget()
        for label, page in zip(_PAGE_LABELS, self._pages, strict=True):
            self.navigation.addTab(label)
            self.pages.addWidget(page)
            page.changed.connect(self._emit)
        self.panel = SettingsPanel()
        panel_layout = QVBoxLayout(self.panel)
        panel_layout.setContentsMargins(14, 14, 14, 14)
        panel_layout.addWidget(self.pages)
        outer_layout = QVBoxLayout(self)
        outer_layout.setSpacing(10)
        outer_layout.addWidget(self.navigation)
        outer_layout.addWidget(self.panel, 1)
        self.navigation.currentChanged.connect(self._show_page)
        self.navigation.setCurrentIndex(0)

    def _show_page(self, index: int) -> None:
        self.pages.setCurrentIndex(index)
        self._sync_panel()

    def _sync_panel(self) -> None:
        index = self.navigation.currentIndex()
        tab = self.navigation.tabRect(index) if index >= 0 else None
        anchor = tab.center().x() if tab is not None and tab.isValid() else None
        self.panel.set_accent(self.navigation.palette().highlight().color(), anchor)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        # ZFordDev: the accent line should stay under its tab when the window changes shape.
        QTimer.singleShot(0, self._sync_panel)

    def paintEvent(self, event) -> None:
        # ZFordDev: a slightly darker, softly tinted backdrop makes the panel feel raised instead of floating.
        painter = QPainter(self)
        palette = self.palette()
        base = palette.window().color()
        top = mix_color(base.darker(104), palette.highlight().color(), 0.04)
        fill = QLinearGradient(0, 0, 0, self.height())
        fill.setColorAt(0, top)
        fill.setColorAt(1, base.darker(112))
        painter.fillRect(self.rect(), fill)

    def _emit(self) -> None:
        # ZFordDev: each page owns its widgets and writes only its own settings keys.
        for page in self._pages:
            page.apply_to(self.settings)
        self.settings_changed.emit(deepcopy(self.settings))
