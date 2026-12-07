# `weather_report.py` ✅

**Status:** lolos verifikasi (21 November 2026)
**Berkas:** `backend/src/weather_search/models/weather_report.py`

## Isi final

**Taruh di:** `backend/src/weather_search/models/weather_report.py`

```python
from pydantic import BaseModel, Field

from weather_search.models.current_weather import CurrentWeather
from weather_search.models.daily_weather import DailyWeather
from weather_search.models.location import Location


class WeatherReport(BaseModel):
    """Laporan cuaca lengkap untuk satu lokasi."""

    location: Location
    current_weather: CurrentWeather
    daily_history: list[DailyWeather] = Field(min_length=7, max_length=7)
```

## Verifikasi (dijalankan pada berkas ini)

| Cek | Hasil |
| --- | --- |
| `list(WeatherReport.model_fields)` | `['location','current_weather','daily_history']` |
| 7 hari | lolos, `len(daily_history) == 7` |
| 1 hari | ditolak — `at least 7 items after validation, not 1` (`too_short`) |
| 6 hari | ditolak — `not 6` |
| 8 hari | ditolak — `at most 7 items ..., not 8` (`too_long`) |
| item ke-3 cacat | error di `daily_history.2.weather_code` |
| `location={...}` dict | berubah jadi objek `Location` |
| `uv run ruff check .` | `All checks passed!` |

## Koreksi yang dilakukan saat pemeriksaan

Berkas pertama memakai field `daily_weather`:

```python
daily_weather: list[DailyWeather] = Field(min_length=7, max_length=7)
```

Padahal kontraknya `daily_history` — disebut eksplisit di `AGENTS.md` aturan 5 dan
di `docs/acuan/requirements.md` §8.6. Semua validasi **tetap lolos**, karena
Pydantic tidak tahu nama yang "seharusnya". Itu jenis bug yang paling mahal: tidak
ada error, tapi frontend membaca `report.daily_history` dan mendapat `undefined`.

Diputuskan: **nama field mengikuti kontrak**, bukan sebaliknya. Setelah diganti,
jalur error ikut berubah menjadi `daily_history.2.weather_code` — bukti bahwa field
baru benar-benar yang dipakai.

## Keputusan 1 — tipe di dalam tipe (composition)

| Perilaku | Hasil uji |
| --- | --- |
| dict bersarang jadi model | `location={...}` → `Location` |
| validasi turun ke anak | item ke-3 cacat → error di `daily_history.2.weather_code` |
| jalur error menyebut posisi | `daily_history.2` = item ke-3 (indeks mulai 0) |
| daftar dict jadi daftar model | `list[DailyWeather]` menerima dict, hasilnya objek |

Jadi `services/` nanti boleh mengirim dict mentah di dalam laporan, dan Pydantic
mengubahnya jadi objek bertipe. Itu sebabnya `WeatherReport` bisa langsung
dikembalikan controller sebagai JSON.

## Keputusan 2 — `Field(min_length=7, max_length=7)`

Aturan "tepat 7 hari" ditegakkan di model, bukan di komentar dan bukan di service.

| Jumlah | Hasil |
| --- | --- |
| 1 / 6 | `too_short` |
| 7 | diterima |
| 8 | `too_long` |

`max_length` wajib. Tanpa itu, 8 hari lolos dan aplikasi menampilkan riwayat lebih
panjang dari yang dijanjikan. "Tepat" bukan "minimal".

## Keputusan 3 — impor dari modul asal

`from weather_search.models.location import Location`, bukan lewat
`weather_search.models`. Selain aturan di `AGENTS.md`, `models/__init__.py` masih
kosong, jadi impor lewat situ akan gagal.

## Keputusan 4 — tanpa nilai default

Tidak ada `= []`. Field tanpa default berarti wajib diisi; memberi default membuat
laporan kosong dianggap sah secara struktur, lalu ditolak `min_length` dengan pesan
yang membingungkan.

## Pelajaran

1. **Validasi hanya menjaga bentuk, bukan nama yang dijanjikan.** `daily_weather`
   dengan 7 hari lolos semua cek — bug kontrak tidak bisa ditangkap Pydantic.
2. Karena itu, sebelum mengetik field: cocokkan dengan `AGENTS.md` dan dokumen
   acuan, bukan dengan ingatan.
3. `ruff` bersih juga tidak menangkap salah ketik di docstring.
