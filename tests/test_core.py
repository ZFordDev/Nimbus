import json
from itertools import pairwise

import pytest

from src.core.settings_storage import DEFAULT_SETTINGS, load_settings, save_settings
from src.core.theme import build_theme, load_theme
from src.providers import DEFAULT_PROVIDER_ID
from src.ui.hud.layout import DEFAULT_LAYOUT, MAX_GEOMETRY, create_widgets, load_layout, save_layout
from src.ui.hud.widgets import WIDGET_TYPES, BaseWidget


@pytest.fixture
def layout_widget(monkeypatch):
    # ZFordDev: exercise layout validation with a widget defined just for the tests.
    class LayoutWidget(BaseWidget):
        widget_type = "test_widget"

    monkeypatch.setitem(WIDGET_TYPES, LayoutWidget.widget_type, LayoutWidget)


def test_settings_round_trip_and_validation(tmp_path):
    target = tmp_path / "settings.json"
    saved = save_settings({**DEFAULT_SETTINGS, "opacity": 0.7}, target)
    assert load_settings(target) == saved
    target.write_text('{"opacity": 4}', encoding="utf-8")
    assert load_settings(target)["opacity"] == DEFAULT_SETTINGS["opacity"]


def test_invalid_json_uses_defaults(tmp_path):
    target = tmp_path / "settings.json"
    target.write_text("not json", encoding="utf-8")
    assert load_settings(target) == DEFAULT_SETTINGS


def test_legacy_settings_keep_appearance_and_position(tmp_path):
    # ZFordDev: old Nimbus settings still place and style the new HUD.
    target = tmp_path / "settings.json"
    target.write_text(
        '{"title": "My Rig", "refresh_interval_ms": 500, "theme": "midnight", "opacity": 0.7,'
        ' "window": {"x": -50, "y": 25}, "custom_theme": {"text": "#FFABCDEF", "track": "#FF123456"}}',
        encoding="utf-8",
    )
    assert load_settings(target) == {
        **DEFAULT_SETTINGS,
        "theme": "midnight",
        "opacity": 0.7,
        "window": {"x": -50, "y": 25},
        "custom_theme": {"text": "#ffabcdef"},
    }


def test_check_updates_defaults_off(tmp_path):
    target = tmp_path / "settings.json"
    target.write_text("{}", encoding="utf-8")
    assert load_settings(target)["check_updates"] is False


def test_unknown_weather_provider_falls_back_to_default(tmp_path):
    # ZFordDev: a provider that is no longer registered should leave a usable selection.
    target = tmp_path / "settings.json"
    target.write_text('{"weather_provider_id": "missing"}', encoding="utf-8")
    assert load_settings(target)["weather_provider_id"] == DEFAULT_PROVIDER_ID


def test_check_updates_requires_boolean(tmp_path):
    target = tmp_path / "settings.json"
    target.write_text('{"check_updates": "yes"}', encoding="utf-8")
    assert load_settings(target)["check_updates"] is False


def test_weather_attribution_snapshots_provider_credit():
    from src.providers import ProviderMetadata, ProviderStatus, WeatherAttribution

    # ZFordDev: the forecast keeps this text, even if the provider list changes later.
    metadata = ProviderMetadata(
        provider_id="example",
        display_name="Example Weather",
        status=ProviderStatus.AVAILABLE,
        attribution_text="Data by Example Weather",
    )
    attribution = WeatherAttribution.from_metadata(metadata)
    assert attribution == WeatherAttribution(
        provider_id="example",
        text="Data by Example Weather",
        source_url=None,
    )


def test_check_updates_round_trips(tmp_path):
    target = tmp_path / "settings.json"
    save_settings({**DEFAULT_SETTINGS, "check_updates": True}, target)
    assert load_settings(target)["check_updates"] is True


def test_layout_round_trip(tmp_path, layout_widget):
    widgets = create_widgets({"widgets": [{"type": "test_widget", "x": 42}]})
    target = tmp_path / "layout.json"
    save_layout(widgets, 300, 400, path=target)
    loaded = load_layout(path=target)
    assert (loaded["width"], loaded["height"]) == (300, 400)
    assert loaded["widgets"] == [{"type": "test_widget", "x": 42, "y": 22, "width": 216, "height": 38}]


@pytest.mark.parametrize("payload", ['{"widgets": 3}', "[" * 5000 + "]" * 5000])
def test_malformed_layout_falls_back_to_defaults(tmp_path, payload):
    # ZFordDev: invalid containers and excessive JSON nesting must use the existing default layout.
    target = tmp_path / "layout.json"
    target.write_text(payload, encoding="utf-8")
    assert load_layout(path=target) == DEFAULT_LAYOUT


