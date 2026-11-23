from pydantic import BaseModel


class CurrentWeather(BaseModel):
    """Kondisi cuaca saat ini di satu lokasi."""

    temperature: float
    precipitation: float
    weather_code: int
    condition: str
