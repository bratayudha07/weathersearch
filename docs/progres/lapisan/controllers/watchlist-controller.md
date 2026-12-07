# `watchlist_controller.py` ✅

**Status:** ✅ terverifikasi 3 Desember 2026
**Berkas:** `backend/src/weather_search/controllers/watchlist_controller.py`

## Endpoint

Prefix `/api/watchlist`, satu router.

| Method | Path | Sukses | Gagal |
| --- | --- | --- | --- |
| `GET` | `/api/watchlist` | 200 + daftar | — |
| `POST` | `/api/watchlist` | 201 + item | 404 kota tidak ada, 409 duplikat/batas, 422 body, 502 API gagal |
| `PATCH` | `/api/watchlist/{item_id}` | 200 + item | 404 id tidak ada, 409 kota bentrok, 422 body |
| `DELETE` | `/api/watchlist/{item_id}` | 204 tanpa body | 404 id tidak ada |

## Isi final

**Taruh di:** `backend/src/weather_search/controllers/watchlist_controller.py`

```python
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
```

## Keputusan

| Keputusan | Alasan |
| --- | --- |
| `Annotated[..., Depends(...)]`, bukan `= Depends(...)` | `ruff` aturan B008 melarang pemanggilan fungsi di nilai default |
| `@lru_cache` pada factory | satu `WeatherAPIClient` per proses, bukan per request |
| `WatchlistUpdate.model_dump(exclude_unset=True)` | membedakan "tidak dikirim" dari "sengaja `null`" |
| `HTTPException` hanya di sini | service tetap bebas FastAPI |
| `DELETE` mengembalikan `None` dengan status 204 | FastAPI tidak menulis body untuk 204 |

## Bukti verifikasi

```bash
cd backend
uv run ruff check . && uv run basedpyright && uv run pytest -q
```

Hasil: `ruff` bersih, basedpyright 0 warning, 28 tes lulus.

Uji HTTP dengan database sementara:

```text
/docs                                  200
POST Bandung                           201  {"id":1,...,"position":0}
POST bandung                           409  Kota 'bandung' sudah ada...
POST zzzzz                             404  Kota 'zzzzz' tidak ditemukan.
GET  /api/watchlist                    200  [{"id":1,...}]
PATCH {"label": null}                  200  "label":null
DELETE /api/watchlist/1                204
DELETE /api/watchlist/1 (ulang)        404
```

## Pelajaran

- `B008` bukan bug FastAPI, melainkan aturan `ruff` yang ingin `Depends` ditulis lewat
  `Annotated`. Keduanya sah; `Annotated` yang lolos tanpa menambah pengecualian.
- Endpoint baru bisa di-`curl` hanya setelah `main.py` memanggil `include_router`.
