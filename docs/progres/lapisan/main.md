# `main.py` ✅

**Status:** ✅ terverifikasi 7 Desember 2026 — `lifespan` + router daftar pantau +
router cuaca aktif; `/docs` 200; `ruff` bersih, `basedpyright` 0 error
**Berkas:** `backend/src/weather_search/main.py`
**Panduan langkah:** [`../../panduan/backend.md`](../../panduan/backend.md) §9

Catatan ini ringkas karena penjelasannya sudah ada di panduan §9; yang ditambahkan di
sini hanya hal yang belum tercakup di sana.

## Kode penuh yang dituju

**Taruh di:** `backend/src/weather_search/main.py`

Isi di bawah adalah berkas yang sekarang berjalan di repo: router daftar pantau,
cuaca, dan perbandingan sudah terdaftar.

```python
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from weather_search.controllers import (
    comparison_controller,
    watchlist_controller,
    weather_controller,
)
from weather_search.repositories import init_schema


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Menyiapkan skema SQLite sebelum request pertama, bukan saat import."""
    init_schema()
    yield


app = FastAPI(title="Weather Search API", lifespan=lifespan)
app.include_router(watchlist_controller.router)
app.include_router(weather_controller.router)
app.include_router(comparison_controller.router)
```

Tidak ada aturan bisnis, tidak ada `try/except`, tidak ada URL.

## Keputusan

| Hal | Keputusan | Alasan |
| --- | --- | --- |
| CORS | **tidak** ditambahkan | frontend memanggil `/api/...` lewat proxy Vite; tanpa proxy baru perlu CORS |
| skema SQLite | `init_schema()` di `lifespan`, bukan saat import | import tidak boleh punya efek samping; tes mengatur `WEATHER_SEARCH_DB` lebih dulu |
| menutup `httpx.Client` saat shutdown | belum, dibiarkan lewat `@lru_cache` | aplikasi lokal; keputusan ditunda di [`../keputusan.md`](../keputusan.md) |
| router | `watchlist_router`, `weather_router`, dan `comparison_router` masuk | urutan `include_router` tidak penting |

Kalau nanti `main.py` sampai berisi `@app.get(...)`, itu tanda endpoint ditulis di
tempat yang salah — pindahkan ke controller.

## Verifikasi

```bash
cd backend
uv run ruff check . && uv run basedpyright && uv run pytest -q
```

Hasil 7 Desember 2026: `ruff` bersih, `basedpyright` `0 errors, 0 warnings`, 39 tes
lulus.

Uji HTTP dengan database sementara (`WEATHER_SEARCH_DB=/tmp/weather-search-check.db`,
lewat `TestClient`):

| Perintah | Hasil |
| --- | --- |
| `GET /docs` | `200` |
| `GET /openapi.json` | memuat `/api/watchlist`, `/api/watchlist/{item_id}`, `/api/weather`, `/api/comparison` |
| `GET /api/weather?city=Bandung` | `200`, 7 hari |
| `GET /api/weather?city=zzzzz` | `404` |
| `GET /api/weather?city=a` | `422` |
| `GET /api/weather` saat service melempar `WeatherAPIError` | `502` (tes dengan service palsu) |
| `GET /api/comparison` daftar kosong | `200`, `{"items": []}` |
| `GET /api/comparison` berisi Bandung + `zzzzz` | `200`, Bandung `report` ada, `zzzzz` `report: null` + `error` |
| `POST /api/watchlist` kota valid | `201` (3 Des 2026) |
| `POST /api/watchlist` kota duplikat | `409` (3 Des 2026) |
| `POST /api/watchlist` kota tidak ada | `404` (3 Des 2026) |
| `PATCH /api/watchlist/1` label `null` | `200` (3 Des 2026) |
| `DELETE /api/watchlist/1` dua kali | `204` lalu `404` (3 Des 2026) |

Status `502` diuji dengan mengganti dependency service menjadi objek yang melempar
`WeatherAPIError`, bukan dengan mematikan internet. Jalur kode dan terjemahan statusnya
sama.

## Checklist

- [x] `include_router` memanggil router controller, bukan mendefinisikan endpoint
- [x] tidak ada CORS, URL, atau logika bisnis di sini
- [x] `/docs` menampilkan endpoint daftar pantau dan schema `WatchlistItem`
- [x] `/docs` menampilkan `GET /api/weather` + schema `WeatherReport`
- [x] empat status cuaca (200/404/422/502) teruji
- [x] router perbandingan terdaftar
