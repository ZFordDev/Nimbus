import os
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import QPoint, QRect, Qt
from PyQt6.QtWidgets import QApplication, QLabel

from src.core.settings_storage import DEFAULT_SETTINGS
from src.providers import ProviderMetadata, ProviderStatus, WeatherAttribution
from src.ui.hud.footer import content_rect, footer_text
from src.ui.hud.layout import DEFAULT_LAYOUT
from src.ui.settings import SettingsWindow


def test_settings_is_an_independent_window():
    app = QApplication.instance() or QApplication([])
    window = SettingsWindow(DEFAULT_SETTINGS)
    assert window.parentWidget() is None
    assert window.isWindow()
    window.close()
    app.processEvents()


def test_settings_navigation_opens_placeholder_pages():
    # ZFordDev: check that the placeholders open on their own pages and Appearance still works.
    app = QApplication.instance() or QApplication([])
    window = SettingsWindow(DEFAULT_SETTINGS)
    emitted = []
    window.settings_changed.connect(emitted.append)
    assert [window.navigation.tabText(i) for i in range(window.navigation.count())] == [
        "General",
        "Appearance",
        "Weather Location",
        "Weather Provider",
        "Layout",
    ]
    window.navigation.setCurrentIndex(2)
    assert window.pages.currentWidget().findChild(QLabel).text() == "Location setup coming soon"
    window.navigation.setCurrentIndex(4)
    assert window.pages.currentWidget().findChild(QLabel).text() == "Layout editing coming soon"
    window.navigation.setCurrentIndex(1)
    window.appearance_page.opacity.setValue(65)
    assert emitted[-1]["opacity"] == 0.65
    window.close()
    app.processEvents()


def test_settings_uses_leaf_tabs_across_the_top():
    from src.ui.settings.tabs import LeafTabBar

    app = QApplication.instance() or QApplication([])
    window = SettingsWindow(DEFAULT_SETTINGS)
    window.show()
    app.processEvents()
    assert isinstance(window.navigation, LeafTabBar)
    assert window.navigation.height() == LeafTabBar.TAB_HEIGHT
    assert window.navigation.y() < window.pages.y()
    assert window.pages.parentWidget() is window.panel
    window.close()
    app.processEvents()


def test_weather_provider_selection_saves_and_reloads(monkeypatch, tmp_path):
    from src.core import settings_storage
    from src.ui.hud import GlassHUD, layout

    # ZFordDev: use the same save path as the app and reload from disk.
    app = QApplication.instance() or QApplication([])
    monkeypatch.setattr(settings_storage, "config_dir", lambda: tmp_path)
    monkeypatch.setattr(layout, "config_dir", lambda: tmp_path)
    hud = GlassHUD()
    hud.open_settings()
    window = hud.settings_window
    window.navigation.setCurrentIndex(3)
    selector = window.provider_page.selector
    assert window.pages.currentWidget() is selector.parentWidget()
    assert selector.currentData() == "nimbus_core"
    assert [selector.itemText(index) for index in range(selector.count())] == [
        "Nimbus Core (Default, planned)",
        "Open-Meteo (Coming soon)",
        "Bureau of Meteorology (Under consideration)",
        "Add a provider...",
    ]
    assert not selector.model().item(selector.count() - 1).isEnabled()
    selector.setCurrentIndex(selector.findData("open_meteo"))
    saved = settings_storage.load_settings()
    assert saved["weather_provider_id"] == "open_meteo"
    restored = SettingsWindow(saved)
    assert restored.provider_page.selector.currentData() == "open_meteo"
    restored.close()
    window.close()
    hud.close()
    app.processEvents()


def test_settings_window_emits_check_updates():
    app = QApplication.instance() or QApplication([])
    window = SettingsWindow(DEFAULT_SETTINGS)
    emitted = []
    window.settings_changed.connect(emitted.append)
    window.general_page.update_notify.setChecked(True)
    assert emitted[-1]["check_updates"] is True
    window.general_page.update_notify.setChecked(False)
    assert emitted[-1]["check_updates"] is False
    window.close()
    app.processEvents()


