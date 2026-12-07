# `weather_service.py` ✅

**Status:** ✅ terverifikasi 7 Desember 2026 — Bandung 7 hari, kota tidak ada 404,
`ruff` bersih, `basedpyright` 0 error
**Berkas:** `backend/src/weather_search/services/weather_service.py`
**Panduan langkah:** [`../../../panduan/backend.md`](../../../panduan/backend.md) §7
**Kontrak:** [`../../../acuan/requirements.md`](../../../acuan/requirements.md) §8.1

Prasyarat yang sudah siap: `models/` ✅, `exceptions.py` ✅,
`clients/weather_api_client.py` ✅, `clients/weather_api.py` ✅. Aturan lapisan ada di
[`README.md`](README.md); jangan diulang di sini.

## Bentuk yang dituju

Satu class, satu method publik. Tugasnya mengubah tiga jawaban `dict` dari client
menjadi satu `WeatherReport` yang sudah divalidasi Pydantic. Langkah ini juga menambah
satu fungsi pemetaan `weather_code -> condition` di berkas terpisah.

| Bagian | Tanda tangan |
| --- | --- |
| constructor | `WeatherService(api_client: WeatherApi)` |
| method publik | `get_weather_report(city: str) -> WeatherReport` |

Isi lengkap kedua method ada di [Kode penuh](#kode-penuh) di bawah.

## Lokasi berkas dan class

| Yang dibuat | Taruh di | Nama |
| --- | --- | --- |
| Protocol bentuk client | `backend/src/weather_search/clients/weather_api.py` | class `WeatherApi` |
| Pemetaan kode cuaca | `backend/src/weather_search/weather_codes.py` | fungsi `weather_code_to_text` |
| Service | `backend/src/weather_search/services/weather_service.py` | class `WeatherService` |
| Tes service | `backend/tests/test_weather_service.py` | `FakeClient` + tes |

Aturan penempatan umum ada di panduan §2.1. Kode lengkap ketiga berkas sumber
(`weather_api.py`, `weather_codes.py`, `weather_service.py`) ada di catatan ini,
di bagian [Kode penuh](#kode-penuh). Panduan §7 memuat versi yang sama beserta
penjelasan langkahnya.

## Kenapa parameter client dianotasi `WeatherApi`, bukan `WeatherAPIClient`

Tes di Langkah 7 memberi **client palsu** yang tidak menyentuh internet. Kalau
constructor dianotasi `WeatherAPIClient`, berdasarkan tipe client palsu itu bukan
`WeatherAPIClient` — basedpyright menolaknya, padahal secara perilaku ia sudah cukup.

Jawabannya `Protocol`: kontrak bentuk, bukan class konkret.

Kode lengkap `WeatherApi` ada di [Kode penuh](#kode-penuh) bagian pertama di bawah.

`...` adalah isi method Protocol: tidak dijalankan, hanya mendeklarasikan tanda tangan.
`WeatherAPIClient` dan `FakeClient` otomatis dianggap memenuhi `WeatherApi` selama
punya tiga method dengan tanda tangan yang sama. Berkasnya ada di
`backend/src/weather_search/clients/weather_api.py`.

> **Perhatikan nama parameter.** Client memakai `search_location(self, city: str)`.
> Protocol harus memakai `city` juga; basedpyright membandingkan nama parameter saat
> mencocokkan Protocol. Kalau berkas yang ada masih memakai `location`, ganti satu kata
> itu — kalau tidak, `WeatherService(WeatherAPIClient())` ditolak saat pemeriksaan tipe.

## Kode penuh

Tiga berkas berikut adalah isi final yang sekarang berjalan di repo: Protocol, modul
pemetaan kode cuaca, dan service. Ketiganya sudah diuji dengan `ruff` bersih dan
`basedpyright` 0 error/0 warning.

### Bagian 0 — `weather_api.py` (berkas sudah ada)

**Taruh di:** `backend/src/weather_search/clients/weather_api.py`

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

### Bagian 1 — `weather_codes.py` (berkas baru)

**Taruh di:** `backend/src/weather_search/weather_codes.py`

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

### Bagian 2 — `weather_service.py` (isi penuh)

**Taruh di:** `backend/src/weather_search/services/weather_service.py`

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

## Alur `get_weather_report(city)`

| # | Langkah | Gagal berarti |
| --- | --- | --- |
| 1 | `search_location(city)` | `results` tidak ada -> `LocationNotFoundError` |
| 2 | bentuk `Location` dari `results[0]` | field beda -> `WeatherAPIError` |
| 3 | `get_current_weather(lat, lon)` -> `CurrentWeather` | — |
| 4 | hitung `start`/`end` dari zona waktu lokasi | — |
| 5 | `get_historical_weather(...)` -> 7 `DailyWeather` | jumlah bukan 7 -> `WeatherAPIError` |
| 6 | susun `WeatherReport` | `ValidationError` -> `WeatherAPIError` |

Rincian tiap tahap, kode lengkap, dan penjelasan per baris ada di panduan §7. Catatan
ini menyimpan kode yang sama dalam bentuk siap salin di atas, plus cara memeriksanya.

## Keputusan yang sudah diambil

| Hal | Keputusan | Alasan |
| --- | --- | --- |
| letak pemetaan `weather_code -> condition` | satu modul `backend/src/weather_search/weather_codes.py` | satu kamus untuk cuaca saat ini dan riwayat; model tidak perlu tahu tabel WMO |
| helper privat (`_find_location`, `_build_history`) | inline dulu, ditandai komentar tahap 1–6 | alurnya satu arah dan mudah dibaca berurutan; dipecah kalau nanti ada tahap yang dipakai ulang |

Keputusan pemetaan sudah dipindahkan dari [`../../keputusan.md`](../../keputusan.md);
keputusan helper dicatat di sini. Kode lengkapnya ada di [Kode penuh](#kode-penuh) di
atas, sudah diuji `ruff` + `basedpyright` di salinan sementara.

## Jebakan yang sudah terbukti

| Jebakan | Gejala | Perbaikan |
| --- | --- | --- |
| `dt.date.today()` | riwayat bergeser satu hari untuk kota beda zona waktu | `dt.datetime.now(ZoneInfo(tz)).date()` |
| `start = today - 6` | hasil 6 hari, Pydantic menolak | `start = today - 7`, `end = today - 1` |
| `zip` dipakai dengan urutan array salah | tanggal benar, suhu tertukar | urutan array harus sama dengan urutan parameter `DailyWeather` |
| `ValidationError` dibiarkan | pengguna melihat 500 tanpa pesan | bungkus jadi `WeatherAPIError("Data cuaca ... tidak lengkap.") from exc` |
| mengembalikan data contoh saat gagal | frontend menampilkan cuaca palsu | larangan `AGENTS.md`; lempar exception |

## Verifikasi

Dijalankan di repo pada 7 Desember 2026 dari `backend/`:

```bash
uv run ruff check .        # All checks passed!
uv run basedpyright        # 0 errors, 0 warnings, 0 notes
uv run pytest -q           # 39 tes lulus, termasuk 5 tes weather_service
```

Uji langsung ke API asli:

```bash
uv run python - <<'PY'
from weather_search.clients.weather_api_client import WeatherAPIClient
from weather_search.services.weather_service import WeatherService

report = WeatherService(WeatherAPIClient()).get_weather_report("Bandung")
print(report.location.name, "|", report.current_weather.temperature, "C |", len(report.daily_history), "hari")
PY
```

| Cek | Hasil 7 Des 2026 |
| --- | --- |
| keluaran `Bandung` | `Kota Bandung \| 26.3 C \| 7 hari` |
| rentang tanggal | `2026-11-30` sampai `2026-12-06` (kemarin, zona waktu lokasi) |
| `daily_history` | tepat 7 item, tanggal berurutan |
| kota `zzzzz` | `LocationNotFoundError: Kota 'zzzzz' tidak ditemukan.` |
| `ruff` / `basedpyright` | `All checks passed!` / `0 errors, 0 warnings, 0 notes` |

Uji di atas butuh internet karena memakai client asli. Tes tanpa internet sudah ada
di `backend/tests/test_weather_service.py` (`FakeClient` + lima tes) dan lulus; lihat
[`tests.md`](../tests.md).

## Checklist

- [x] `WeatherApi` Protocol ada di `clients/weather_api.py` dan dipakai sebagai anotasi constructor
- [x] `weather_codes.py` ada di root package dan dipakai tahap 3 serta 5
- [x] `results` kosong -> `LocationNotFoundError`
- [x] jendela tanggal memakai `ZoneInfo(raw_now["timezone"])`
- [x] `zip(..., strict=True)` menghasilkan 7 `DailyWeather`
- [x] `ValidationError` / `KeyError` -> `WeatherAPIError`
- [x] tidak ada `import httpx`, `HTTPException`, atau SQL di berkas ini
- [x] `ruff` bersih, `basedpyright` 0 error
- [x] status di `README.md` lapisan dan `docs/progres/README.md` diperbarui
