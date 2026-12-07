# `current_weather.py` ✅

**Status:** lolos verifikasi (20 November 2026)
**Berkas:** `backend/src/weather_search/models/current_weather.py`

## Isi final

**Taruh di:** `backend/src/weather_search/models/current_weather.py`

```python
from pydantic import BaseModel


class CurrentWeather(BaseModel):
    """Kondisi cuaca saat ini di satu lokasi."""

    temperature: float
    precipitation: float
    weather_code: int
    condition: str
```

## Verifikasi

| Cek | Hasil |
| --- | --- |
| `list(CurrentWeather.model_fields)` | `['temperature', 'precipitation', 'weather_code', 'condition']` |
| data valid → `model_dump_json()` | `{"temperature":23.2,"precipitation":0.2,"weather_code":53,"condition":"Gerimis sedang"}` |
| `weather_code='hujan'` | `1 validation error` → `weather_code` → `int_parsing` |
| `uv run ruff check .` | `All checks passed!` |

## Keputusan

### a. `weather_code: int`, bukan `str`

Kodenya angka (0 cerah, 61 hujan, 95 badai). Kalau `str`, tabel pemetaan nanti jadi
`tabel["61"]` → `KeyError`, atau lebih buruk: `tabel.get(code, "Tidak diketahui")`
menampilkan teks salah tanpa satu pun error.

| Input | Hasil |
| --- | --- |
| `61` | diterima |
| `"61"` | dikonversi jadi `61` (coercion) |
| `61.7` | ditolak — `got a number with a fractional part` |
| `"hujan"` | ditolak — `unable to parse string as an integer` |

### b. Nama field sengaja beda dari JSON asli

Respons hidup Open-Meteo (`current`):

```json
{"time": "2026-11-19T17:30", "interval": 900, "temperature_2m": 23.2,
 "precipitation": 0.2, "weather_code": 53}
```

| JSON Open-Meteo | Field model | Catatan |
| --- | --- | --- |
| `temperature_2m` | `temperature` | `_2m` = ketinggian sensor, detail sumber data |
| `precipitation` | `precipitation` | sama |
| `weather_code` | `weather_code` | sama |
| — | `condition` | field turunan, bukan dari API |
| `time`, `interval` | — | dibuang |

Konsekuensi penting: **`CurrentWeather(**raw)` tidak bisa dipakai.** `temperature`
tidak ada di JSON dan `condition` wajib diisi, jadi `services/` nanti memetakan
secara eksplisit. Ini berbeda dari `Location`, yang bisa dituang langsung dengan
`Location(**results[0])`.

### c. `condition` hanya menyimpan

Model tidak tahu dan tidak peduli apakah kode 53 memang "Gerimis sedang". Teksnya
dibuat di satu modul pemetaan `backend/src/weather_search/weather_codes.py` (lihat
[`../services/weather-service.md`](../services/weather-service.md) bagian Kode penuh).

### d. Tanpa `get_info()`

REQUIREMENTS §8.4 menyebut "jika diperlukan"; belum ada pemakai.

## Pelajaran

1. `int` vs `str` bukan soal kerapian: salah tipe di sini menghasilkan bug tanpa
   error di lapisan pemetaan nanti.
2. Tidak semua model boleh `**raw`. Cek dulu apakah nama field 1:1 dengan JSON.
3. Field turunan (`condition`) adalah alasan model tidak bisa sekadar menyalin API.
