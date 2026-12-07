# `location.py` ✅

**Status:** lolos verifikasi (19 Nov 2026)
**Berkas:** `backend/src/weather_search/models/location.py`

## Yang dibangun

Tipe data satu lokasi hasil geocoding: empat field, tanpa logika. Lapisan paling
bawah, jadi bisa berdiri sendiri tanpa bergantung pada berkas lain.

## Isi final

**Taruh di:** `backend/src/weather_search/models/location.py`

```python
from pydantic import BaseModel


class Location(BaseModel):
    """Lokasi hasil geocoding Open-Meteo."""

    name: str
    country: str
    latitude: float
    longitude: float
```

## Verifikasi

| Cek | Perintah | Hasil |
| --- | --- | --- |
| impor | `python -c "from weather_search.models.location import Location; print(Location)"` | `<class '...Location'>` |
| data benar | cetak `model_dump_json()` dengan data Bandung | `{"name":"Bandung","country":"Indonesia","latitude":-6.92,"longitude":107.61}` |
| data cacat | `latitude='bukan angka'` | `1 validation error` → `latitude` → `float_parsing` |
| nama field | `print(list(Location.model_fields))` | `['name', 'country', 'latitude', 'longitude']` |
| gaya kode | `uv run ruff check .` | `All checks passed!` |

## Kenapa tanpa `__init__`

`BaseModel` sudah menyediakan constructor; menulis sendiri menghapus validasi,
keselamatan urutan argumen, perbandingan nilai, dan konversi JSON. Rincian bukti ada
di [`konsep.md`](../../konsep.md).

## Yang sengaja belum ada

| Hal | Alasan |
| --- | --- |
| `get_info()` | REQUIREMENTS §8.3 menyebut "jika diperlukan"; belum ada pemakai |
| batasan `Field(...)` (mis. nama tidak kosong) | ditunda sampai semua model berjalan |
| `nama` sebagai alias `name` | tidak perlu; kontrak JSON memakai `name` |

## Pelajaran dari berkas ini

1. Model pertama harus murni bentuk — tanpa method, tanpa aturan tambahan.
2. Nama field adalah janji publik. Salah satu huruf = `undefined` di frontend.
3. `model_dump_json()` sudah memberi JSON siap kirim, tanpa konversi manual.
