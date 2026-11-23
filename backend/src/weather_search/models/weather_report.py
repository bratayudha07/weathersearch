from pydantic import BaseModel, Field

from weather_search.models.current_weather import CurrentWeather
from weather_search.models.daily_weather import DailyWeather
from weather_search.models.location import Location


class WeatherReport(BaseModel):
    """Laporan cuaca lengkap untuk satu lokasi."""

    location: Location
    current_weather: CurrentWeather
    daily_history: list[DailyWeather] = Field(min_length=7, max_length=7)
