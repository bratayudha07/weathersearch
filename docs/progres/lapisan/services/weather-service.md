# `weather_service.py` ⬜

**Status:** rencana — berkas belum ditulis (disiapkan 2 Desember 2026)
**Berkas:** `backend/src/weather_search/services/weather_service.py`
**Panduan langkah:** [`../../../panduan/backend.md`](../../../panduan/backend.md) §7
**Kontrak:** [`../../../acuan/requirements.md`](../../../acuan/requirements.md) §8.1

Prasyarat yang sudah siap: `models/` ✅, `exceptions.py` ✅,
`clients/weather_api_client.py` ✅. Aturan lapisan ada di
[`README.md`](README.md); jangan diulang di sini.

## Yang akan dibangun

Satu class, satu method publik. Tugasnya mengubah tiga jawaban `dict` dari client
menjadi satu `WeatherReport` yang sudah divalidasi Pydantic.

```python
class WeatherService:
    def __init__(self, api_client: WeatherAPI) -> None: ...

    def get_weather_report(self, city: str) -> WeatherReport: ...
```

## Kenapa parameter client dianotasi `WeatherAPI`, bukan `WeatherAPIClient`

Tes di Langkah 7 memberi **client palsu** yang tidak menyentuh internet. Kalau
constructor dianotasi `WeatherAPIClient`, berdasarkan tipe client palsu itu bukan
`WeatherAPIClient` — basedpyright menolaknya, padahal secara perilaku ia sudah cukup.

Jawabannya `Protocol`: kontrak bentuk, bukan class konkret.

```python
from typing import Any, Protocol


class WeatherAPI(Protocol):
    """Bentuk client yang dibutuhkan service. Client asli dan fake sama-sama cocok."""

    def search_location(self, city: str) -> dict[str, Any]: ...

    def get_current_weather(self, latitude: float, longitude: float) -> dict[str, Any]: ...

    def get_historical_weather(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> dict[str, Any]: ...
```

`...` adalah isi method Protocol: tidak dijalankan, hanya mendeklarasikan tanda tangan.
`WeatherAPIClient` dan `FakeClient` otomatis dianggap memenuhi `WeatherAPI` selama
punya tiga method dengan tanda tangan yang sama.

## Alur `get_weather_report(city)`

| # | Langkah | Gagal berarti |
| --- | --- | --- |
| 1 | `search_location(city)` | `results` tidak ada -> `LocationNotFoundError` |
| 2 | bentuk `Location` dari `results[0]` | field beda -> `WeatherAPIError` |
| 3 | `get_current_weather(lat, lon)` -> `CurrentWeather` | — |
| 4 | hitung `start`/`end` dari zona waktu lokasi | — |
| 5 | `get_historical_weather(...)` -> 7 `DailyWeather` | jumlah bukan 7 -> `WeatherAPIError` |
| 6 | susun `WeatherReport` | `ValidationError` -> `WeatherAPIError` |

Rincian tiap tahap dan potongan kodenya ada di panduan §7. Catatan ini hanya
mengurutkan pekerjaan dan menyimpan cara memeriksanya.

## Kerangka yang dituju

Isi sendiri bagian `...`; urutannya sengaja dibuat eksplisit supaya tidak ada tahap
yang terlewat.

```python
import datetime as dt
from zoneinfo import ZoneInfo

from pydantic import ValidationError

from weather_search.exceptions import LocationNotFoundError, WeatherAPIError
from weather_search.models.current_weather import CurrentWeather
from weather_search.models.daily_weather import DailyWeather
from weather_search.models.location import Location
from weather_search.models.weather_report import WeatherReport


class WeatherService:
    def __init__(self, api_client: WeatherAPI) -> None:
        self._api_client: WeatherAPI = api_client

    def get_weather_report(self, city: str) -> WeatherReport:
        # 1. cari lokasi; tidak ada -> LocationNotFoundError
        # 2. Location(...) dari results[0]
        # 3. CurrentWeather(...) dari raw["current"]
        # 4. today = dt.datetime.now(ZoneInfo(raw["timezone"])).date()
        #    start = today - 7 hari, end = today - 1 hari
        # 5. zip lima array "daily" -> list[DailyWeather]
        # 6. WeatherReport(...) di dalam try/except
        ...
```

Dua keputusan yang belum diambil dan akan memengaruhi isi berkas ini:

| Hal | Pilihan | Kapan |
| --- | --- | --- |
| letak pemetaan `weather_code -> condition` | satu modul khusus vs fungsi di model | sebelum menulis tahap 3 dan 5 |
| helper privat (`_find_location`, `_build_history`) | dipisah vs inline | bebas; pisah kalau method utama melewati ~40 baris |

Keduanya tercatat di [`../../keputusan.md`](../../keputusan.md).

## Jebakan yang sudah terbukti

| Jebakan | Gejala | Perbaikan |
| --- | --- | --- |
| `dt.date.today()` | riwayat bergeser satu hari untuk kota beda zona waktu | `dt.datetime.now(ZoneInfo(tz)).date()` |
| `start = today - 6` | hasil 6 hari, Pydantic menolak | `start = today - 7`, `end = today - 1` |
| `zip` dipakai dengan urutan array salah | tanggal benar, suhu tertukar | urutan array harus sama dengan urutan parameter `DailyWeather` |
| `ValidationError` dibiarkan | pengguna melihat 500 tanpa pesan | bungkus jadi `WeatherAPIError("Data cuaca ... tidak lengkap.") from exc` |
| mengembalikan data contoh saat gagal | frontend menampilkan cuaca palsu | larangan `AGENTS.md`; lempar exception |

## Rencana verifikasi

Belum dijalankan — berkasnya belum ada. Setelah ditulis, jalankan dari `backend/`:

```bash
uv run ruff check .
uv run basedpyright
uv run python - <<'PY'
from weather_search.clients.weather_api_client import WeatherAPIClient
from weather_search.services.weather_service import WeatherService

report = WeatherService(WeatherAPIClient()).get_weather_report("Bandung")
print(report.location.name, "|", report.current_weather.temperature, "C |", len(report.daily_history), "hari")
PY
```

| Cek | Harapan |
| --- | --- |
| keluaran | nama kota, suhu, dan angka **7** |
| `daily_history` | tepat 7 item, tanggal berurutan |
| kota `zzzzz` | `LocationNotFoundError`, bukan `KeyError` |
| `ruff` / `basedpyright` | bersih / 0 error |

Butuh internet karena memakai client asli. Tes tanpa internet baru ada di Langkah 7
(`tests/test_weather_service.py` dengan `FakeClient`).

## Checklist

- [ ] `WeatherAPI` Protocol ada dan dipakai sebagai anotasi constructor
- [ ] `results` kosong -> `LocationNotFoundError`
- [ ] jendela tanggal memakai `ZoneInfo(raw["timezone"])`
- [ ] `zip` menghasilkan 7 `DailyWeather`
- [ ] `ValidationError` / `KeyError` -> `WeatherAPIError`
- [ ] tidak ada `import httpx`, `HTTPException`, atau SQL di berkas ini
- [ ] `ruff` bersih, `basedpyright` 0 error
- [ ] status di `README.md` lapisan dan `docs/progres/README.md` diperbarui
