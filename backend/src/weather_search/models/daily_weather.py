import datetime as dt

from pydantic import BaseModel


class DailyWeather(BaseModel):
    """Ringkasan cuaca satu hari."""

    date: dt.date
    temp_max: float
    temp_min: float
    precipitation: float
    weather_code: int
    condition: str
