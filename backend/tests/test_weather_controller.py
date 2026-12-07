"""Tes endpoint cuaca dengan service palsu, tanpa jaringan."""

# Starlette mengetik TestClient lewat `httpx2` (belum terpasang), sehingga basedpyright
# melihat method TestClient sebagai unknown. Dua aturan ini dimatikan khusus tes HTTP.
# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false

import datetime as dt
from collections.abc import Iterator
from typing import Any, cast

import pytest
from fastapi.testclient import TestClient

from weather_search.controllers.weather_controller import get_weather_service
from weather_search.exceptions import LocationNotFoundError, WeatherAPIError
from weather_search.main import app
from weather_search.models.current_weather import CurrentWeather
from weather_search.models.daily_weather import DailyWeather
from weather_search.models.location import Location
from weather_search.models.weather_report import WeatherReport


def make_report(city: str) -> WeatherReport:
    return WeatherReport(
        location=Location(name=city, country="Indonesia", latitude=-6.9, longitude=107.6),
        current_weather=CurrentWeather(
            temperature=27.0, precipitation=0.0, weather_code=3, condition="Mendung"
        ),
        daily_history=[
            DailyWeather(
                date=dt.date(2026, 12, 1) + dt.timedelta(days=i),
                temp_max=28.0,
                temp_min=20.0,
                precipitation=0.0,
                weather_code=3,
                condition="Mendung",
            )
            for i in range(7)
        ],
    )


class FakeService:
    """Memenuhi bentuk `WeatherService` tanpa memanggil Open-Meteo."""

    def __init__(self, error: Exception | None = None) -> None:
        self._error: Exception | None = error

    def get_weather_report(self, city: str) -> WeatherReport:
        if self._error is not None:
            raise self._error
        return make_report(city)


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_success_returns_200_and_seven_days(client: TestClient) -> None:
    app.dependency_overrides[get_weather_service] = lambda: FakeService()

    response = client.get("/api/weather", params={"city": "Bandung"})

    assert response.status_code == 200
    body = cast(dict[str, Any], response.json())
    location = cast(dict[str, Any], body["location"])
    assert location["name"] == "Bandung"
    assert len(cast(list[object], body["daily_history"])) == 7


def test_unknown_city_returns_404(client: TestClient) -> None:
    app.dependency_overrides[get_weather_service] = lambda: FakeService(
        LocationNotFoundError("Kota 'zzzzz' tidak ditemukan.")
    )

    response = client.get("/api/weather", params={"city": "zzzzz"})

    assert response.status_code == 404
    body = cast(dict[str, Any], response.json())
    assert "zzzzz" in cast(str, body["detail"])


def test_weather_api_failure_returns_502(client: TestClient) -> None:
    app.dependency_overrides[get_weather_service] = lambda: FakeService(
        WeatherAPIError("Open-Meteo tidak dapat dihubungi.")
    )

    response = client.get("/api/weather", params={"city": "Bandung"})

    assert response.status_code == 502
    body = cast(dict[str, Any], response.json())
    assert cast(str, body["detail"]) == "Gagal mengambil data cuaca"


def test_short_city_returns_422(client: TestClient) -> None:
    response = client.get("/api/weather", params={"city": "a"})

    assert response.status_code == 422
