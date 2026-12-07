# `weather_api_client.py` ✅

**Status:** ✅ terverifikasi 2 Desember 2026 — tiga method diuji ke API asli
**Berkas:** `backend/src/weather_search/clients/weather_api_client.py`

## Prasyarat: `exceptions.py` harus ada lebih dulu

Nomor di panduan menaruh client sebelum exceptions, padahal client mengimpor
`WeatherAPIError` dari sana. Jadi untuk langkah ini, tulis dulu exceptions.

**Taruh di:** `backend/src/weather_search/exceptions.py`

Versi 1.1 menambah dua exception daftar pantau, jadi isi penuhnya empat class:

```python
class LocationNotFoundError(Exception):
    """Kota yang dicari tidak ada di hasil geocoding."""


class WeatherAPIError(Exception):
    """Open-Meteo tidak dapat dihubungi atau membalas dengan error."""


class WatchlistItemNotFoundError(Exception):
    """Id daftar pantau tidak ada di database."""


class WatchlistConflictError(Exception):
    """Permintaan bentrok dengan isi daftar: kota ganda atau batas jumlah terlampaui."""
```

Client hanya memakai `WeatherAPIError`; tiga class lain dipakai `services/` dan
`controllers/`.

Urutan pengerjaan yang benar: **exceptions, lalu client**, walaupun nomornya terbalik.

## Isi final

**Taruh di:** `backend/src/weather_search/clients/weather_api_client.py`

```python
from collections.abc import Mapping
from typing import Any, cast

import httpx

from weather_search.exceptions import WeatherAPIError

ParamValue = str | int | float


class WeatherAPIClient:
    def __init__(self) -> None:
        self._base_url: str = "https://api.open-meteo.com/v1/forecast"
        self._geocoding_url: str = "https://geocoding-api.open-meteo.com/v1/search"
        self._archive_url: str = "https://archive-api.open-meteo.com/v1/archive"
        self._http: httpx.Client = httpx.Client(timeout=10.0)

    def _get(self, url: str, params: Mapping[str, ParamValue]) -> dict[str, Any]:
        try:
            response = self._http.get(url, params=params)
            _ = response.raise_for_status()
            return cast(dict[str, Any], response.json())
        except httpx.HTTPError as exc:
            raise WeatherAPIError("Layanan cuaca tidak dapat dihubungi.") from exc

    def search_location(self, city: str) -> dict[str, Any]:
        return self._get(self._geocoding_url, {"name": city, "count": 1, "language": "id"})

    def get_current_weather(self, latitude: float, longitude: float) -> dict[str, Any]:
        return self._get(
            self._base_url,
            {
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,precipitation,weather_code",
                "timezone": "auto",
            },
        )

    def get_historical_weather(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> dict[str, Any]:
        return self._get(
            self._archive_url,
            {
                "latitude": latitude,
                "longitude": longitude,
                "start_date": start_date,
                "end_date": end_date,
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
                "timezone": "auto",
            },
        )
```

Nama atribut mengikuti `docs/acuan/requirements.md` §8.2: `base_url` adalah Forecast
API. Terasa janggal, tapi itu nama yang didokumentasikan.

## Metode satu per satu

Kelas ini punya lima method: satu konstruktor, satu helper privat, tiga pemanggil API.

### `__init__(self) -> None`

Menyiapkan objek: tiga alamat dan satu koneksi.

| Bagian | Kenapa |
| --- | --- |
| `self._base_url` dan kawan-kawan | alamat dikumpulkan di satu tempat (NFR-07) |
| `self._http = httpx.Client(timeout=10.0)` | koneksi dipakai ulang, dan tidak ada panggilan tanpa batas waktu |
| awalan `_` | konvensi Python: "jangan dipakai dari luar kelas", bukan larangan keras |

`-> None` berarti method ini tidak mengembalikan apa pun; tugasnya hanya menyiapkan.

Yang bisa salah di sini: URL salah ketik (baru ketahuan saat method dipanggil, bukan
saat objek dibuat), atau `timeout` lupa dipasang.

### `_get(self, url: str, params: Mapping[str, ParamValue]) -> dict[str, Any]`

Jantung kelas. Semua panggilan HTTP lewat sini, sehingga penanganan error hanya
ditulis sekali.

| Baris | Tugas |
| --- | --- |
| `self._http.get(url, params=params)` | kirim permintaan; `params` diubah httpx menjadi query string |
| `_ = response.raise_for_status()` | ubah status 4xx/5xx menjadi exception; `_ =` menandai hasil `Response` sengaja dibuang |
| `return cast(dict[str, Any], response.json())` | ubah teks JSON menjadi `dict` Python; `cast` karena stub httpx mengetik `json()` sebagai `Any` |
| `except httpx.HTTPError as exc` | tangkap gangguan jaringan **dan** status buruk |
| `raise WeatherAPIError(...) from exc` | lempar error aplikasi, simpan penyebab asli |

Yang **tidak** dilakukannya: memeriksa isi respons. `_get` tidak tahu apakah `results`
ada, apakah `daily` berisi 7 hari, atau apakah `temperature_2m` tersedia. Itu tugas
lapisan di atas.

### `search_location(self, city: str) -> dict[str, Any]`

| Parameter | Nilai | Kenapa |
| --- | --- | --- |
| `name` | `city` | kata kunci pencarian |
| `count` | `1` | hanya butuh satu lokasi terbaik |
| `language` | `"id"` | nama wilayah berbahasa Indonesia |

