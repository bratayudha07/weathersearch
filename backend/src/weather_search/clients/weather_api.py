from typing import Any, Protocol


class WeatherApi(Protocol):
    """
    Bentuk client yang dibutuhkan service. Client asli dan fake sama-sama cocok.
    """

    def search_location(self, city: str) -> dict[str, Any]: ...

    def get_current_weather(self, latitude: float, longitude: float) -> dict[str, Any]: ...

    def get_historical_weather(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> dict[str, Any]: ...
