"""Endpoint CRUD daftar pantau. Hanya menerjemahkan HTTP <-> service."""

from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status

from weather_search.clients.weather_api_client import WeatherAPIClient
from weather_search.exceptions import (
    LocationNotFoundError,
    WatchlistConflictError,
    WatchlistItemNotFoundError,
    WeatherAPIError,
)
from weather_search.models.watchlist_item import (
    WatchlistCreate,
    WatchlistItem,
    WatchlistUpdate,
)
from weather_search.services.watchlist_service import WatchlistService

router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])


@lru_cache
def get_watchlist_service() -> WatchlistService:
    """Satu service (dan satu client) untuk seluruh proses."""
    return WatchlistService(WeatherAPIClient())


ServiceDep = Annotated[WatchlistService, Depends(get_watchlist_service)]
ItemId = Annotated[int, Path(ge=1, description="id item daftar pantau")]


@router.get("", response_model=list[WatchlistItem])
def list_items(service: ServiceDep) -> list[WatchlistItem]:
    return service.list_items()


@router.post("", response_model=WatchlistItem, status_code=status.HTTP_201_CREATED)
def create_item(payload: WatchlistCreate, service: ServiceDep) -> WatchlistItem:
    try:
        return service.add_item(payload.city, payload.label)
    except LocationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except WatchlistConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except WeatherAPIError as exc:
        raise HTTPException(
            status_code=502, detail="Gagal mengambil data dari Open-Meteo."
        ) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.patch("/{item_id}", response_model=WatchlistItem)
def update_item(payload: WatchlistUpdate, item_id: ItemId, service: ServiceDep) -> WatchlistItem:
    patch = payload.model_dump(exclude_unset=True)
    try:
        return service.update_item(item_id, patch)
    except WatchlistItemNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except WatchlistConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: ItemId, service: ServiceDep) -> None:
    try:
        service.remove_item(item_id)
    except WatchlistItemNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
