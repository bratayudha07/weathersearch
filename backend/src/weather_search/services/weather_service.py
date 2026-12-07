import datetime as dt
from collections.abc import Mapping
from typing import cast
from zoneinfo import ZoneInfo

from pydantic import ValidationError

from weather_search.clients.weather_api import WeatherApi
from weather_search.exceptions import LocationNotFoundError, WeatherAPIError
from weather_search.models.current_weather import CurrentWeather
from weather_search.models.daily_weather import DailyWeather
from weather_search.models.location import Location
from weather_search.models.weather_report import WeatherReport
from weather_search.weather_codes import weather_code_to_text


class WeatherService:
    def __init__(self, api_client: WeatherApi) -> None:
        self._api_client: WeatherApi = api_client

    def get_weather_report(self, city: str) -> WeatherReport:
        # tahap 1
        raw_location = self._api_client.search_location(city)
        results = raw_location.get("results")
        if not results:
            raise LocationNotFoundError(f"Kota '{city}' tidak ditemukan.")
        try:
            # Tahap 2
            top = cast("Mapping[str, object]", results[0])
            location = Location.model_validate(top)

            # Tahap 3
            raw_now = self._api_client.get_current_weather(location.latitude, location.longitude)
            now = cast("Mapping[str, object]", raw_now["current"])
            code_now = cast(int, now["weather_code"])
            current = CurrentWeather(
                temperature=cast(float, now["temperature_2m"]),
                precipitation=cast(float, now["precipitation"]),
                weather_code=code_now,
                condition=weather_code_to_text(code_now),
            )

            # Tahap 4
            timezone = cast(str, raw_now["timezone"])
            today = dt.datetime.now(ZoneInfo(timezone)).date()
            raw_history = self._api_client.get_historical_weather(
                location.latitude,
                location.longitude,
                start_date=(today - dt.timedelta(days=7)).isoformat(),
                end_date=(today - dt.timedelta(days=1)).isoformat(),
            )

            # Tahap 5
            daily = cast("Mapping[str, list[object]]", raw_history["daily"])
            days = [dt.date.fromisoformat(day) for day in cast("list[str]", daily["time"])]
            temp_maxes = cast("list[float]", daily["temperature_2m_max"])
            temp_mins = cast("list[float]", daily["temperature_2m_min"])
            rains = cast("list[float]", daily["precipitation_sum"])
            codes = cast("list[int]", daily["weather_code"])
            history = [
                DailyWeather(
                    date=day,
                    temp_max=temp_max,
                    temp_min=temp_min,
                    precipitation=rain,
                    weather_code=code,
                    condition=weather_code_to_text(code),
                )
                for day, temp_max, temp_min, rain, code in zip(
                    days, temp_maxes, temp_mins, rains, codes, strict=True
                )
            ]

            # Tahap 6
            return WeatherReport(
                location=location,
                current_weather=current,
                daily_history=history,
            )
        except (ValidationError, KeyError, IndexError, TypeError, ValueError) as exc:
            raise WeatherAPIError("Data cuaca dari penyedia tidak lengkap.") from exc
