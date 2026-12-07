# `daily_weather.py` ✅

**Status:** lolos verifikasi (21 November 2026)
**Berkas:** `backend/src/weather_search/models/daily_weather.py`

## Isi final

**Taruh di:** `backend/src/weather_search/models/daily_weather.py`

```python
import datetime as dt

from pydantic import BaseModel


class DailyWeather(BaseModel):
    """Ringkasan cuaca satu hari."""

    date: dt.date
    temp_max: float
    temp_min: float
    precipitation: float
    weather_code: int
    condition: str
```

## Verifikasi (dijalankan pada berkas ini)

| Cek | Hasil |
| --- | --- |
| `list(DailyWeather.model_fields)` | `['date','temp_max','temp_min','precipitation','weather_code','condition']` |
| `date="2026-11-05"` | lolos, tersimpan sebagai `datetime.date` (`2026-11-05`) |
| selisih hari | `(dt.date(2026,11,9) - obj.date).days` → `4` |
| `date="2026-02-30"` | ditolak — `day value is outside expected range` |
| `date="2026-11-05T10:30:00"` | ditolak — `Datetimes provided to dates should have zero time` |
| `date="2026-11-05T00:00:00"` | lolos |
| `uv run ruff check .` | `All checks passed!` |

## Keputusan 1 — `date: dt.date`, bukan `str`

`docs/acuan/requirements.md` §8.5 menulis `date: str`, sedangkan
`docs/panduan/backend.md` §4 menyarankan `dt.date`. Yang dipakai: **`dt.date`**.

| Yang didapat | Yang tidak dikorbankan |
| --- | --- |
| tanggal mustahil (`2026-02-30`) tertolak | `model_dump_json()` tetap `"2026-11-05"` |
| selisih hari bisa dihitung (`.days`) | frontend tetap membaca string ISO |
| datetime bertime ditolak, tidak diam-diam dipotong | — |

Dengan `str`, keduanya harus dikerjakan manual. Perbandingan teks ISO memang
"kebetulan" urut secara leksikografis, tapi itu sifat format, bukan jaminan tipe.

## Keputusan 2 — nama field tetap kosakata aplikasi

| JSON Archive API | Field model | Catatan |
| --- | --- | --- |
| `time` (array tanggal) | `date` | di-`zip` per hari di service |
| `temperature_2m_max` | `temp_max` | `_2m` detail sensor, dibuang |
| `temperature_2m_min` | `temp_min` | idem |
| `precipitation_sum` | `precipitation` | `_sum` sudah tersirat: total harian |
| `weather_code` | `weather_code` | sama |
| — | `condition` | field turunan |

`temp_max`, **bukan** `max_temp` — jebakan yang disebut eksplisit di panduan bagian 4.
Kalau tertukar, frontend menampilkan `undefined` tanpa satu pun error di backend.

## Keputusan 3 — tanpa `Field(...)`

Batasan "tepat 7 hari" berlaku pada **daftar** hari, bukan satu hari. Tempatnya di
`WeatherReport`. Aturan tambahan (mis. `temp_max ≥ temp_min`) ditunda sampai ada
kebutuhan nyata.

## Pelajaran

1. `dt.date` ternyata tidak merugikan JSON — keraguan "nanti frontend dapat format
   lain" tidak terbukti.
2. Salah ketik docstring (`Ringkasa`) lolos dari `ruff`, karena itu bukan error
   sintaks. `ruff` bersih ≠ benar.
