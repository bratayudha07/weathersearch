# Panduan Membangun Backend Weather Search

Panduan ini untuk **kamu yang baru mulai**. Tujuannya bukan menyerahkan kode jadi,
tapi menuntun kamu menulisnya sendiri, satu langkah kecil setiap kali, dengan cara
memastikan setiap langkah benar sebelum lanjut.

> Bagian dari dokumentasi: [`docs/README.md`](../README.md) ·
> Status pengerjaan: [`docs/progres/README.md`](../progres/README.md) ·
> Lanjutan: [`docs/panduan/frontend.md`](frontend.md)

Kalau di tengah jalan bingung, jangan improvisasi — lompat ke
[Lampiran C](#lampiran-c-kalau-mentok), lalu kembali lagi.

---

## 0. Cara pakai panduan ini

1. **Kerjakan berurutan.** Urutannya disusun dari lapisan paling dalam ke luar. Alasannya
   ada di [bagian 2](#2-peta-pekerjaan).
2. **Satu langkah = satu perintah verifikasi.** Setiap langkah punya blok `✅ Cek`.
   Kalau gagal, jangan lanjut — perbaiki dulu. Ini kebiasaan yang membedakan orang yang
   cepat selesai dan yang berjam-jam tersesat.
3. **Ketik ulang, jangan copy-paste buta.** Otot jari dan pesan error adalah guru terbaik.
4. Semua perintah dijalankan dari folder `backend/`, kecuali disebut lain.

---

## 1. Bekal konsep (10 menit, jangan dilewati)

### 1.1 Dua program yang saling bicara

Aplikasimu terdiri dari dua program yang berjalan bersamaan:

| Program | Alamat | Tugas |
| --- | --- | --- |
| Frontend (Vite + React) | `localhost:5173` | Menampilkan layar, menerima ketikan pengguna |
| Backend (FastAPI + Uvicorn) | `127.0.0.1:8000` | Mengambil data cuaca, menghitung, membalas JSON |

Keduanya tidak saling memanggil fungsi. Mereka **bertukar teks** lewat jaringan, mengikuti
aturan bernama HTTP.

### 1.2 HTTP: empat hal yang perlu kamu hafal

```
GET /api/weather?city=Bandung
```

| Bagian | Contoh | Arti |
| --- | --- | --- |
| **Method** | `GET` | "Tolong ambilkan" (bukan mengubah apa pun) |
| **Path** | `/api/weather` | Alamat tujuan di server |
| **Query** | `?city=Bandung` | Keterangan tambahan, pasangan nama=nilai |
| **Status** | `200`, `404`, `502` | Ringkasan hasil, dibaca lebih dulu sebelum isinya |

Status yang akan kamu pakai:

| Status | Kapan | Contoh kasus |
| --- | --- | --- |
| `200` | Sukses | Laporan cuaca terbentuk |
| `404` | Yang dicari tidak ada | Kota "zzzzz" tidak dikenal |
| `422` | Permintaan tidak valid | `city` kosong / satu huruf |
| `502` | Layanan hulu bermasalah | Open-Meteo timeout |

### 1.3 JSON

JSON adalah cara menulis data sebagai teks, supaya bahasa pemrograman apa pun bisa
membacanya. Python mengirim objek → FastAPI mengubahnya jadi teks JSON → React membacanya
sebagai objek JavaScript.

```json
{ "location": { "name": "Bandung", "country": "Indonesia", "latitude": -6.92, "longitude": 107.61 } }
```

### 1.4 Perjalanan satu pencarian

```text
Pengguna ketik "Bandung"
   └─ React fetch GET /api/weather?city=Bandung
        └─ Vite (proxy) meneruskan ke backend :8000
             └─ weather_controller.search_weather()      ← lapisan Controller
                  └─ weather_service.get_weather_report() ← lapisan Service
                       ├─ client.search_location()        ← lapisan Client
                       │    └─ HTTP ke geocoding-api.open-meteo.com
                       ├─ client.get_current_weather()    ← lapisan Client
                       │    └─ HTTP ke api.open-meteo.com
                       └─ client.get_historical_weather() ← lapisan Client
                            └─ HTTP ke archive-api.open-meteo.com
                  ← objek WeatherReport (bukan dict mentah)
        ← JSON + status 200
   ← kartu cuaca tampil
```

Perhatikan: **dict mentah berhenti di Service**, dan **objek model tidak pernah turun ke
Client**. Service adalah penerjemah di tengah.

### 1.5 Tiga kata yang sering tertukar

| Istilah | Arti singkat |
| --- | --- |
| **API** | Pintu yang disediakan suatu layanan agar program lain bisa meminta data |
| **Endpoint** | Satu pintu spesifik, misalnya `GET /api/weather` milikmu |
| **Client** | Program yang **meminta**. Backend-mu client bagi Open-Meteo, dan server bagi React |

---

## 2. Peta pekerjaan

Enam file, satu urutan. Bangun dari bawah ke atas dengan alasan sederhana: **lapisan atas
butuh lapisan di bawahnya**. Menulis Service sebelum ada model itu seperti memasak sebelum
belanja.

| # | File | Tanggung jawab | Cara memastikan benar |
| --- | --- | --- | --- |
| 1 | `models/*.py` | Bentuk data + aturan validasi | Buat objek dengan data salah → harus error |
| 2 | `clients/weather_api_client.py` | Satu-satunya yang bicara HTTP | Panggil method-nya → keluar `dict` |
| 3 | `exceptions.py` | Bahasa error milik aplikasi | Tidak bisa dicek langsung; dipakai di 4 & 5 |
| 4 | `services/weather_service.py` | Aturan bisnis (7 hari, zona waktu) | Panggil dengan kota asli → `WeatherReport` |
| 5 | `controllers/weather_controller.py` | Terjemah HTTP ↔ Python | `curl` → status yang tepat |
| 6 | `main.py` | Merakit semuanya | `/docs` menampilkan endpoint |

Langkah 4 juga menambah satu berkas bantu, `weather_codes.py` (pemetaan kode cuaca), dan
memakai `clients/weather_api.py` (Protocol bentuk client). Keduanya dijelaskan di §7.

Semua file berada di `backend/src/weather_search/`. Nama impornya selalu diawali
`weather_search.`, misalnya:

```python
from weather_search.models.location import Location
```

### 2.1 Kalau disuruh membuat berkas atau class baru, taruh di mana?

Semua kode backend berada di `backend/src/weather_search/`. Jangan membuat folder
baru kalau salah satu lapisan di bawah sudah cocok.

| Yang kamu buat | Taruh di | Nama berkas / class |
| --- | --- | --- |
| Bentuk data (Pydantic) | `backend/src/weather_search/models/` | `<nama>.py`, class `PascalCase` |
| Client HTTP | `backend/src/weather_search/clients/` | `<nama>_client.py`, class `<Nama>Client` |
| Protocol bentuk client | `backend/src/weather_search/clients/` | `<nama>.py`, class `...` (turunan `Protocol`) |
| Aturan bisnis | `backend/src/weather_search/services/` | `<nama>_service.py`, class `<Nama>Service` |
| SQL / database | `backend/src/weather_search/repositories/` | `<nama>_repository.py` |
| Endpoint FastAPI | `backend/src/weather_search/controllers/` | `<nama>_controller.py`, `APIRouter` |
| Exception aplikasi | `backend/src/weather_search/exceptions.py` | class berakhiran `Error` |
| Pemetaan/utilitas yang dipakai lebih dari satu lapisan | `backend/src/weather_search/<nama>.py` | fungsi atau konstanta |
| Tes | `backend/tests/` | `test_<modul>.py` |
| Catatan progres | `docs/progres/lapisan/<lapisan>/` | `<nama-berkas>.md` |

Contoh nyata: pemetaan kode cuaca tidak diletakkan di dalam `weather_service.py`,
tetapi di `backend/src/weather_search/weather_codes.py`, karena `exceptions.py` juga
berada di root package dan pemetaan itu mungkin dipakai lapisan lain.

Aturan tambahan:

1. **Satu class utama per berkas.** Nama berkas memakai `snake_case`; nama class
   `PascalCase`. `weather_service.py` berisi `WeatherService`.
2. **Impor dari modul asal**, bukan lewat `__init__.py`:
   `from weather_search.models.location import Location`.
3. **Setelah menambah berkas**, perbarui tabel peta di §2 ini dan catatan progres di
   `docs/progres/`. Berkas yang tidak tercatat akan terlupakan.

---

## 3. Langkah 0 — pastikan panggung siap

```bash
cd backend
uv sync
uv run basedpyright   # 0 error; lihat "Cek tipe" di akhir Langkah 2
uv run uvicorn weather_search.main:app --reload
```

Buka <http://127.0.0.1:8000/docs>. Kalau halaman Swagger terbuka tapi **tidak ada
endpoint**, itu benar: `main.py` masih tiga baris. Anggap ini ruangan kosong yang siap
diisi.

> `--reload` membuat server menyalakan ulang dirinya setiap kamu menyimpan file. Tanpa
> ini kamu harus Ctrl+C dan jalankan ulang terus-menerus.

✅ **Cek:** `/docs` terbuka tanpa error. Terminal menampilkan `Uvicorn running on ...`.

---

## 4. Langkah 1 — `models/`: mendefinisikan bentuk data

### Konsep

`BaseModel` dari Pydantic adalah **cetakan yang menolak data cacat**. Kalau kamu bilang
`temperature: float`, lalu ada yang mengirim `"hangat"`, objeknya **tidak akan pernah
terbentuk**. Ini jauh lebih baik daripada `dict` bebas yang baru meledak jauh di kemudian
hari ketika angkanya dipakai menghitung.

### Kerjakan

Buat empat file di `models/`:

| File | Class | Field |
| --- | --- | --- |
| `location.py` | `Location` | `name`, `country`, `latitude`, `longitude` |
| `current_weather.py` | `CurrentWeather` | `temperature`, `precipitation`, `weather_code`, `condition` |
| `daily_weather.py` | `DailyWeather` | `date`, `temp_max`, `temp_min`, `precipitation`, `weather_code`, `condition` |
| `weather_report.py` | `WeatherReport` | `location`, `current_weather`, `daily_history` |

Dua hal yang perlu perhatian khusus:

**a. `date` pakai tipe tanggal asli, bukan string.**

```python
import datetime as dt
# ...
    date: dt.date      # bukan: date: str
```

Alasannya: dengan `dt.date` kamu bisa menghitung selisih hari. Pydantic tetap
menuliskannya sebagai `"2026-11-05"` saat diubah ke JSON, jadi frontend tidak dirugikan.

**b. Aturan "tepat 7 hari" ditegakkan di sini, bukan di komentar.**

```python
from pydantic import Field
# ...
    daily_history: list[DailyWeather] = Field(min_length=7, max_length=7)
```

Dengan ini, laporan berisi 6 hari **gagal dibuat**. Itulah yang dimaksud dokumen
requirements: lebih baik error jelas daripada laporan yang kelihatan lengkap tapi bolong.

Terakhir, isi `models/__init__.py` agar impornya ringkas:

```python
from weather_search.models.current_weather import CurrentWeather
from weather_search.models.daily_weather import DailyWeather
from weather_search.models.location import Location
from weather_search.models.weather_report import WeatherReport

__all__ = ["CurrentWeather", "DailyWeather", "Location", "WeatherReport"]
```

### ✅ Cek

```bash
uv run python - <<'PY'
import datetime as dt
from weather_search.models import CurrentWeather, DailyWeather, WeatherReport, Location

loc = Location(name="Bandung", country="Indonesia", latitude=-6.92, longitude=107.61)
cur = CurrentWeather(temperature=27.4, precipitation=0.0, weather_code=3, condition="Mendung")
day = DailyWeather(date=dt.date(2026, 11, 5), temp_max=29.8, temp_min=21.3,
                   precipitation=12.4, weather_code=61, condition="Hujan ringan")

# satu hari saja: harus GAGAL
try:
    WeatherReport(location=loc, current_weather=cur, daily_history=[day])
    print("SALAH: seharusnya ditolak")
except Exception as e:
    print("benar, ditolak:", type(e).__name__)
PY
```

Kalau muncul `benar, ditolak: ValidationError`, model kamu sudah benar.

> **Jebakan:** nama field harus sama dengan yang nanti dipakai di JSON (`temp_max`, bukan
> `max_temp`). Kalau beda, frontend akan menampilkan `undefined`.

---

## 5. Langkah 2 — `clients/`: satu-satunya pintu ke internet

### Konsep

`httpx` adalah browser tanpa jendela. Ada tiga kebiasaan yang membedakan kode pemula dan
kode yang tidak menyiksa pengguna:

| Kebiasaan | Kenapa |
| --- | --- |
| Buat **satu** `httpx.Client()` di `__init__` | Koneksi dipakai ulang, tidak dibuka-tutup tiap request |
| Selalu pasang `timeout` | Tanpa timeout, server hulu yang macet membuat aplikasimu menggantung selamanya |
| Panggil `raise_for_status()` | Kalau tidak, respons error 500 dianggap "sukses" dan kamu bingung kenapa datanya kosong |

### Sebelum menulis kode: lihat datanya dulu

Tempel URL ini ke browser:

```
https://geocoding-api.open-meteo.com/v1/search?name=Bandung&count=1&language=id
```

Kamu akan melihat JSON mentah. Bentuk inilah yang nanti diterima `search_location()`.
Lakukan hal yang sama untuk forecast dan archive. **Melihat data sebelum menulis kode
menghemat setengah waktu debugging.**

### Kerjakan

Di `clients/weather_api_client.py`, buat class `WeatherAPIClient` dengan:

- `__init__`: tiga URL (forecast, geocoding, archive) + `self._http = httpx.Client(timeout=10.0)`
- satu helper private `_get(url, params) -> dict[str, Any]` (alasannya di bawah)
- tiga method publik: `search_location`, `get_current_weather`, `get_historical_weather`

Helper `_get` adalah inti kelas ini — semua penanganan error dikumpulkan di satu tempat:

```python
from collections.abc import Mapping
from typing import Any

import httpx

from weather_search.exceptions import WeatherAPIError

# Nilai yang boleh dikirim sebagai query string: teks, bilangan bulat, pecahan.
ParamValue = str | int | float


    def _get(self, url: str, params: Mapping[str, ParamValue]) -> dict[str, Any]:
        try:
            response = self._http.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            raise WeatherAPIError("Layanan cuaca tidak dapat dihubungi.") from exc
```

Perhatikan `from exc`: itu menyimpan error asli sebagai "penyebab", sehingga saat
debugging kamu tetap bisa melihat apakah masalahnya timeout, DNS, atau 500.

#### Kenapa anotasinya sepanjang itu

Menulis `params: dict` dan `-> dict` memang jalan di Python, tetapi **basedpyright**
membacanya sebagai `dict[Unknown, Unknown]` dan melaporkannya sebagai error. Ada tiga
pilihan di baris itu, dan semuanya disengaja:

| Anotasi | Kenapa bukan yang lebih pendek |
| --- | --- |
| `Mapping[str, ParamValue]` | `_get` hanya **membaca** `params`, tidak menambah atau menghapus isinya. `Mapping` menyatakan itu, dan tetap menerima `dict` biasa dari pemanggil. `dict[str, ...]` juga sah, tetapi lebih sempit: `TypedDict` tidak bisa masuk ke sana |
| `ParamValue = str \| int \| float` | Ini bentuk query string yang sebenarnya. Menulis `Any` membuang pemeriksaan tipe yang berguna — salah kirim list atau objek tidak ketahuan sampai httpx melempar error saat runtime |
| `dict[str, Any]` (nilai kembali) | Isi JSON Open-Meteo berlapis: `data["results"]` adalah **list of dict**. `dict[str, str]` akan bohong dan memunculkan error baru saat kamu mengakses `data["results"][0]["latitude"]` |

`Any` di nilai kembali bukan kemalasan: JSON tidak punya skema yang bisa dijamin di sisi
klien. Yang menjinakkannya nanti adalah model Pydantic di `services/`, bukan anotasi di
sini.

Parameter yang dikirim tiap method (ambil dari dokumen requirements):

| Method | Parameter |
| --- | --- |
| `search_location(city)` | `name`, `count=1`, `language="id"` |
| `get_current_weather(lat, lon)` | `latitude`, `longitude`, `current="temperature_2m,precipitation,weather_code"`, `timezone="auto"` |
| `get_historical_weather(lat, lon, start, end)` | `latitude`, `longitude`, `start_date`, `end_date`, `daily="temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code"`, `timezone="auto"` |

### ✅ Cek

```bash
uv run python - <<'PY'
from weather_search.clients.weather_api_client import WeatherAPIClient

c = WeatherAPIClient()
data = c.search_location("Bandung")
print(data["results"][0]["name"], data["results"][0]["country"])
PY
```

Harus keluar `Bandung Indonesia`. Kalau `KeyError`, artinya bentuk JSON-nya beda dari
dugaanmu — buka lagi URL di browser dan bandingkan.

> **Jebakan:** `except Exception` akan menelan bug logikamu sendiri (misalnya salah nama
> variabel) dan melaporkannya sebagai "layanan bermasalah". Tangkap yang spesifik:
> `httpx.HTTPError`.

#### Cek tipe

```bash
uv run basedpyright
```

Harus **0 error**. Berkas ini yang paling sering memicunya, karena menerima dan
mengembalikan JSON:

| Pesan | Sebab | Perbaikan |
| --- | --- | --- |
| `Expected type arguments for generic class "dict"` | `params: dict` atau `-> dict` | `Mapping[str, ParamValue]`, `dict[str, Any]` |
| `Type "X" is not assignable to "Y"` | anotasi tidak cocok dengan isi | perbaiki anotasinya, jangan matikan pemeriksaannya |
| `Return type is Any` | method belum diberi anotasi nilai kembali | `-> dict[str, Any]` + `cast(dict[str, Any], response.json())` |
| `... is not used; assign to variable "_"` | hasil `raise_for_status()` tidak dipakai | `_ = response.raise_for_status()` |

Aturan lengkapnya ada di [`AGENTS.md`](../../AGENTS.md) bagian **Pemeriksaan tipe**.
basedpyright memeriksa bentuk, bukan nilai: tes ke API asli tetap perlu.

---

## 6. Langkah 3 — `exceptions.py`: kosakata error aplikasi

Tanpa ini, `services` harus menebak-nebak apakah kegagalan berarti "kota tidak ada" atau
"internet mati" — dua hal yang butuh respons HTTP berbeda (404 vs 502).

```python
class LocationNotFoundError(Exception):
    """Kota yang dicari tidak ada di hasil geocoding."""


class WeatherAPIError(Exception):
    """Open-Meteo tidak dapat dihubungi atau membalas dengan error."""
```

Tidak ada yang bisa dicek sekarang. Ini baru "dipakai" di langkah berikutnya.

---

## 7. Langkah 4 — `services/`: tempat aturan bisnis tinggal

### Konsep: dependency injection, tanpa istilah rumit

`WeatherService` **tidak membuat** client sendiri. Client diberikan dari luar:

```python
class WeatherService:
    def __init__(self, api_client: WeatherApi) -> None:
        self._api_client: WeatherApi = api_client
```

Kenapa repot-repot? Karena saat tes, kamu bisa memberi **client palsu** yang menjawab tanpa
internet. Satu baris ini yang membuat bagian 11 (tes) mungkin dilakukan.

### Di mana kode Langkah 4 diletakkan

| Berkas | Isi | Yang kamu lakukan |
| --- | --- | --- |
| `backend/src/weather_search/clients/weather_api.py` | Protocol `WeatherApi` | sudah ada; cocokkan isinya |
| `backend/src/weather_search/weather_codes.py` | tabel WMO + `weather_code_to_text` | **buat berkas baru** |
| `backend/src/weather_search/services/weather_service.py` | class `WeatherService` | **isi berkas yang sudah ada** |

Aturan penempatan umum ada di §2.1. Ketiga berkas ini sengaja dipisah: Protocol di
`clients/`, pemetaan di root package, aturan bisnis di `services/`.

### Enam tahap `get_weather_report(city)`

| Tahap | Yang dilakukan | Yang bisa salah |
| --- | --- | --- |
| 1 | `search_location(city)` | hasil kosong → `LocationNotFoundError` |
| 2 | Bentuk `Location` dari hasil pertama | nama field beda |
| 3 | `get_current_weather(lat, lon)` → `CurrentWeather` | field hilang |
| 4 | Hitung jendela tanggal | salah zona waktu |
| 5 | `get_historical_weather(...)` → 7 `DailyWeather` | jumlah hari bukan 7 |
| 6 | Susun `WeatherReport` | Pydantic menolak |

### Bagian 0 — Protocol `WeatherApi`

**Taruh di:** `backend/src/weather_search/clients/weather_api.py`

Berkas ini kemungkinan sudah ada. Kalau belum, buat persis seperti ini:

```python
from typing import Any, Protocol


class WeatherApi(Protocol):
    """Bentuk client yang dibutuhkan service. Client asli dan fake sama-sama cocok."""

    def search_location(self, city: str) -> dict[str, Any]: ...

    def get_current_weather(self, latitude: float, longitude: float) -> dict[str, Any]: ...

    def get_historical_weather(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> dict[str, Any]: ...
```

`...` adalah isi method Protocol: tidak dijalankan, hanya mendeklarasikan tanda tangan.
`WeatherAPIClient` dan `FakeClient` otomatis dianggap memenuhi `WeatherApi` selama punya
tiga method dengan tanda tangan yang sama. Inilah yang membuat tes tanpa internet mungkin.

> **Penting:** nama parameter Protocol harus sama dengan client asli. Client memakai
> `search_location(self, city: str)`, jadi Protocol juga harus `city`, bukan `location`.
> basedpyright membandingkan nama parameter saat mencocokkan Protocol. Kalau berkas
> `weather_api.py` yang sudah ada masih memakai `location`, ganti satu kata itu.

### Bagian 1 — `weather_codes.py` (berkas baru)

**Taruh di:** `backend/src/weather_search/weather_codes.py`

Kenapa di root package, bukan di `services/`? Karena pemetaan ini adalah kamus bersama,
bukan aturan bisnis satu service. `exceptions.py` juga berada di root. Dengan satu modul,
kode `61` selalu menjadi teks yang sama di cuaca saat ini maupun riwayat.

```python
"""Pemetaan kode cuaca WMO dari Open-Meteo menjadi teks Indonesia.

Hanya ada di satu modul supaya kode 61 selalu menjadi teks yang sama, baik untuk
cuaca saat ini maupun riwayat harian.
"""

from collections.abc import Mapping

# Nama kode mengikuti tabel WMO yang dipakai Open-Meteo.
WEATHER_CODE_TEXT: Mapping[int, str] = {
    0: "Cerah",
    1: "Cerah berawan",
    2: "Berawan sebagian",
    3: "Mendung",
    45: "Berkabut",
    48: "Kabut beku",
    51: "Gerimis ringan",
    53: "Gerimis sedang",
    55: "Gerimis lebat",
    56: "Gerimis beku ringan",
    57: "Gerimis beku lebat",
    61: "Hujan ringan",
    63: "Hujan sedang",
    65: "Hujan lebat",
    66: "Hujan beku ringan",
    67: "Hujan beku lebat",
    71: "Salju ringan",
    73: "Salju sedang",
    75: "Salju lebat",
    77: "Butir salju",
    80: "Hujan lokal ringan",
    81: "Hujan lokal sedang",
    82: "Hujan lokal lebat",
    85: "Hujan salju ringan",
    86: "Hujan salju lebat",
    95: "Badai petir",
    96: "Badai petir dengan hujan es ringan",
    99: "Badai petir dengan hujan es lebat",
}


def weather_code_to_text(code: int) -> str:
    """Terjemahkan kode WMO; kode yang tidak dikenal tetap punya teks."""
    return WEATHER_CODE_TEXT.get(code, "Tidak diketahui")
```

Perhatikan `.get(code, "Tidak diketahui")`, bukan `WEATHER_CODE_TEXT[code]`. Open-Meteo
bisa mengirim kode baru yang belum ada di tabelmu; `[...]` akan melempar `KeyError`,
sedangkan `.get` tetap memberi jawaban yang jujur.

### Bagian 2 — `weather_service.py` (isi penuh)

**Taruh di:** `backend/src/weather_search/services/weather_service.py`

Ganti seluruh isi stub `...` dengan kode berikut. Kode ini sudah diuji: `ruff` bersih dan
`basedpyright` 0 error/0 warning.

```python
import datetime as dt
from collections.abc import Mapping
from typing import cast
from zoneinfo import ZoneInfo

from pydantic import ValidationError

from weather_search.clients.weather_api import WeatherApi
from weather_search.exceptions import LocationNotFoundError, WeatherAPIError
from weather_search.models.current_weather import CurrentWeather
from weather_search.models.daily_weather import DailyWeather
from weather_search.models.location import Location
from weather_search.models.weather_report import WeatherReport
from weather_search.weather_codes import weather_code_to_text


class WeatherService:
    def __init__(self, api_client: WeatherApi) -> None:
        self._api_client: WeatherApi = api_client

    def get_weather_report(self, city: str) -> WeatherReport:
        # Tahap 1: cari lokasi. Kota yang tidak ada bukan error server.
        raw_location = self._api_client.search_location(city)
        results = raw_location.get("results")
        if not results:
            raise LocationNotFoundError(f"Kota '{city}' tidak ditemukan.")

        try:
            # Tahap 2: bentuk Location. Pydantic yang memvalidasi field-nya.
            top = cast("Mapping[str, object]", results[0])
            location = Location.model_validate(top)

            # Tahap 3: cuaca saat ini.
            raw_now = self._api_client.get_current_weather(
                location.latitude, location.longitude
            )
            now = cast("Mapping[str, object]", raw_now["current"])
            code_now = cast(int, now["weather_code"])
            current = CurrentWeather(
                temperature=cast(float, now["temperature_2m"]),
                precipitation=cast(float, now["precipitation"]),
                weather_code=code_now,
                condition=weather_code_to_text(code_now),
            )

            # Tahap 4: "hari ini" mengikuti zona waktu lokasi, bukan server.
            timezone = cast(str, raw_now["timezone"])
            today = dt.datetime.now(ZoneInfo(timezone)).date()
            raw_history = self._api_client.get_historical_weather(
                location.latitude,
                location.longitude,
                (today - dt.timedelta(days=7)).isoformat(),
                (today - dt.timedelta(days=1)).isoformat(),
            )

            # Tahap 5: lima array paralel -> satu DailyWeather per hari.
            daily = cast("Mapping[str, list[object]]", raw_history["daily"])
            days = [
                dt.date.fromisoformat(day) for day in cast("list[str]", daily["time"])
            ]
            temp_maxes = cast("list[float]", daily["temperature_2m_max"])
            temp_mins = cast("list[float]", daily["temperature_2m_min"])
            rains = cast("list[float]", daily["precipitation_sum"])
            codes = cast("list[int]", daily["weather_code"])
            history = [
                DailyWeather(
                    date=day,
                    temp_max=temp_max,
                    temp_min=temp_min,
                    precipitation=rain,
                    weather_code=code,
                    condition=weather_code_to_text(code),
                )
                for day, temp_max, temp_min, rain, code in zip(
                    days, temp_maxes, temp_mins, rains, codes, strict=True
                )
            ]

            # Tahap 6: Pydantic menolak laporan yang bukan tepat 7 hari.
            return WeatherReport(
                location=location,
                current_weather=current,
                daily_history=history,
            )
        except (ValidationError, KeyError, IndexError, TypeError, ValueError) as exc:
            raise WeatherAPIError("Data cuaca dari penyedia tidak lengkap.") from exc
```

#### Apa yang dilakukan tiap bagian

| Bagian | Kode kunci | Kenapa begitu |
| --- | --- | --- |
| Cari lokasi | `if not results: raise LocationNotFoundError(...)` | Kota tidak ada adalah 404, bukan 500. Client tidak melempar error untuk hasil kosong |
| Bentuk `Location` | `Location.model_validate(top)` | Pydantic memeriksa `name`, `country`, `latitude`, `longitude` sekaligus |
| Cuaca saat ini | `now["temperature_2m"]` → `temperature` | Nama field API dan model memang beda; pemetaan terjadi di sini |
| Jendela tanggal | `today - 7` sampai `today - 1` | Tepat 7 hari, hari ini tidak ikut |
| Riwayat | `zip(..., strict=True)` | Kalau jumlah array tidak sama, langsung error, bukan data tertukar diam-diam |
| Laporan | `WeatherReport(...)` | `daily_history` divalidasi tepat 7 item oleh model |
| Gagal bentuk data | `except (...): raise WeatherAPIError(...) from exc` | Pengguna melihat pesan jelas, bukan 500 tanpa keterangan |

#### Kenapa ada banyak `cast(...)`

`cast` **tidak mengubah nilai saat runtime**. Ia hanya memberi tahu basedpyright: "percaya
padaku, ini bentuknya". Nilai asli tetap diperiksa Pydantic saat `model_validate` atau saat
`CurrentWeather(...)` dibuat.

Kenapa `Mapping[str, object]`, bukan `dict[str, Any]`? `Mapping` dipakai karena kita hanya
**membaca** isinya. `object` dipakai karena `Any` mematikan pemeriksaan tipe; dengan
`object`, setiap nilai harus di-`cast` ke bentuk yang kita harapkan, dan Pydantic tetap
memvalidasi isinya.

Tanpa `cast`, kode tetap jalan, tetapi basedpyright memberi warning `reportAny` karena
nilai JSON bertipe `Any` bocor ke kode bertipe. Proyek ini menargetkan 0 error **dan**
sedapat mungkin 0 warning untuk berkas baru. Kalau `cast` terasa berlebihan, boleh mulai
tanpa `cast`; yang wajib adalah 0 error.

### Tiga bagian yang paling sering salah

**a. Jendela tanggal harus ikut zona waktu lokasi.**

```python
timezone = cast(str, raw_now["timezone"])   # mis. "Asia/Jakarta", dari timezone=auto
today = dt.datetime.now(ZoneInfo(timezone)).date()
start = (today - dt.timedelta(days=7)).isoformat()
end = (today - dt.timedelta(days=1)).isoformat()
```

Kenapa bukan `dt.date.today()`? Karena itu tanggal **server**, bukan tanggal di kota yang
dicari. Untuk kota yang sudah melewati tengah malam, jendela tujuh harinya akan bergeser
satu hari. Ini bug yang tidak kelihatan sampai ada yang membandingkan dengan situs cuaca
lain.

Perhatikan juga bentuk jendelanya: `start = hari ini − 7`, `end = hari ini − 1`. **Hari ini
tidak ikut** dihitung sebagai riwayat.

**b. `zip()` mengubah "daftar-daftar paralel" menjadi "satu objek per hari".**

Archive API tidak mengirim 7 objek. Ia mengirim 5 daftar yang posisinya bersesuaian:

```python
history = [
    DailyWeather(date=day, temp_max=temp_max, temp_min=temp_min,
                 precipitation=rain, weather_code=code,
                 condition=weather_code_to_text(code))
    for day, temp_max, temp_min, rain, code in zip(
        days, temp_maxes, temp_mins, rains, codes, strict=True
    )
]
```

Elemen ke-*i* di setiap daftar milik hari yang sama. `zip` mengambil kolom, bukan baris.
`strict=True` membuat panjang yang berbeda langsung menjadi error.

**c. Bungkus kegagalan bentuk data, jangan biarkan jadi error 500.**

Kalau Open-Meteo mengirim 6 hari, Pydantic melempar `ValidationError`. Di controller itu
belum ditangani, sehingga pengguna melihat 500 yang tidak informatif. Tangkap di Service
lalu ubah:

```python
except (ValidationError, KeyError, IndexError, TypeError, ValueError) as exc:
    raise WeatherAPIError("Data cuaca dari penyedia tidak lengkap.") from exc
```

Jangan menangkap `WeatherAPIError` di sini. Error dari client (misalnya timeout) harus
naik apa adanya supaya pesannya tidak tertimpa "data tidak lengkap".

### ✅ Cek

Dari `backend/`, jalankan pemeriksaan statis lebih dulu:

```bash
uv run ruff check .
uv run basedpyright
```

Harapan: `ruff` menulis **All checks passed!** dan basedpyright **0 errors, 0 warnings**
untuk kedua berkas baru. Kalau ada warning `reportAny`, bandingkan dengan versi penuh di
atas — biasanya ada `cast` yang terlewat.

Lalu coba ke API asli (butuh internet):

```bash
uv run python - <<'PY'
from weather_search.clients.weather_api_client import WeatherAPIClient
from weather_search.services.weather_service import WeatherService

report = WeatherService(WeatherAPIClient()).get_weather_report("Bandung")
print(report.location.name, "|", report.current_weather.temperature, "C |", len(report.daily_history), "hari")
PY
```

Harus keluar nama kota, suhu, dan **7**. Coba juga kota yang tidak ada:

```bash
uv run python - <<'PY'
from weather_search.clients.weather_api_client import WeatherAPIClient
from weather_search.exceptions import LocationNotFoundError
from weather_search.services.weather_service import WeatherService

try:
    WeatherService(WeatherAPIClient()).get_weather_report("zzzzz")
except LocationNotFoundError as exc:
    print("benar, ditolak:", exc)
PY
```

Harus keluar `benar, ditolak: Kota 'zzzzz' tidak ditemukan.`, bukan `KeyError`.

> **Jebakan:** kalau jumlah hari bukan 7 dan kamu menambal dengan `min_length=0`, kamu
> sedang menyembunyikan bug. Perbaiki penyebabnya (cek jendela tanggal), bukan aturannya.

---

## 8. Langkah 5 — `controllers/`: menerjemahkan Python ke HTTP

### Konsep

Controller adalah **pelayan restoran**. Ia menerima pesanan, meneruskannya ke dapur, lalu
mengantar hasilnya. Ia tidak memasak.

Tiga alat FastAPI yang dipakai:

| Alat | Fungsi |
| --- | --- |
| `APIRouter(prefix="/api")` | Mengelompokkan endpoint, supaya `main.py` cukup satu baris `include_router` |
| `Query(..., min_length=2)` | Validasi input; gagal → otomatis 422 |
| `Depends(get_weather_service)` | FastAPI yang menyiapkan Service, kamu tidak membuatnya di sini |

### Kerjakan

`controllers/weather_controller.py`:

1. `router = APIRouter(prefix="/api")`
2. factory `get_weather_service()` yang mengembalikan `WeatherService(WeatherAPIClient())`,
   diberi `@lru_cache` agar client tidak dibuat ulang tiap request
3. endpoint `search_weather(city: str = Query(..., min_length=2), service=Depends(...))`
   dengan `response_model=WeatherReport`

Inti endpoint: **terjemahkan exception jadi status**.

```python
    try:
        return service.get_weather_report(city)
    except LocationNotFoundError:
        raise HTTPException(status_code=404, detail="Lokasi tidak ditemukan.") from None
    except WeatherAPIError:
        raise HTTPException(status_code=502, detail="Layanan cuaca sedang bermasalah.") from None
```

Perhatikan tidak ada `httpx` di file ini. Kalau ada, ada yang salah tempat.

### ✅ Cek

Belum bisa — router belum didaftarkan. Lanjut ke langkah 6.

---

## 9. Langkah 6 — `main.py`: merakit

```python
from fastapi import FastAPI

from weather_search.controllers import weather_controller

app = FastAPI(title="Weather Search API")
app.include_router(weather_controller.router)
```

Dua baris tambahan itu mengubah server kosong menjadi API yang hidup.

### ✅ Cek

```bash
uv run uvicorn weather_search.main:app --reload
curl -s "http://127.0.0.1:8000/api/weather?city=Bandung" | head -c 300
```

Empat status yang wajib kamu lihat dengan mata sendiri:

| Perintah | Status yang benar | Kalau salah, artinya |
| --- | --- | --- |
| `?city=Bandung` | `200` + JSON laporan | 500 → exception lolos, baca traceback |
| `?city=zzzzz` | `404` | 200 → Service tidak melempar `LocationNotFoundError` |
| `?city=a` | `422` | 200 → `Query(min_length=2)` lupa dipasang |
| Matikan Wi-Fi, lalu coba lagi | `502` | 500 → `httpx` error tidak dibungkus |

Cara melihat status: `curl -i -s "..." | head -1`.

---

## 10. Langkah 7 — tes: memastikan tidak rusak saat diubah

### Kenapa tes yang memakai internet itu buruk

Tes yang memanggil Open-Meteo akan gagal saat internet mati, lambat, dan hasilnya berubah
tiap hari. Karena itu kita pakai **fake client**: objek yang punya method sama tapi
menjawab dengan data karangan.

```python
from typing import Any


class FakeClient:
    def search_location(self, city: str) -> dict[str, Any]:
        return {}          # simulasi "kota tidak ditemukan"
```

Inilah buah dari dependency injection di langkah 4: `WeatherService(FakeClient())` bisa
dibuat dalam satu baris.

### Kerjakan

Buat `tests/test_weather_service.py` dengan minimal tiga tes:

| Tes | Fake client berperilaku | Yang diharapkan |
| --- | --- | --- |
| Kota tidak ada | `search_location` → `{}` | `pytest.raises(LocationNotFoundError)` |
| Laporan lengkap | mengembalikan data 7 hari | `len(report.daily_history) == 7` |
| Data kurang | hanya 6 hari | `pytest.raises(WeatherAPIError)` |

```python
import pytest

from weather_search.exceptions import LocationNotFoundError
from weather_search.services.weather_service import WeatherService


def test_lokasi_tidak_ditemukan():
    service = WeatherService(FakeClient())
    with pytest.raises(LocationNotFoundError):
        service.get_weather_report("zzzzz")
```

### ✅ Cek

```bash
uv run pytest -v
```

Harus muncul tiga nama tes dengan `PASSED`. Selama `tests/` kosong, pytest sengaja
keluar dengan kode 5 ("no tests ran") — itu bukan error.

---

## 11. Langkah 8 — uji dari frontend

Backend yang "jalan di curl" belum tentu jalan di browser. Uji lewat proxy Vite:

```bash
# terminal 1
cd backend && uv run uvicorn weather_search.main:app --reload

# terminal 2
cd frontend && npm run dev

# terminal 3
curl -s "http://localhost:5173/api/weather?city=Bandung"
```

Balasan JSON membuktikan rantai React → Vite → FastAPI utuh. Kalau yang keluar HTML,
proxy-nya bermasalah, bukan backend-nya.

Checklist kesesuaian dengan requirements:

- [ ] FR-01/02 — nama kota diterima, geocoding dipanggil
- [ ] FR-03 — `location.name` dan `location.country` terisi
- [ ] FR-04/05 — suhu, curah hujan, kondisi saat ini ada
- [ ] FR-06/07/08 — tepat 7 hari, masing-masing punya tanggal, max, min, hujan, kondisi
- [ ] FR-09 — kota tidak dikenal → 404 dengan pesan jelas
- [ ] FR-10 — API mati → 502, aplikasi tidak crash

---

## 12. Kesalahan umum: gejala → sebab → solusi

| Gejala | Sebab paling sering | Solusi |
| --- | --- | --- |
| `ModuleNotFoundError: weather_search` | Menjalankan `python` system, bukan `uv run` | Selalu `uv run ...`; cek `uv sync` sudah dijalankan |
| `ImportError: cannot import name 'X'` | Nama file/class beda, atau `__init__.py` belum diisi | Bandingkan nama file dengan nama impor |
| Selalu 422 | `city` dikirim sebagai parameter fungsi biasa tanpa `Query` | Pakai `Query(..., min_length=2)` |
| Selalu 404 untuk kota yang jelas ada | Membaca `results` yang kosong karena parameternya salah ketik | Bandingkan parameter dengan URL di browser |
| 500 dengan `KeyError: 'temperature_2m'` | Nama field JSON salah tebak | Lihat JSON asli, jangan menghafal |
| 500 dengan `ValidationError` | Jumlah hari bukan 7 | Bungkus jadi `WeatherAPIError`, lalu periksa jendela tanggal |
| `502` padahal internet hidup | `raise_for_status()` melempar untuk 4xx/5xx | Cetak `response.status_code` dan `response.text` sementara waktu |
| Riwayat bergeser satu hari | Pakai tanggal server, bukan `ZoneInfo(lokasi)` | Ulangi bagian 7a |
| Frontend `CORS error` | Memanggil `http://localhost:8000` langsung | Panggil `/api/...`, biarkan proxy yang meneruskan |

Cara membaca traceback: baca dari **bawah ke atas**. Baris terakhir = jenis error. Baris
`File "...", line N` pertama yang menyebut kode **kamu** (bukan `site-packages`) itulah
tempat masalahnya.

---

## 13. Setelah backend selesai

Urutan commit yang enak dibaca orang lain (dan dosen):

1. `feat: model data cuaca dengan validasi 7 hari`
2. `feat: client Open-Meteo (geocoding, forecast, archive)`
3. `feat: service penyusun laporan + penanganan error`
4. `feat: endpoint GET /api/weather`
5. `test: tes service dengan fake client`

Lalu berpindah ke frontend: [`frontend.md`](frontend.md) memandu `src/types/weather.ts`
(tipe kontrak sekali saja), kemudian `WeatherSearchForm` → `CurrentWeatherCard` →
`DailyWeatherList` → `WeatherApp` yang menyatukan semuanya.

---

## Lampiran A — peta istilah

| Istilah | Arti satu kalimat |
| --- | --- |
| Uvicorn | Server yang membuka port 8000 dan menerima koneksi |
| FastAPI | Framework yang memutuskan fungsi mana menangani URL mana |
| Pydantic | Pustaka pencetak objek bertipe yang menolak data cacat |
| httpx | Pustaka pengirim permintaan HTTP dari Python |
| APIRouter | "FastAPI mini" untuk mengelompokkan endpoint |
| Depends | Cara FastAPI menyiapkan objek yang dibutuhkan endpoint |
| Dependency injection | Memberi objek dari luar, bukan membuatnya di dalam |
| Query parameter | Bagian URL setelah `?`, mis. `city=Bandung` |
| Response model | Cetakan yang dipakai FastAPI untuk membentuk JSON balasan |
| Fake client | Objek tiruan dengan method sama, untuk tes tanpa internet |

## Lampiran B — rujukan

**Internal**

- [`../acuan/requirements.md`](../acuan/requirements.md) — persyaratan, nomor FR/NFR
- [`../acuan/oop-dan-teknologi.md`](../acuan/oop-dan-teknologi.md) — class diagram, alur
  runtime, penjelasan OOP
- [`../acuan/setup.md`](../acuan/setup.md) — alasan struktur dan tooling
- [`../../AGENTS.md`](../../AGENTS.md) — batas antar-lapisan dan aturan penamaan
- [`../progres/README.md`](../progres/README.md) — status pengerjaan per berkas

**Resmi**

- FastAPI — Bigger Applications: <https://fastapi.tiangolo.com/tutorial/bigger-applications/>
- FastAPI — Query parameters: <https://fastapi.tiangolo.com/tutorial/query-params/>
- FastAPI — Handling errors: <https://fastapi.tiangolo.com/tutorial/handling-errors/>
- Pydantic — Models: <https://docs.pydantic.dev/latest/concepts/models/>
- httpx — Quickstart: <https://www.python-httpx.org/quickstart/>
- Open-Meteo — Dokumentasi: <https://open-meteo.com/en/docs>
- pytest — Get started: <https://docs.pytest.org/en/stable/getting-started.html>

## Lampiran C — kalau mentok

1. **Baca ulang pesan error dari bawah**, lalu cari baris yang menyebut file milikmu.
2. **Kecilkan masalah.** Jangan jalankan semua lapisan; uji satu bagian dengan blok
   `uv run python - <<'PY'` seperti di setiap langkah `✅ Cek`.
3. **Pakai pembanding, jangan penyalinan.** [`../acuan/oop-dan-teknologi.md`](../acuan/oop-dan-teknologi.md)
   bagian 6.4 memuat kerangka kode lengkap. Buka, baca **satu method** yang kamu butuhkan,
   tutup dokumen, lalu tulis ulang dengan namamu sendiri. Menyalin seluruh file akan
   membuat kamu bingung saat ada bug — dan kode itu memang bukan tanpa celah (bagian
   "Celah pada kerangka kode" menjelaskannya).
4. **Beri waktu 20 menit.** Kalau belum pecah juga, tinggalkan, kerjakan langkah lain yang
   masih bisa, lalu kembali.
