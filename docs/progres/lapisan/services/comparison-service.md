# `comparison_service.py` 🟨

**Status:** 🟨 service + tes selesai; **endpoint menunggu `weather_service.py`**
**Berkas:** `backend/src/weather_search/services/comparison_service.py`

## Yang dibangun

Menyusun satu baris per kota pantau. Kegagalan satu kota tidak menggagalkan tabel.

| Bagian | Tugas |
| --- | --- |
| `ReportProvider` (Protocol) | kontrak sempit: hanya `get_weather_report(city)` |
| `ComparisonService(report_provider)` | provider disuntikkan, jadi tes tidak butuh internet |
| `get_comparison()` | `list[ComparisonRow]`, urut seperti daftar pantau |

## Keputusan

| Keputusan | Alasan |
| --- | --- |
| menerima `ReportProvider`, bukan `WeatherAPIClient` | service ini tidak perlu tahu HTTP; yang dibutuhkan hanya laporan jadi |
| menangkap `LocationNotFoundError` dan `WeatherAPIError` saja | dua error itu yang punya arti bisnis; bug lain harus tetap muncul |
| `report=None` + `error=str(exc)` | larangan `AGENTS.md` aturan 7: jangan isi suhu `0` sebagai pengganti |
| urutan mengikuti repository | satu sumber urutan; service tidak menyortir ulang |

## Yang belum bisa dikerjakan

`ComparisonService` butuh objek yang punya `get_weather_report(city)`, yaitu
`WeatherService` di jalur utama. Berkas itu belum ada, jadi:

- controller `comparison_controller.py` belum ditulis;
- `GET /api/comparison` belum terdaftar di `main.py`.

Tes service tetap bisa jalan karena memakai `FakeProvider`.

## Bukti verifikasi

| Cek | Hasil |
| --- | --- |
| `uv run pytest -q` | 4 tes comparison lulus (total 28) |
| `uv run basedpyright` | 0 error |
| `uv run ruff check .` | bersih |

Tes membuktikan: daftar kosong -> `[]`; satu kota gagal -> baris lain tetap berhasil;
`report` dan `error` tidak pernah terisi bersamaan.
