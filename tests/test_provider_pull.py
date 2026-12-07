import io
import sys
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

import pytest

from src import cli
from src.providers import open_meteo


@pytest.mark.parametrize(
    ("args", "coordinates"),
    [([], ("-27.47", "153.03")), (["--lat", "52.52", "--lon", "13.41"], ("52.52", "13.41"))],
)
def test_provider_pull_writes_raw_json(monkeypatch, capfdbinary, args, coordinates):
    # ZFordDev: keep formatting and values intact so a dump is useful when comparing providers.
    payload = b'{ "current": {},\n"hourly": {}, "daily": {} }'
    request = Mock(return_value=io.BytesIO(payload))
    monkeypatch.setattr(open_meteo, "urlopen", request)
    monkeypatch.setattr(sys, "argv", ["nimbus", "--pp", "open-meteo", *args])

    assert cli.main() == 0
    assert capfdbinary.readouterr() == (payload, b"")
    request.assert_called_once()
    url = urlsplit(request.call_args.args[0])
    assert (url.scheme, url.netloc, url.path) == ("https", "api.open-meteo.com", "/v1/forecast")
    query = parse_qs(url.query)
    assert (query["latitude"][0], query["longitude"][0]) == coordinates
    assert {"current", "hourly", "daily"} <= query.keys()
    assert request.call_args.kwargs["timeout"] > 0


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["--pp", "bom"], "invalid choice"),
        (["--pp", "open-meteo", "--lat", "1"], "must be supplied together"),
        (["--pp", "open-meteo", "--lat", "nan", "--lon", "1"], "latitude must be between"),
    ],
)
def test_invalid_provider_pull_arguments_skip_request(monkeypatch, capsys, args, message):
    # ZFordDev: reject bad input before asking anyone for the weather.
    request = Mock()
    monkeypatch.setattr(open_meteo, "urlopen", request)
    monkeypatch.setattr(sys, "argv", ["nimbus", *args])
    with pytest.raises(SystemExit, match="2"):
        cli.main()
    captured = capsys.readouterr()
    assert captured.out == ""
    assert message in captured.err
    request.assert_not_called()


@pytest.mark.parametrize(
    ("payload", "error", "message"),
    [
        (b"", TimeoutError, "Could not connect"),
        (b"", HTTPError("", 429, "Too Many Requests", None, None), "HTTP 429"),
        (b"not json", None, "invalid forecast response"),
        (b'{"error": true}', None, "invalid forecast response"),
    ],
)
def test_failed_provider_pull_leaves_stdout_empty(monkeypatch, capfdbinary, payload, error, message):
    # ZFordDev: failed pulls should never leave an error message in the JSON file.
    monkeypatch.setattr(open_meteo, "urlopen", Mock(return_value=io.BytesIO(payload), side_effect=error))
    monkeypatch.setattr(sys, "argv", ["nimbus", "--pp", "open-meteo"])

    assert cli.main() == 1
    captured = capfdbinary.readouterr()
    assert captured.out == b""
    assert message.encode() in captured.err


def test_cli_keeps_desktop_launch_available(monkeypatch):
    # ZFordDev: still let Qt see its own options on a normal desktop launch.
    launch = Mock(return_value=0)
    monkeypatch.setitem(sys.modules, "src.app", SimpleNamespace(main=launch))
    monkeypatch.setattr(sys, "argv", ["nimbus", "-platform", "offscreen"])

    assert cli.main() == 0
    launch.assert_called_once_with()
