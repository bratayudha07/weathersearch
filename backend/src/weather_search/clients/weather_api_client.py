from collections.abc import Mapping
from typing import Any, cast

import httpx

from weather_search.exceptions import WeatherAPIError

ParamValue = str | int | float


class WeatherAPIClient:
    def __init__(self) -> None:
        self._base_url: str = "https://api.open-meteo.com/v1/forecast"
        self._geocoding_url: str = "https://geocoding-api.open-meteo.com/v1/search"
        self._archive_url: str = "https://archive-api.open-meteo.com/v1/archive"
        self._http: httpx.Client = httpx.Client(timeout=10.0)

    def _get(self, url: str, params: Mapping[str, ParamValue]) -> dict[str, Any]:
        try:
            response = self._http.get(url, params=params)
            _ = response.raise_for_status()
            return cast(dict[str, Any], response.json())
        except httpx.HTTPError as exc:
            raise WeatherAPIError("Layanan cuaca tidak dapat dihubungi.") from exc

    def search_location(self, city: str) -> dict[str, Any]:
        return self._get(self._geocoding_url, {"name": city, "count": 1, "language": "id"})

    def get_current_weather(self, latitude: float, longitude: float) -> dict[str, Any]:
        return self._get(
            self._base_url,
            {
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,precipitation,weather_code",
                "timezone": "auto",
            },
        )

    def get_historical_weather(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> dict[str, Any]:
        return self._get(
            self._archive_url,
            {
                "latitude": latitude,
                "longitude": longitude,
                "start_date": start_date,
                "end_date": end_date,
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
                "timezone": "auto",
            },
        )
