"""Refresh the HUD forecast without blocking desktop interaction."""

from datetime import UTC, datetime
from http.client import HTTPException

from PyQt6.QtCore import QObject, QThread, QTimer, pyqtSignal

from src.core.weather import Coordinates, ForecastSnapshot
from src.providers import open_meteo


class _ForecastRequest(QThread):
    def __init__(self, location: Coordinates) -> None:
        super().__init__()
        self.location = location
        self.snapshot: ForecastSnapshot | None = None

    def run(self) -> None:
        # ZFordDev: a slow forecast should never hold up the HUD.
        try:
            response = open_meteo.fetch_forecast(self.location.latitude, self.location.longitude)
            self.snapshot = open_meteo.parse_forecast(
                response, requested_location=self.location, fetched_at=datetime.now(UTC)
            )
        except (OSError, HTTPException, TypeError, ValueError, RecursionError):
            return


class WeatherFeed(QObject):
    changed = pyqtSignal()

    def __init__(self, parent: QObject) -> None:
        super().__init__(parent)
        self.location: Coordinates | None = None
        self.snapshot: ForecastSnapshot | None = None
        self._failed = False
        self._request: _ForecastRequest | None = None
        self._timer = QTimer(self, interval=15 * 60_000)
        self._timer.timeout.connect(self.refresh)

    @property
    def status(self) -> str:
        if self.location is None:
            return "Choose Open-Meteo in Settings"
        if self.snapshot is not None:
            return "Last update" if self._failed else "As of"
        return "Weather unavailable" if self._failed else "Fetching weather..."

    def use_location(self, location: Coordinates | None) -> None:
        if location == self.location:
            return
        self.location = location
        self.snapshot = None
        self._failed = False
        self._timer.stop()
        self.refresh()
        self.changed.emit()

    def refresh(self) -> None:
        if self.location is None or self._request is not None:
            return
        self._request = _ForecastRequest(self.location)
        self._request.finished.connect(self._request_finished)
        self._request.start()
        self._timer.start()

    def _request_finished(self) -> None:
        request = self._request
        if request is None:
            return
        if not request.wait(0):
            QTimer.singleShot(10, self._request_finished)
            return
        self._request = None
        request.deleteLater()
        # ZFordDev: a result from the old location can't replace the one just selected.
        if request.location != self.location:
            self.refresh()
            return
        snapshot = request.snapshot
        self._failed = snapshot is None or snapshot.current is None
        if snapshot is not None and snapshot.current is not None:
            self.snapshot = snapshot
        self.changed.emit()

    def stop(self) -> None:
        self.location = None
        self._timer.stop()

    def is_idle(self) -> bool:
        return self._request is None or self._request.wait(0)
