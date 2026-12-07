"""Tes `services/weather_service.py` dengan client palsu, tanpa jaringan."""

import datetime as dt
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from weather_search.exceptions import LocationNotFoundError, WeatherAPIError
from weather_search.services.weather_service import WeatherService


class FakeClient:
    """Memenuhi `WeatherApi` tanpa menyentuh internet."""

    def __init__(self, *, history_days: int = 7, found: bool = True) -> None:
        self._history_days: int = history_days
        self._found: bool = found
        self.start_date: str | None = None
        self.end_date: str | None = None

    def search_location(self, city: str) -> dict[str, Any]:
        _ = city
        if not self._found:
            return {}
        return {
            "results": [
                {
                    "name": "Bandung",
                    "country": "Indonesia",
                    "latitude": -6.92,
                    "longitude": 107.61,
                }
            ]
        }

    def get_current_weather(self, latitude: float, longitude: float) -> dict[str, Any]:
        _ = (latitude, longitude)
        return {
            "timezone": "Asia/Jakarta",
            "current": {
                "temperature_2m": 27.4,
                "precipitation": 0.0,
                "weather_code": 3,
            },
        }

    def get_historical_weather(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> dict[str, Any]:
        _ = (latitude, longitude)
        self.start_date = start_date
        self.end_date = end_date
        start = dt.date.fromisoformat(start_date)
        days = [(start + dt.timedelta(days=i)).isoformat() for i in range(self._history_days)]
        return {
            "daily": {
                "time": days,
                "temperature_2m_max": [30.0] * self._history_days,
                "temperature_2m_min": [21.0] * self._history_days,
                "precipitation_sum": [0.0] * self._history_days,
                "weather_code": [3] * self._history_days,
            }
        }


def test_report_has_seven_days() -> None:
    report = WeatherService(FakeClient()).get_weather_report("Bandung")

    assert len(report.daily_history) == 7
    dates = [day.date for day in report.daily_history]
    assert dates == sorted(dates)


def test_unknown_city_raises_location_not_found() -> None:
    with pytest.raises(LocationNotFoundError):
        _ = WeatherService(FakeClient(found=False)).get_weather_report("zzzzz")


def test_incomplete_history_raises_weather_api_error() -> None:
    with pytest.raises(WeatherAPIError):
        _ = WeatherService(FakeClient(history_days=6)).get_weather_report("Bandung")


def test_current_weather_mapping() -> None:
    report = WeatherService(FakeClient()).get_weather_report("Bandung")

    assert report.current_weather.temperature == 27.4
    assert report.current_weather.weather_code == 3
    assert report.current_weather.condition == "Mendung"


def test_history_window_uses_location_timezone() -> None:
    client = FakeClient()
    _ = WeatherService(client).get_weather_report("Bandung")

    today = dt.datetime.now(ZoneInfo("Asia/Jakarta")).date()
    assert client.end_date == (today - dt.timedelta(days=1)).isoformat()
    assert client.start_date == (today - dt.timedelta(days=7)).isoformat()