def test_settings_window_custom_theme_populates_rows():
    from PyQt6.QtGui import QColor

    app = QApplication.instance() or QApplication([])
    window = SettingsWindow({**DEFAULT_SETTINGS, "custom_theme": {"text": "#80ABCDEF"}})
    for key, _swatch, hex_label in window.appearance_page._rows:
        if key == "text":
            assert QColor(hex_label.text()).name(QColor.NameFormat.HexArgb) == "#80abcdef"
            break
    else:
        raise AssertionError("text color row missing")
    window.close()
    app.processEvents()


def test_settings_window_apply_override_emits_custom_theme():
    from PyQt6.QtGui import QColor

    app = QApplication.instance() or QApplication([])
    window = SettingsWindow(DEFAULT_SETTINGS)
    emitted = []
    window.settings_changed.connect(emitted.append)
    window.appearance_page.apply_override("warning", QColor("#80FFC850"))
    assert window.appearance_page.overrides == {"warning": "#80ffc850"}
    assert emitted[-1]["custom_theme"] == {"warning": "#80ffc850"}
    window.close()
    app.processEvents()


def test_settings_window_reset_restores_theme_defaults():
    app = QApplication.instance() or QApplication([])
    window = SettingsWindow({**DEFAULT_SETTINGS, "custom_theme": {"text": "#FF123456", "border": "#FFFF0000"}})
    emitted = []
    window.settings_changed.connect(emitted.append)
    window.appearance_page.reset_override("text")
    assert window.appearance_page.overrides == {"border": "#FFFF0000"}
    window.appearance_page.reset_all()
    assert window.appearance_page.overrides == {}
    assert emitted[-1]["custom_theme"] == {}
    window.close()
    app.processEvents()


def test_hud_builds_theme_with_overrides(monkeypatch):
    app = QApplication.instance() or QApplication([])
    hud, _ = _make_hud(
        monkeypatch,
        {**DEFAULT_SETTINGS, "custom_theme": {"warning": "#FF123456", "bogus": "#ABCDEF"}},
    )
    assert hud.theme["colors"]["warning"] == "#ff123456"
    assert "bogus" not in hud.theme["colors"]
    assert hud.theme["colors"]["border"] == "#2DFFFFFF"  # untouched base value stays raw
    app.processEvents()


def test_hud_apply_settings_merges_custom_theme(monkeypatch):
    from PyQt6.QtGui import QColor

    app = QApplication.instance() or QApplication([])
    hud, _ = _make_hud(monkeypatch)
    updated = {**DEFAULT_SETTINGS, "custom_theme": {"text": "#FF654321"}}
    hud.apply_settings(updated)
    assert hud.theme["colors"]["text"] == QColor("#FF654321").name(QColor.NameFormat.HexArgb)
    app.processEvents()


def test_tray_get_update_visibility(monkeypatch):
    from src.ui.tray import TrayManager

    app = QApplication.instance() or QApplication([])
    hud = _fake_hud_hooks()
    tray = TrayManager(app, hud)
    assert all(action.text() != "Edit Layout" for action in tray.tray.contextMenu().actions())
    tray.set_update_available(False)
    assert not tray.get_update_action.isVisible()
    tray.set_update_available(True)
    assert tray.get_update_action.isVisible()
    app.processEvents()


@pytest.mark.parametrize("has_screen", [True, False])
def test_show_nimbus_recenters_on_primary_display(monkeypatch, has_screen):
    from src.ui.tray import TrayManager

    app = QApplication.instance() or QApplication([])
    hud = Mock()
    hud.frameGeometry.return_value = QRect(-1800, 400, 280, 290)
    tray = TrayManager(app, hud)
    screen = Mock()
    screen.availableGeometry.return_value = QRect(120, 40, 1000, 800)
    monkeypatch.setattr(app, "primaryScreen", lambda: screen if has_screen else None)

    tray.tray.contextMenu().actions()[0].trigger()

    if has_screen:
        hud.move.assert_called_once_with(QPoint(480, 295))
    else:
        hud.move.assert_not_called()
    hud.show.assert_called_once_with()
    hud.raise_.assert_called_once_with()
    hud.activateWindow.assert_called_once_with()


