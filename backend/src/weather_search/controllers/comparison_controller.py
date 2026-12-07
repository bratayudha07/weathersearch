"""Endpoint perbandingan cuaca. Selalu `200`; kegagalan dilaporkan per baris."""

from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends

from weather_search.controllers.weather_controller import get_weather_service
from weather_search.models.comparison_row import ComparisonResponse
from weather_search.services.comparison_service import ComparisonService

router = APIRouter(prefix="/api", tags=["comparison"])


@lru_cache
def get_comparison_service() -> ComparisonService:
    """Memakai service cuaca yang sama supaya client HTTP tidak dibuat dua kali."""
    return ComparisonService(get_weather_service())


ServiceDep = Annotated[ComparisonService, Depends(get_comparison_service)]


@router.get("/comparison", response_model=ComparisonResponse)
def get_comparison(service: ServiceDep) -> ComparisonResponse:
    return ComparisonResponse(items=service.get_comparison())
