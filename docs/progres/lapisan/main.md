# `main.py` 🟨

**Status:** 🟨 3 Desember 2026 — `lifespan` + router daftar pantau aktif; router cuaca
menunggu `controllers/weather_controller.py`
**Berkas:** `backend/src/weather_search/main.py`
**Panduan langkah:** [`../../panduan/backend.md`](../../panduan/backend.md) §9

Catatan ini ringkas karena penjelasannya sudah ada di panduan §9; yang ditambahkan di
sini hanya hal yang belum tercakup di sana.

## Isi saat ini

```python
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from weather_search.controllers import watchlist_controller
from weather_search.repositories import init_schema


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Menyiapkan skema SQLite sebelum request pertama, bukan saat import."""
    init_schema()
    yield


app = FastAPI(title="Weather Search API", lifespan=lifespan)
app.include_router(watchlist_controller.router)
```

Tidak ada aturan bisnis, tidak ada `try/except`, tidak ada URL.

## Keputusan

| Hal | Keputusan | Alasan |
| --- | --- | --- |
| CORS | **tidak** ditambahkan | frontend memanggil `/api/...` lewat proxy Vite; tanpa proxy baru perlu CORS |
| skema SQLite | `init_schema()` di `lifespan`, bukan saat import | import tidak boleh punya efek samping; tes mengatur `WEATHER_SEARCH_DB` lebih dulu |
| menutup `httpx.Client` saat shutdown | belum, dibiarkan lewat `@lru_cache` | aplikasi lokal; keputusan ditunda di [`../keputusan.md`](../keputusan.md) |
| router CRUD | `watchlist_router` sudah masuk; `comparison_router` menyusul | urutan `include_router` tidak penting |

Kalau nanti `main.py` sampai berisi `@app.get(...)`, itu tanda endpoint ditulis di
tempat yang salah — pindahkan ke controller.

## Verifikasi

```bash
cd backend
uv run ruff check . && uv run basedpyright && uv run pytest -q
```

Hasil 3 Desember 2026: `ruff` bersih, `basedpyright` 0 error, 28 tes lulus.

Uji HTTP dengan database sementara (`WEATHER_SEARCH_DB=/tmp/crud_test.db`):

| Perintah | Hasil |
| --- | --- |
| `GET /docs` | `200` |
| `POST /api/watchlist` kota valid | `201` |
| `POST /api/watchlist` kota duplikat | `409` |
| `POST /api/watchlist` kota tidak ada | `404` |
| `PATCH /api/watchlist/1` label `null` | `200` |
| `DELETE /api/watchlist/1` dua kali | `204` lalu `404` |

Yang belum bisa diuji: `GET /api/weather` (router belum ada) dan `GET /api/comparison`
(menunggu `weather_service.py`).

## Checklist

- [x] `include_router` memanggil router controller, bukan mendefinisikan endpoint
- [x] tidak ada CORS, URL, atau logika bisnis di sini
- [x] `/docs` menampilkan endpoint daftar pantau dan schema `WatchlistItem`
- [ ] `/docs` menampilkan `GET /api/weather` + schema `WeatherReport`
- [ ] empat status cuaca (200/404/422/502) dilihat sendiri
- [ ] router perbandingan terdaftar