def test_open_releases_uses_github_page(monkeypatch):
    from src.ui.tray import TrayManager

    app = QApplication.instance() or QApplication([])
    calls = []
    monkeypatch.setattr("src.ui.tray.webbrowser.open", lambda url: calls.append(url))
    tray = TrayManager(app, Mock())
    tray.open_releases()
    assert calls == ["https://github.com/ZFordDev/Nimbus/releases/latest"]
    app.processEvents()


def _make_hud(monkeypatch, settings=None):
    """Build a real GlassHUD with storage redirected away from the user config."""
    import src.ui.hud.window as hud_module

    baseline = dict(settings) if settings is not None else dict(DEFAULT_SETTINGS)
    monkeypatch.setattr(hud_module, "load_settings", lambda: dict(baseline))
    monkeypatch.setattr(hud_module, "save_settings", lambda settings: settings)
    monkeypatch.setattr(hud_module, "load_layout", lambda *a, **k: DEFAULT_LAYOUT)
    saved_layouts = []
    monkeypatch.setattr(hud_module, "save_layout", lambda *a: saved_layouts.append(a))
    return hud_module.GlassHUD(), saved_layouts


def _drawn_texts(monkeypatch, hud):
    painter = Mock()
    monkeypatch.setattr("src.ui.hud.window.QPainter", Mock(return_value=painter, RenderHint=Mock()))
    hud.paintEvent(None)
    return [call.args[2] for call in painter.drawText.call_args_list]


def test_fresh_hud_paints_placeholder_and_provider_footer(monkeypatch):
    # ZFordDev: the placeholder stays exact and the provider footer is the only extra line.
    app = QApplication.instance() or QApplication([])
    hud, _ = _make_hud(monkeypatch)
    painter = Mock()
    monkeypatch.setattr("src.ui.hud.window.QPainter", Mock(return_value=painter, RenderHint=Mock()))
    hud.paintEvent(None)
    assert hud.widgets == []
    assert hud.size().height() == DEFAULT_LAYOUT["height"]
    placeholder, footer = painter.drawText.call_args_list
    rect = hud.rect().adjusted(1, 1, -1, -1)
    assert placeholder.args == (content_rect(rect), Qt.AlignmentFlag.AlignCenter, "coming soon please wait")
    assert footer.args[2] == "Nimbus Core · Planned"
    app.processEvents()


@pytest.mark.parametrize(
    ("provider_id", "expected"),
    [
        ("nimbus_core", "Nimbus Core · Planned"),
        ("open_meteo", "Open-Meteo · Coming soon"),
        ("bom", "BOM · Under consideration"),
    ],
)
def test_footer_shows_selected_provider_status(monkeypatch, provider_id, expected):
    app = QApplication.instance() or QApplication([])
    hud, _ = _make_hud(monkeypatch, {**DEFAULT_SETTINGS, "weather_provider_id": provider_id})
    assert _drawn_texts(monkeypatch, hud)[-1] == expected
    app.processEvents()


def test_footer_updates_when_provider_changes(monkeypatch):
    app = QApplication.instance() or QApplication([])
    hud, _ = _make_hud(monkeypatch)
    hud.apply_settings({**DEFAULT_SETTINGS, "weather_provider_id": "open_meteo"})
    assert _drawn_texts(monkeypatch, hud)[-1] == "Open-Meteo · Coming soon"
    app.processEvents()


def test_footer_keeps_weather_data_credit_when_provider_changes(monkeypatch):
    # ZFordDev: cached forecasts keep the provider that produced them, not whoever is selected now.
    app = QApplication.instance() or QApplication([])
    hud, _ = _make_hud(monkeypatch)
    hud.set_weather_attribution(WeatherAttribution(provider_id="open_meteo", text="Weather data by Open-Meteo"))
    hud.apply_settings({**DEFAULT_SETTINGS, "weather_provider_id": "bom"})
    assert _drawn_texts(monkeypatch, hud)[-1] == "Weather data by Open-Meteo"
    app.processEvents()


