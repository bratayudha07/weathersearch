# `comparison_controller.py` ✅

**Status:** ✅ terverifikasi 7 Desember 2026 — `GET /api/comparison` selalu `200`,
kegagalan per kota masuk ke barisnya; `ruff` bersih, `basedpyright` 0 error
**Berkas:** `backend/src/weather_search/controllers/comparison_controller.py`
**Kontrak:** [`../../../acuan/requirements-crud.md`](../../../acuan/requirements-crud.md) §5.3

Prasyarat: `services/comparison_service.py` ✅ dan `services/weather_service.py` ✅.
Aturan lapisan ada di [`README.md`](README.md).

## Kode penuh

**Taruh di:** `backend/src/weather_search/controllers/comparison_controller.py`

```python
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
```

## Kenapa memakai `get_weather_service()`

`ComparisonService` hanya butuh objek yang punya `get_weather_report(city)`.
`WeatherService` sudah memenuhi itu. Mengimpor factory dari `weather_controller`
berarti:

- satu `WeatherService` dan satu `WeatherAPIClient` dipakai bersama, bukan dua;
- `@lru_cache` di kedua factory tetap menjaga satu instance per proses;
- tidak ada URL atau `httpx` di controller ini.

## Kenapa tidak ada `try/except`

`GET /api/comparison` **selalu `200`**, termasuk saat satu kota gagal. Kegagalan sudah
ditangani `ComparisonService`: baris yang gagal berisi `report: null` dan `error`,
bukan menggagalkan seluruh respons. Controller cukup mengubah `list[ComparisonRow]`
menjadi `ComparisonResponse`.

Kalau controller menambahkan `try/except` lalu membalas `502`, satu kota salah ketik
akan mengosongkan tabel yang kota lainnya sudah berhasil diambil.

## Verifikasi

| Cek | Hasil 7 Des 2026 |
| --- | --- |
| daftar pantau kosong | `200`, `{"items": []}` |
| Bandung + `zzzzz` | `200`, 2 baris; Bandung punya `report`, `zzzzz` `report: null` + `error` |
| `GET /openapi.json` | memuat `/api/comparison` |
| `test_comparison_controller.py` | 2 tes lulus |
| `uv run ruff check .` | `All checks passed!` |
| `uv run basedpyright` | `0 errors, 0 warnings, 0 notes` |

## Checklist

- [x] `router` punya `prefix="/api"` dan `tags`
- [x] `response_model=ComparisonResponse`
- [x] tidak ada `try/except` yang mengubah kegagalan baris menjadi status HTTP
- [x] tidak membuat `WeatherAPIClient` kedua
- [x] tidak ada `httpx`, URL Open-Meteo, atau SQL di berkas ini
- [x] terdaftar di `main.py`
- [x] `ruff` bersih, `basedpyright` 0 error
- [x] status lapisan dan `docs/progres/README.md` diperbarui
