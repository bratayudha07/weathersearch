# `weather_api_client.py` ⬜

**Status:** belum dibuat — isi catatan ini **rencana + bahan belajar**
**Berkas:** `backend/src/weather_search/clients/weather_api_client.py`

## Prasyarat: `exceptions.py` harus ada lebih dulu

Nomor di panduan menaruh client sebelum exceptions, padahal client mengimpor
`WeatherAPIError` dari sana. Jadi untuk langkah ini, tulis dulu
`backend/src/weather_search/exceptions.py` (isinya hanya dua class kosong):

```python
class LocationNotFoundError(Exception):
    """Kota yang dicari tidak ada di hasil geocoding."""


class WeatherAPIError(Exception):
    """Open-Meteo tidak dapat dihubungi atau membalas dengan error."""
```

Urutan pengerjaan yang benar: **exceptions, lalu client**, walaupun nomornya terbalik.

## Rencana isi

```python
import httpx

from weather_search.exceptions import WeatherAPIError


class WeatherAPIClient:
    def __init__(self) -> None:
        self._base_url = "https://api.open-meteo.com/v1/forecast"
        self._geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
        self._archive_url = "https://archive-api.open-meteo.com/v1/archive"
        self._http = httpx.Client(timeout=10.0)

    def _get(self, url: str, params: dict) -> dict:
        try:
            response = self._http.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            raise WeatherAPIError("Layanan cuaca tidak dapat dihubungi.") from exc

    def search_location(self, city: str) -> dict:
        return self._get(self._geocoding_url, {"name": city, "count": 1, "language": "id"})

    def get_current_weather(self, latitude: float, longitude: float) -> dict:
        return self._get(self._base_url, {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,precipitation,weather_code",
            "timezone": "auto",
        })

    def get_historical_weather(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> dict:
        return self._get(self._archive_url, {
            "latitude": latitude,
            "longitude": longitude,
            "start_date": start_date,
            "end_date": end_date,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
            "timezone": "auto",
        })
```

Nama atribut mengikuti `docs/acuan/requirements.md` §8.2: `base_url` adalah Forecast
API. Terasa janggal, tapi itu nama yang didokumentasikan.

## Keputusan 1 — satu `httpx.Client` di `__init__`

`httpx.Client` memelihara koneksi. Membuat client baru tiap request berarti
membuka-tutup koneksi berulang ke host yang sama. Untuk aplikasi ini selisihnya
kecil, tapi polanya gratis, jadi ikuti.

## Keputusan 2 — `timeout` wajib

Tanpa `timeout`, `httpx` menunggu tanpa batas. Server hulu yang macet membuat
pengguna melihat spinner selamanya dan worker backend tertahan.

## Keputusan 3 — `raise_for_status()`

Tanpa ini, respons `400` atau `500` dianggap sukses, lalu `data["daily"]` gagal dengan
`KeyError` yang menyesatkan. Sudah dibuktikan pada API asli: permintaan dengan
`latitude=abc` mengembalikan status `400`.

## Keputusan 4 — tangkap `httpx.HTTPError`, bukan `Exception`

`httpx.HTTPError` adalah induk dua keluarga error, dan keduanya sudah diuji:

| Kejadian | Exception | `isinstance(..., httpx.HTTPError)` |
| --- | --- | --- |
| host tidak ada / jaringan mati | `ConnectError` | `True` |
| status 400 dari server | `HTTPStatusError` | `True` |

Satu `except` menangkap keduanya. `except Exception` ikut menelan bug logikamu sendiri
(mis. salah nama variabel) dan melaporkannya sebagai gangguan jaringan.

`from exc` menyimpan error asli sebagai penyebab, sehingga traceback tetap menunjukkan
apakah masalahnya DNS, timeout, atau 500.

## Keputusan 5 — mengembalikan `dict`, bukan model

`AGENTS.md` melarang `clients/` tahu Pydantic model. Client hanya bicara HTTP; model
dipakai `services/`. Ini yang membuat client bisa diuji dengan server palsu.

## Keputusan 6 — URL dikumpulkan di satu tempat

NFR-07. Service dan controller tidak boleh menyebut URL Open-Meteo.

## Jebakan

| Jebakan | Akibat |
| --- | --- |
| `httpx.get(...)` langsung, tanpa `Client` | koneksi dibuka-tutup tiap panggilan |
| tanpa `timeout` | aplikasi menggantung selamanya |
| tanpa `raise_for_status()` | `KeyError` jauh dari penyebabnya |
| `except Exception` | bug sendiri dilaporkan sebagai gangguan jaringan |
| mengembalikan `response.text` | service harus parse JSON manual |
| menaruh URL di service | melanggar NFR-07 dan batas lapisan |
| mengimpor model di sini | melanggar `AGENTS.md` |

## Checklist verifikasi

- [ ] `search_location("Bandung")` mengembalikan dict berisi `results`
- [ ] `get_current_weather(-6.92, 107.61)` punya key `current`
- [ ] `get_historical_weather(-6.92, 107.61, "2026-11-16", "2026-11-22")` punya `daily` dengan 7 tanggal
- [ ] kegagalan jaringan menghasilkan `WeatherAPIError`, bukan exception `httpx` mentah
- [ ] `grep -rn "httpx" src/weather_search/` hanya menemukan `clients/`
- [ ] `uv run ruff check .` menghasilkan `All checks passed!`

## Hasil uji pendamping pada API asli (23 Nov 2026)

Patokan bentuk data, bukan bukti berkasmu:

| Panggilan | Key yang muncul |
| --- | --- |
| geocoding | `id`, `name`, `latitude`, `longitude`, `elevation`, `feature_code`, `country_code`, `admin1_id`, `admin2_id`, `timezone`, `population`, `country_id`, `country`, `admin1`, `admin2` |
| forecast `current` | `time`, `interval`, `temperature_2m`, `precipitation`, `weather_code` |
| archive `daily` | `time`, `temperature_2m_max`, `temperature_2m_min`, `precipitation_sum`, `weather_code` |

Contoh nilai nyata (16 Nov 2026): `time=2026-11-16`, `temperature_2m_max=32.5`,
`temperature_2m_min=20.8`, `precipitation_sum=9.0`, `weather_code=63`.

Catatan kecil: pencarian "Bandung" mengembalikan `name = "Kota Bandung"`, bukan
"Bandung". Jadi cek di panduan yang mengharapkan `Bandung Indonesia` sebenarnya
menghasilkan `Kota Bandung Indonesia`. Nama diambil apa adanya dari geocoding.