def test_footer_marks_available_provider_unavailable_without_data():
    provider = ProviderMetadata(provider_id="test", display_name="Test", status=ProviderStatus.AVAILABLE)
    assert footer_text(provider, None) == "Test · Unavailable"


def test_hud_shutdown_saves_layout(monkeypatch):
    app = QApplication.instance() or QApplication([])
    monkeypatch.setattr("src.ui.hud.window.QApplication.instance", staticmethod(lambda: Mock()))
    hud, saved = _make_hud(monkeypatch)
    hud.shutdown()
    assert len(saved) == 1  # Regression: every exit path must persist the layout.
    assert not hud._shutdown_timer.isActive()
    app.processEvents()


def _fake_hud_hooks():
    return SimpleNamespace(open_settings=lambda: None, shutdown=Mock())


def test_tray_exit_routes_through_hud_shutdown(monkeypatch):
    from src.ui.tray import TrayManager

    app = QApplication.instance() or QApplication([])
    hud = _fake_hud_hooks()
    tray = TrayManager(app, hud)
    tray.exit_app()
    hud.shutdown.assert_called_once()  # Regression: tray Exit used to quit without saving.
    app.processEvents()


def test_startup_launch_arguments_frozen_vs_source(monkeypatch):
    import sys

    from src.ui.tray import TrayManager

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    assert TrayManager._launch_arguments() == [sys.executable]  # Frozen builds must not pass -m src.
    monkeypatch.delattr(sys, "frozen", raising=False)
    assert TrayManager._launch_arguments() == [sys.executable, "-m", "src"]


def test_autostart_content_quotes_executable_paths(monkeypatch):
    from src.ui.tray import TrayManager

    spaced = "C:\\Program Files\\Nimbus.exe"
    monkeypatch.setattr(TrayManager, "_launch_arguments", staticmethod(lambda: [spaced]))

    monkeypatch.setattr("src.ui.tray.platform.system", lambda: "Windows")
    assert TrayManager._startup_content() == f'@start "" "{spaced}"\n'

    monkeypatch.setattr("src.ui.tray.platform.system", lambda: "Linux")
    assert f'Exec="{spaced}"' in TrayManager._startup_content()

    monkeypatch.setattr("src.ui.tray.platform.system", lambda: "Darwin")
    assert f"<string>{spaced}</string>" in TrayManager._startup_content()


def test_hardware_acceleration_disabled_when_low_spec(monkeypatch):
    import src.app as app_module

    calls = []
    monkeypatch.setattr(app_module, "is_low_spec", lambda: True)
    monkeypatch.setattr(
        app_module.QApplication,
        "setAttribute",
        staticmethod(lambda attribute: calls.append(attribute)),
    )
    app_module._maybe_disable_hardware_acceleration()
    assert calls == [app_module.Qt.ApplicationAttribute.AA_UseSoftwareOpenGL]


def test_hardware_acceleration_kept_when_not_low_spec(monkeypatch):
    import src.app as app_module

    calls = []
    monkeypatch.setattr(app_module, "is_low_spec", lambda: False)
    monkeypatch.setattr(
        app_module.QApplication,
        "setAttribute",
        staticmethod(lambda attribute: calls.append(attribute)),
    )
    app_module._maybe_disable_hardware_acceleration()
    assert calls == []


def test_autostart_escapes_unusual_paths(monkeypatch):
    from src.ui.tray import TrayManager

    unusual = r"C:\Apps\Nimbus&Tools\python.exe"
    monkeypatch.setattr(
        TrayManager,
        "_launch_arguments",
        staticmethod(lambda: [unusual]),
    )

    monkeypatch.setattr("src.ui.tray.platform.system", lambda: "Windows")
    assert TrayManager._startup_content() == f'@start "" "{unusual}"\n'

    monkeypatch.setattr("src.ui.tray.platform.system", lambda: "Darwin")
    assert "<string>C:\\Apps\\Nimbus&amp;Tools\\python.exe</string>" in (TrayManager._startup_content())