@pytest.mark.parametrize(
    "value", [None, True, "bad", 0, -1, 0.5, float("nan"), float("inf"), MAX_GEOMETRY + 1, 10**400]
)
def test_invalid_layout_dimensions_use_defaults(tmp_path, layout_widget, value):
    # ZFordDev: recover each bad dimension independently and retain valid widgets and the other dimension.
    target = tmp_path / "layout.json"
    for field in ("width", "height"):
        target.write_text(
            json.dumps({"width": 400, "height": 300, field: value, "widgets": [{"type": "test_widget"}]}),
            encoding="utf-8",
        )
        loaded = load_layout(path=target)
        assert loaded[field] == DEFAULT_LAYOUT[field]
        assert loaded["height" if field == "width" else "width"] == (300 if field == "width" else 400)
        assert loaded["widgets"] == [{"type": "test_widget"}]


@pytest.mark.parametrize("widgets", [[], [{"type": "cpu"}, {"type": "disk", "disk": "C:"}]])
def test_empty_and_legacy_layouts_keep_frame_dimensions(tmp_path, widgets):
    # ZFordDev: Glint's widget entries can go without throwing out the rest of the layout.
    target = tmp_path / "layout.json"
    target.write_text(json.dumps({"height": 300, "widgets": widgets}), encoding="utf-8")
    loaded = load_layout(path=target)
    assert (loaded["width"], loaded["height"]) == (280, 300)
    assert loaded["widgets"] == (DEFAULT_LAYOUT["widgets"] if widgets else [])


def test_malformed_widget_entries_are_dropped(tmp_path, layout_widget):
    # ZFordDev: filter unsafe geometry and constructor options while preserving valid fractional, unclipped geometry.
    target = tmp_path / "layout.json"
    target.write_text(
        json.dumps(
            {
                "width": MAX_GEOMETRY,
                "height": 1,
                "widgets": [
                    {"type": "test_widget", "x": "abc", "y": 30, "width": 236, "height": 38},
                    {"type": "test_widget", "x": 22, "y": True, "width": 236, "height": 38},
                    {"type": []},
                    {"type": {}},
                    {"type": "test_widget", "self": 0},
                    {"type": "test_widget", "x": float("nan")},
                    {"type": "test_widget", "y": float("inf")},
                    {"type": "test_widget", "x": -MAX_GEOMETRY - 1},
                    {"type": "test_widget", "x": 10**400},
                    {"type": "test_widget", "width": MAX_GEOMETRY + 1},
                    {"type": "test_widget", "width": -1},
                    {"type": "test_widget", "height": 0},
                    {"type": "test_widget", "x": -10.5, "y": MAX_GEOMETRY, "width": MAX_GEOMETRY, "height": 0.5},
                    {"type": "test_widget", "x": -MAX_GEOMETRY},
                ],
            }
        ),
        encoding="utf-8",
    )
    loaded = load_layout(path=target)
    assert (loaded["width"], loaded["height"]) == (MAX_GEOMETRY, 1)
    widgets = create_widgets(loaded)
    assert len(widgets) == 2
    assert widgets[0].bounds.getRect() == (-10.5, MAX_GEOMETRY, MAX_GEOMETRY, 0.5)
    assert widgets[1].bounds.x() == -MAX_GEOMETRY


def test_bundled_default_theme_loads():
    assert load_theme()["colors"]["text"]


def test_custom_theme_defaults_to_empty(tmp_path):
    target = tmp_path / "settings.json"
    target.write_text('{"theme": "default"}', encoding="utf-8")
    assert load_settings(target)["custom_theme"] == {}


def test_custom_theme_round_trips(tmp_path):
    target = tmp_path / "settings.json"
    overrides = {"text": "#FFABCDEF", "warning": "#80FFC850"}
    save_settings({**DEFAULT_SETTINGS, "custom_theme": overrides}, target)
    assert load_settings(target)["custom_theme"] == {"text": "#ffabcdef", "warning": "#80ffc850"}


def test_custom_theme_filters_invalid_entries(tmp_path):
    target = tmp_path / "settings.json"
    target.write_text(
        '{"custom_theme": {"text": "#FFABCDEF", "bogus": "#112233", "border": "not-a-color", "track": 7}}',
        encoding="utf-8",
    )
    assert load_settings(target)["custom_theme"] == {"text": "#ffabcdef"}


def test_build_theme_merges_overrides_and_ignores_junk():
    merged = build_theme("default", {"text": "#ABCDEF", "bogus": "#112233", "border": "nope"})
    assert merged["colors"]["text"] == "#ffabcdef"  # canonical #aarrggbb, alpha preserved
    assert "bogus" not in merged["colors"]
    assert merged["colors"]["border"] == load_theme("default")["colors"]["border"]


def test_build_theme_does_not_mutate_base_theme():
    base = load_theme("default")
    build_theme("default", {"warning": "#FFFF0000"})
    assert load_theme("default")["colors"]["warning"] == base["colors"]["warning"]


def test_nimbus_version_matches_pyproject():
    from src.core import version as version_module

    with version_module.PYPROJECT.open("rb") as source:
        expected = version_module.tomllib.load(source)["project"]["version"]
    assert version_module.nimbus_version() == expected


def test_update_is_newer_matrix():
    from src.core.update import is_newer

    assert is_newer("1.0.5", "1.0.4") is True
    assert is_newer("1.0.4", "1.0.4") is False  # equal -> up to date
    assert is_newer("1.0.3", "1.0.4") is False  # older latest -> up to date
    assert is_newer("banana", "1.0.4") is False  # malformed -> up to date
    assert is_newer(None, "1.0.4") is False
    assert is_newer("2.0.0", "1.9.9") is True


