# `comparison_service.py` ✅

**Status:** ✅ service, tes, dan endpoint selesai (7 Desember 2026)
**Berkas:** `backend/src/weather_search/services/comparison_service.py`

## Yang dibangun

Menyusun satu baris per kota pantau. Kegagalan satu kota tidak menggagalkan tabel.

| Bagian | Tugas |
| --- | --- |
| `ReportProvider` (Protocol) | kontrak sempit: hanya `get_weather_report(city)` |
| `ComparisonService(report_provider)` | provider disuntikkan, jadi tes tidak butuh internet |
| `get_comparison()` | `list[ComparisonRow]`, urut seperti daftar pantau |

## Isi final

**Taruh di:** `backend/src/weather_search/services/comparison_service.py`

```python
"""Menyusun tabel perbandingan: satu baris per kota, gagal per baris."""

from typing import Protocol

from weather_search.exceptions import LocationNotFoundError, WeatherAPIError
from weather_search.models.comparison_row import ComparisonRow
from weather_search.models.weather_report import WeatherReport
from weather_search.repositories import list_all


class ReportProvider(Protocol):
    """Bagian `WeatherService` yang dipakai di sini; tes bisa memakai objek palsu."""

    def get_weather_report(self, city: str) -> WeatherReport: ...


class ComparisonService:
    """Tidak menggagalkan seluruh tabel hanya karena satu kota bermasalah."""

    def __init__(self, report_provider: ReportProvider) -> None:
        self._report_provider: ReportProvider = report_provider

    def get_comparison(self) -> list[ComparisonRow]:
        """Satu baris per item pantau, urut seperti daftar pantau."""
        rows: list[ComparisonRow] = []
        for item in list_all():
            try:
                report = self._report_provider.get_weather_report(item.city)
            except (LocationNotFoundError, WeatherAPIError) as exc:
                # Baris gagal tetap tampil dengan pesan, bukan suhu 0 atau data contoh.
                rows.append(
                    ComparisonRow(
                        city=item.city,
                        label=item.label,
                        report=None,
                        error=str(exc),
                    )
                )
            else:
                rows.append(
                    ComparisonRow(
                        city=item.city,
                        label=item.label,
                        report=report,
                        error=None,
                    )
                )
        return rows
```

## Keputusan

| Keputusan | Alasan |
| --- | --- |
| menerima `ReportProvider`, bukan `WeatherAPIClient` | service ini tidak perlu tahu HTTP; yang dibutuhkan hanya laporan jadi |
| menangkap `LocationNotFoundError` dan `WeatherAPIError` saja | dua error itu yang punya arti bisnis; bug lain harus tetap muncul |
| `report=None` + `error=str(exc)` | larangan `AGENTS.md` aturan 7: jangan isi suhu `0` sebagai pengganti |
| urutan mengikuti repository | satu sumber urutan; service tidak menyortir ulang |

## Hubungan dengan controller

`WeatherService` sudah ada, jadi `ComparisonService` sudah dipakai di jalur utama:

- `controllers/comparison_controller.py` menerima `ComparisonService` lewat
  `Depends`;
- `GET /api/comparison` terdaftar di `main.py` dan selalu membalas `200`.

Controller-nya tidak menambah aturan bisnis; ia hanya membungkus hasil
`get_comparison()` menjadi `ComparisonResponse`.

## Bukti verifikasi

| Cek | Hasil |
| --- | --- |
| `uv run pytest -q` | 4 tes comparison lulus (total 28) |
| `uv run basedpyright` | 0 error |
| `uv run ruff check .` | bersih |

Tes membuktikan: daftar kosong -> `[]`; satu kota gagal -> baris lain tetap berhasil;
`report` dan `error` tidak pernah terisi bersamaan.
