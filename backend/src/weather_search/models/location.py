from pydantic import BaseModel


class Location(BaseModel):
    """Lokasi hasil geocoding Open-Meteo."""

    name: str
    country: str
    latitude: float
    longitude: float
