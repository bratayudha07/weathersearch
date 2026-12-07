# Lapisan `controllers/`

Pelayan restoran: menerima pesanan HTTP, meneruskan ke dapur (`services/`), lalu
mengantar hasilnya. Tidak memasak.

## Status

| Berkas | Status | Catatan |
| --- | --- | --- |
| `weather_controller.py` | ✅ | [weather-controller](weather-controller.md) — 7 Des 2026, HTTP 200/404/422 |
| `watchlist_controller.py` | ✅ | [watchlist-controller](watchlist-controller.md) — v1.1 |
| `comparison_controller.py` | ✅ | [comparison-controller](comparison-controller.md) — 7 Des 2026, selalu `200` |

## Alat FastAPI yang dipakai

| Alat | Fungsi |
| --- | --- |
| `APIRouter` | mengelompokkan endpoint agar `main.py` tetap tipis |
| `Depends` | menyuntikkan `WeatherService` |
| `Query` | memvalidasi parameter `city` |
| `HTTPException` | menerjemahkan error aplikasi menjadi status HTTP |

## Peta status

| Status | Kapan | Sumber exception |
| --- | --- | --- |
| `200` | laporan terbentuk | — |
| `404` | kota tidak dikenal | `LocationNotFoundError` |
| `422` | `city` kosong / terlalu pendek | validasi `Query` |
| `502` | Open-Meteo gagal | `WeatherAPIError` |

## Aturan lapisan

- Tidak boleh `httpx` dan tidak boleh menyebut URL Open-Meteo.
- Tidak ada aturan bisnis di sini; semua di `services/`.
- Kembalikan `WeatherReport` (objek), bukan `dict`, supaya schema `/docs` terbentuk.
- Jangan menelan exception; terjemahkan dengan `raise ... from exc`.

## Jebakan

| Jebakan | Akibat |
| --- | --- |
| memanggil `WeatherAPIClient` langsung | lapisan tembus, service jadi tidak terpakai |
| `return report.model_dump()` | schema `/docs` hilang, validasi respons mati |
| `except Exception: return {"error": ...}` | status 200 untuk kegagalan, frontend tidak bisa membedakan |
| tanpa `Query(min_length=...)` | `?city=` kosong lolos sampai ke geocoding |
