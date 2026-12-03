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