Mengembalikan `dict` mentah. **Penting:** kalau kota tidak ditemukan, API tetap membalas
status `200` dan `dict`-nya **tidak punya key `results`** sama sekali:

```text
'Bandung'  status=200 key=['results', 'generationtime_ms']
'zzzzz'    status=200 key=['generationtime_ms']
```

Artinya "tidak ditemukan" **bukan** kegagalan HTTP. Karena itu jangan menulis
`data["results"][0]` di dalam client — biarkan `services/` yang memeriksa lalu melempar
`LocationNotFoundError`. Client tidak boleh menebak arti bisnis.

### `get_current_weather(self, latitude: float, longitude: float) -> dict[str, Any]`

| Parameter | Nilai | Kenapa |
| --- | --- | --- |
| `latitude`, `longitude` | koordinat hasil geocoding | API butuh koordinat, bukan nama |
| `current` | `"temperature_2m,precipitation,weather_code"` | hanya tiga variabel yang dipakai |
| `timezone` | `"auto"` | zona waktu lokasi, dipakai service untuk jendela tanggal |

Bentuk hasil (sudah diuji): key teratas termasuk `timezone` (mis. `Asia/Jakarta`), dan
`current` berisi `time`, `interval`, `temperature_2m`, `precipitation`, `weather_code`.

Perhatikan: `timezone` ada di **luar** `current`. Service mengambilnya dari situ.

### `get_historical_weather(self, latitude, longitude, start_date, end_date) -> dict[str, Any]`

| Parameter | Nilai | Kenapa |
| --- | --- | --- |
| `start_date`, `end_date` | `"YYYY-MM-DD"` | Archive API hanya menerima format tanggal |
| `daily` | `"temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code"` | ringkasan harian, bukan per jam |
| `timezone` | `"auto"` | batas hari mengikuti lokasi |

Hasilnya `daily` berisi **lima array paralel**, bukan tujuh objek:

```json
{"time": ["...7 tanggal..."], "temperature_2m_max": ["..."], "temperature_2m_min": ["..."],
 "precipitation_sum": ["..."], "weather_code": ["..."]}
```

Menggabungkannya menjadi tujuh `DailyWeather` adalah tugas `services/` lewat `zip`.

## Kosakata Python di kelas ini

| Simbol | Arti |
| --- | --- |
| `self` | objek yang sedang dipakai; wajib jadi parameter pertama method |
| `_nama` | konvensi "privat", bukan aturan bahasa |
| `-> dict[str, Any]` | anotasi tipe nilai kembali (dokumentasi, tidak dipaksa saat runtime); `dict` polos ditolak basedpyright |
| `try / except` | jalankan, lalu tangkap jenis error tertentu |
| `raise ... from exc` | lempar error baru sambil menyimpan error asli sebagai penyebab |

## Siapa memutuskan apa

| Pertanyaan | Dijawab oleh |
| --- | --- |
| Apakah permintaan berhasil secara jaringan? | `_get` |
| Apakah kota ditemukan? | `services/` — client hanya mengembalikan apa adanya |
| Apakah data lengkap 7 hari? | `services/` dan Pydantic |
| Apakah nama field cocok dengan frontend? | `models/` |

Pembagian ini yang membuat client bisa diuji tanpa internet: ia tidak punya pendapat
tentang isi data.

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

| Cek | Hasil 2 Des 2026 |
| --- | --- |
| `search_location("Bandung")` | `Kota Bandung Indonesia`, `-6.92222 / 107.60694` |
| `search_location("zzzzz")` | `200`, tanpa key `results` |
| `get_current_weather(-6.92, 107.61)` | `current` berisi `temperature_2m=23.7`, `precipitation=0.0`, `weather_code=3` |
| `get_historical_weather(..., "2026-11-01", "2026-11-07")` | `daily` berisi 5 array, 7 tanggal |
| kota salah / variabel salah | `WeatherAPIError` dengan `__cause__` `HTTPStatusError` 400 |
| `grep -rn "httpx" src/weather_search/` | hanya `clients/weather_api_client.py` |
| `uv run ruff check .` | `All checks passed!` |
| `uv run basedpyright` | `0 errors, 0 warnings` |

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


## Kesalahan saat menulis sendiri (2 Des 2026)

Tiga hal ini sempat masuk ke berkas dan baru ketahuan saat diuji/diperiksa:

| Gejala | Sebab | Perbaikan |
| --- | --- | --- |
| `get_current_weather` selalu `WeatherAPIError` (HTTP 400) | parameter `current` ditulis `"temprature_2m,..."` | `"temperature_2m,..."` |
| hasil geocoding berbahasa Inggris | parameter `"languange"` | `"language"` |
| `def _get[T](...) -> dict[str, T]` | PEP 695 dipakai seolah `T` bisa diisi pemanggil; `T` tidak pernah diikat ke nilai apa pun, jadi hasilnya `dict[str, Unknown]` | `-> dict[str, Any]`, satu tipe untuk JSON mentah |

Pelajaran: parameter query string adalah **nama yang ditentukan API**, bukan variabel
Python. Salah satu huruf berarti parameter diabaikan (geocoding) atau ditolak `400`
(forecast). Karena itu uji ke API asli tetap wajib walaupun `ruff` dan `basedpyright`
sudah bersih.

Soal `[T]`: generic berguna kalau `T` benar-benar muncul di parameter dan nilai
kembali sekaligus (mis. `def first(items: list[T]) -> T`). Di sini tidak ada nilai
masukan yang tipenya sama dengan isi JSON, jadi `T` hanya menambah kebingungan.
