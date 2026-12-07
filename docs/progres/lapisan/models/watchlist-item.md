# `watchlist_item.py`

Satu kota yang dipantau pengguna. Model ini dipakai tiga lapisan sekaligus:
`repositories` membuatnya dari baris SQLite, `services` mengembalikannya, dan
`controllers` mengubahnya menjadi JSON.

**Status:** ✅ terverifikasi 2 Desember 2026.

## Field

| Field | Tipe | Aturan | Kenapa |
| --- | --- | --- | --- |
| `id` | `int` | `ge=1` | id SQLite mulai dari 1; 0 atau negatif berarti data rusak |
| `city` | `str` | 1–100 karakter | batas atas menjaga kolom tetap wajar; kosong tidak masuk akal |
| `label` | `str \| None` | maks 100, default `None` | nama pilihan pengguna; boleh kosong |
| `position` | `int` | `ge=0` | 0 = paling atas |
| `created_at` | `datetime` | wajib | Pydantic menerima teks ISO dari SQLite dan mengubahnya jadi `datetime` |

## Isi final

**Taruh di:** `backend/src/weather_search/models/watchlist_item.py`

```python
from datetime import datetime

from pydantic import BaseModel, Field


class WatchlistItem(BaseModel):
    """Satu item daftar pantau (watchlist) — kota yang dipantau pengguna."""

    id: int = Field(ge=1, description="Identitas unik, primary key SQLite")
    city: str = Field(
        min_length=1, max_length=100, description="Nama kota sebagaimana dikembalikan geocoding"
    )
    label: str | None = Field(
        default=None, max_length=100, description="Nama pilihan pengguna, bisa null"
    )
    position: int = Field(ge=0, description="Urutan tampil, 0 = paling atas")
    created_at: datetime = Field(description="Waktu dibuat, ISO 8601 UTC")


class WatchlistCreate(BaseModel):
    """Body `POST /api/watchlist`. Hanya `city` yang wajib."""

    city: str = Field(
        min_length=1, max_length=100, description="Nama kota yang divalidasi geocoding"
    )
    label: str | None = Field(default=None, max_length=100, description="Nama pilihan, opsional")


class WatchlistUpdate(BaseModel):
    """Body `PATCH /api/watchlist/{item_id}`. Semua field opsional.

    `model_dump(exclude_unset=True)` dipakai controller supaya `{"label": null}`
    (sengaja mengosongkan label) bisa dibedakan dari field yang tidak dikirim.
    """

    city: str | None = Field(default=None, min_length=1, max_length=100)
    label: str | None = Field(default=None, max_length=100)
    position: int | None = Field(default=None, ge=0)
```

Bentuk JSON-nya (`snake_case`) adalah kontrak frontend; lihat
[`../../../panduan/frontend.md`](../../../panduan/frontend.md) §4.

## Bukti verifikasi

```bash
cd backend
uv run python - <<'PY'
from datetime import datetime, timezone
from pydantic import ValidationError
from weather_search.models import WatchlistItem

w = WatchlistItem(id=1, city="Bandung", label=None, position=0,
                  created_at=datetime.now(timezone.utc))
print(w.model_dump_json())

for bad in [
    dict(id=0, city="Bandung", position=0),
    dict(id=1, city="", position=0),
    dict(id=1, city="x" * 101, position=0),
    dict(id=1, city="Bandung", position=-1),
]:
    try:
        WatchlistItem(created_at=datetime.now(timezone.utc), label=None, **bad)
        print("LOLOS (salah):", bad)
    except ValidationError as e:
        print("ditolak:", e.errors()[0]["type"])
PY
uv run basedpyright
```

Hasil:

| Cek | Hasil |
| --- | --- |
| JSON | `{"id":1,"city":"Bandung","label":null,"position":0,"created_at":"2026-12-02T09:11:49.298385Z"}` |
| `id=0` | `greater_than_equal` |
| `city=""` | `string_too_short` |
| `city` 101 karakter | `string_too_long` |
| `position=-1` | `greater_than_equal` |
| `basedpyright` | 0 error |

## Pelajaran

`created_at` sengaja `datetime`, bukan `str`. Repository menyimpan teks
(`datetime('now')`), tetapi model adalah kosakata aplikasi: lapisan atas tidak perlu
tahu format penyimpanan. Pydantic yang mengubahnya.

Sejak CRUD diimplementasikan (3 Des 2026), berkas ini juga memuat dua model body:

| Model | Dipakai | Catatan |
| --- | --- | --- |
| `WatchlistCreate` | `POST /api/watchlist` | `city` wajib, `label` opsional |
| `WatchlistUpdate` | `PATCH /api/watchlist/{item_id}` | semua opsional |

`WatchlistUpdate` perlu ada — bukan sekadar kerapian — karena PATCH harus bisa
membedakan `{"label": null}` (sengaja mengosongkan) dari `label` yang tidak dikirim.
Perbedaan itu hilang kalau body dibaca sebagai parameter `Body(None)` biasa.
