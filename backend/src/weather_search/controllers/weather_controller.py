"""Endpoint cuaca. Menerjemahkan HTTP <-> service, tanpa aturan bisnis."""

from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from weather_search.clients.weather_api_client import WeatherAPIClient
from weather_search.exceptions import LocationNotFoundError, WeatherAPIError
from weather_search.models.weather_report import WeatherReport
from weather_search.services.weather_service import WeatherService

router = APIRouter(prefix="/api", tags=["weather"])


@lru_cache
def get_weather_service() -> WeatherService:
    """Satu service dan satu client untuk seluruh proses."""
    return WeatherService(WeatherAPIClient())


ServiceDep = Annotated[WeatherService, Depends(get_weather_service)]


@router.get("/weather", response_model=WeatherReport)
def search_weather(
    service: ServiceDep,
    city: Annotated[str, Query(min_length=2, description="Nama kota")],
) -> WeatherReport:
    try:
        return service.get_weather_report(city)
    except LocationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Kota '{city}' tidak ditemukan.") from exc
    except WeatherAPIError as exc:
        raise HTTPException(status_code=502, detail="Gagal mengambil data cuaca") from exc