def test_update_compares_release_candidates():
    from src.core.update import is_newer

    # ZFordDev: compare release numbers first, then candidate numbers, with the final version last.
    versions = ["1.0.7", "1.0.8rc1", "1.0.8rc2", "1.0.8rc10", "1.0.8"]
    for older, newer in pairwise(versions):
        assert is_newer(newer, older)
        assert not is_newer(older, newer)
    assert not is_newer("1.0.8rc1", "1.0.8rc1")
    assert not is_newer("1.0.9rc", "1.0.8")
    assert is_newer("1.0.2.5", "1.0.2")  # Historical Nimbus tag.


def test_update_urls_derived_from_pyproject():
    from src.core import update as update_module

    assert update_module.latest_release_url() == "https://api.github.com/repos/ZFordDev/Nimbus/releases/latest"
    assert update_module.releases_page_url() == "https://github.com/ZFordDev/Nimbus/releases/latest"


def test_repo_url_falls_back_to_installed_metadata(monkeypatch, tmp_path):
    # Regression: shipped installs have no pyproject.toml; the repository URL
    # must come from the bundled dist-info metadata instead.
    from src.core import update as update_module

    monkeypatch.setattr(update_module, "PYPROJECT", tmp_path / "missing.toml")
    assert update_module.repo_url() == "https://github.com/ZFordDev/Nimbus"
    assert update_module.latest_release_url() == "https://api.github.com/repos/ZFordDev/Nimbus/releases/latest"


def test_repo_url_requires_repository_entry(monkeypatch, tmp_path):
    import importlib.metadata

    from src.core import update as update_module

    monkeypatch.setattr(update_module, "PYPROJECT", tmp_path / "missing.toml")

    class Meta:
        def get_all(self, key):
            return ["Source, https://example.invalid/nimbus"]

    monkeypatch.setattr(importlib.metadata, "metadata", lambda name: Meta())
    assert update_module.repo_url() is None


def test_repo_url_none_when_uninstalled(monkeypatch, tmp_path):
    import importlib.metadata

    from src.core import update as update_module

    monkeypatch.setattr(update_module, "PYPROJECT", tmp_path / "missing.toml")

    def no_metadata(name):
        raise importlib.metadata.PackageNotFoundError

    monkeypatch.setattr(importlib.metadata, "metadata", no_metadata)
    assert update_module.repo_url() is None


def test_latest_version_strips_tag_prefix(monkeypatch):
    from src.core import update as update_module

    monkeypatch.setattr(update_module, "_fetch_json", lambda url: {"tag_name": "v1.0.5"})
    assert update_module.latest_version() == "1.0.5"


@pytest.mark.parametrize("payload", [{"tag_name": "v1.0.8rc1"}, {"tag_name": "v1.0.8", "prerelease": True}])
def test_latest_version_ignores_prereleases(monkeypatch, payload):
    from src.core import update as update_module

    # ZFordDev: neither a candidate tag nor a prerelease flag can trigger a stable update notification.
    monkeypatch.setattr(update_module, "_fetch_json", lambda url: payload)
    assert update_module.latest_version() is None


def test_latest_version_failure_never_nags(monkeypatch):
    from src.core import update as update_module
    from src.core.update import is_newer

    monkeypatch.setattr(update_module, "_fetch_json", lambda url: None)
    assert update_module.latest_version() is None
    # A malformed returned tag must still resolve to "up to date".
    monkeypatch.setattr(update_module, "_fetch_json", lambda url: {"tag_name": "latest"})
    assert is_newer(update_module.latest_version(), "1.0.4") is False


def test_fetch_json_failure_is_failsafe(monkeypatch):
    from src.core import update as update_module

    def offline(url, timeout=5.0):
        raise OSError("offline")

    monkeypatch.setattr(update_module.urllib.request, "urlopen", offline)
    assert update_module._fetch_json("https://example.invalid/") is None


def test_low_spec_falls_back_when_cores_and_ram_are_legacy(monkeypatch):
    from src.core import compat

    monkeypatch.setattr(compat, "_logical_cores", lambda: 4)
    monkeypatch.setattr(compat, "_total_memory", lambda: 6 * 1024**3)
    assert compat.is_low_spec() is True


def test_low_spec_requires_both_undersized_metrics(monkeypatch):
    from src.core import compat

    # Plenty of RAM but few cores -> not legacy enough to degrade rendering.
    monkeypatch.setattr(compat, "_logical_cores", lambda: 2)
    monkeypatch.setattr(compat, "_total_memory", lambda: 32 * 1024**3)
    assert compat.is_low_spec() is False


def test_low_spec_tolerates_missing_probes(monkeypatch):
    from src.core import compat

    monkeypatch.setattr(compat, "_logical_cores", lambda: None)
    monkeypatch.setattr(compat, "_total_memory", lambda: None)
    assert compat.is_low_spec() is False
