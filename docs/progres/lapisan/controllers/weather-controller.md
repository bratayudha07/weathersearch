# `weather_controller.py` ✅

**Status:** ✅ terverifikasi 7 Desember 2026 — HTTP 200/404/422 lewat `TestClient`;
`ruff` bersih, `basedpyright` 0 error
**Berkas:** `backend/src/weather_search/controllers/weather_controller.py`
**Panduan langkah:** [`../../../panduan/backend.md`](../../../panduan/backend.md) §8
**Kontrak:** [`../../../acuan/requirements.md`](../../../acuan/requirements.md) §7

Prasyarat: `services/weather_service.py` sudah ada. Aturan lapisan ada di
[`README.md`](README.md).

## Kode penuh yang dituju

**Taruh di:** `backend/src/weather_search/controllers/weather_controller.py`

```python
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
    """Satu service (dan satu client) untuk seluruh proses."""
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
        raise HTTPException(
            status_code=404, detail=f"Kota '{city}' tidak ditemukan."
        ) from exc
    except WeatherAPIError as exc:
        raise HTTPException(status_code=502, detail="Gagal mengambil data cuaca.") from exc
```

Satu `APIRouter` berisi satu endpoint. Controller tidak menghitung apa pun; ia
memvalidasi input, memanggil service, lalu menerjemahkan exception menjadi status HTTP.

## Tiga bagian dan alasannya

| Bagian | Kenapa begitu |
| --- | --- |
| `APIRouter(prefix="/api")` | `main.py` cukup `include_router(router)`; URL tidak ditulis dua kali |
| `@lru_cache` pada factory | `WeatherAPIClient` memelihara koneksi; tanpa cache, client baru dibuat tiap request |
| `response_model=WeatherReport` | `/docs` menampilkan bentuk balasan, dan respons ikut divalidasi |

`Depends(get_weather_service)` adalah dependency injection FastAPI: endpoint meminta
service, bukan membuatnya. Itu juga yang membuat tes bisa mengganti service dengan
objek palsu kelak.

## Peta status

| Status | Kapan | Dari mana |
| --- | --- | --- |
| `200` | laporan terbentuk | — |
| `404` | kota tidak dikenal | `LocationNotFoundError` |
| `422` | `city` kosong atau < 2 karakter | otomatis oleh `Query(min_length=2)` |
| `502` | Open-Meteo gagal atau data tidak lengkap | `WeatherAPIError` |

Terjemahan exception ada di blok `try/except` pada kode penuh di atas.
`from exc` menyimpan penyebab asli. Tanpa itu, log server kehilangan jejak apakah
masalahnya jaringan, status 4xx, atau data yang tidak lengkap.

## Jebakan

| Jebakan | Akibat |
| --- | --- |
| memanggil `WeatherAPIClient` langsung di endpoint | service terlewati; aturan bisnis dan penanganan error hilang |
| `return report.model_dump()` | `response_model` tidak berguna; schema `/docs` hilang |
| `except Exception: return {"error": ...}` | kegagalan dibalas `200`; frontend tidak bisa membedakan sukses dan gagal |
| tidak memakai `Query(min_length=2)` | `?city=` kosong lolos sampai ke geocoding |
| `HTTPException` dilempar dari service | lapisan bocor; service jadi tahu HTTP |

## Hasil verifikasi (7 Desember 2026)

`main.py` sudah memanggil `include_router(router)`. Uji dilakukan dengan
`fastapi.testclient.TestClient` dan database sementara, bukan `curl`:

| Permintaan | Hasil |
| --- | --- |
| `GET /api/weather?city=Bandung` | `200`, `location.name = "Kota Bandung"`, `daily_history` 7 item |
| `GET /api/weather?city=zzzzz` | `404`, `{"detail": "Kota 'zzzzz' tidak ditemukan."}` |
| `GET /api/weather?city=a` | `422` (dari `Query(min_length=2)`) |
| `GET /docs` | `200`, `GET /api/weather` muncul di OpenAPI |
| `uv run ruff check .` | `All checks passed!` |
| `uv run basedpyright` | `0 errors, 0 warnings, 0 notes` |

`502` belum diuji dengan mematikan internet; jalur kodenya ada di blok `try/except`
dan sudah diperiksa tipe.

## Checklist

- [x] `router` punya `prefix="/api"` dan `tags`
- [x] factory service memakai `@lru_cache`
- [x] `city` memakai `Query(..., min_length=2)`
- [x] `response_model=WeatherReport`
- [x] `LocationNotFoundError` -> 404, `WeatherAPIError` -> 502, keduanya `from exc`
- [x] tidak ada `httpx`, URL Open-Meteo, atau SQL di berkas ini
- [x] tiga skenario HTTP memberi 200 / 404 / 422 (lewat `TestClient`)
- [x] `ruff` bersih, `basedpyright` 0 error
- [x] status lapisan dan `docs/progres/README.md` diperbarui
