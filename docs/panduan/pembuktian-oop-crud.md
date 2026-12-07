# Pembuktian OOP dan CRUD (carbon-now-cli)

Screenshot di [`../aset/pembuktian-oop-crud/`](../aset/pembuktian-oop-crud/) dibuat
dari **kode yang benar-benar berjalan di repo**, bukan dari contoh terpisah. Alatnya
`carbon-now-cli`; skrip pembuatnya ada di
[`../../scripts/buat-screenshot-carbon.py`](../../scripts/buat-screenshot-carbon.py).

## Hubungan dengan diagram awal

| Diagram awal | Screenshot pembuktian |
| --- | --- |
| [`weathertrack.png`](../aset/weathertrack.png) — halaman **Backend** | `00` sampai `06`, `10` |
| [`weathertrack-CRUD.png`](../aset/weathertrack-CRUD.png) — halaman **CRUD v1.1** | `07` sampai `09` |

Diagram menunjukkan bentuk class. Screenshot menunjukkan isi class yang sama di
kode: field, method, SQL, dan endpoint.

## Daftar gambar

| Gambar | Diambil dari | Yang dibuktikan |
| --- | --- | --- |
| `00-class-diagram-oop.png` | Mermaid di `docs/acuan/oop-dan-teknologi.md` | Sumber class diagram yang dipresentasikan |
| `01-oop-model-cuaca.png` | `models/location.py`, `current_weather.py`, `daily_weather.py`, `weather_report.py` | Empat class data mewarisi `BaseModel`; `WeatherReport` memiliki `Location`, `CurrentWeather`, dan tepat 7 `DailyWeather` |
| `02-oop-model-crud.png` | `models/watchlist_item.py`, `comparison_row.py` | `WatchlistItem` dan `ComparisonRow` sebagai model Pydantic; `ComparisonRow.report` boleh `None` |
| `03-oop-client-cuaca.png` | `clients/weather_api.py`, `weather_api_client.py` | `WeatherApi` Protocol (kontrak) dan `WeatherAPIClient` (implementasi HTTP) |
| `04-oop-service-cuaca.png` | `services/weather_service.py` | `WeatherService` mengatur enam tahap: cari lokasi, cuaca kini, riwayat 7 hari, susun `WeatherReport` |
| `05-oop-service-watchlist.png` | `services/watchlist_service.py` | Aturan bisnis daftar pantau: validasi kota, batas 5, konflik, item tidak ditemukan |
| `06-oop-service-comparison.png` | `services/comparison_service.py` | `ComparisonService` menyusun satu baris per kota; gagal satu kota tidak menggagalkan tabel |
| `07-crud-schema-sqlite.png` | `repositories/watchlist_repository.py` | `CREATE TABLE`, indeks unik `NOCASE`, dan pemetaan baris SQLite ke model |
| `08-crud-repository.png` | `repositories/watchlist_repository.py` | **Create** (`add`), **Read** (`list_all`, `find_by_city`, `find_by_id`), **Update** (`update`), **Delete** (`delete`) |
| `09-crud-controller.png` | `controllers/watchlist_controller.py` | Endpoint `GET/POST/PATCH/DELETE /api/watchlist`, status `201/204/404/409/422` |
| `10-oop-controller-cuaca.png` | `controllers/weather_controller.py`, `comparison_controller.py` | Controller cuaca dan perbandingan; `HTTPException` hanya ada di lapisan ini |

## Cara membaca untuk presentasi

1. Tunjukkan diagram awal (`weathertrack.png` atau `weathertrack-CRUD.png`).
2. Buka screenshot yang sesuai, misalnya `04` untuk `WeatherService`, atau `08`
   untuk CRUD repository.
3. Sebutkan satu bukti konkret: nama class, nama method, atau status HTTP.

Kalau dosen bertanya "mana `get_info()` yang ada di diagram?" — method itu sengaja
**tidak** dibuat karena belum ada pemakainya. Alasannya dicatat di
[`../progres/keputusan.md`](../progres/keputusan.md) baris `get_info()`.

## Membuat ulang screenshot

Prasyarat:

```bash
npm install -g carbon-now-cli
# carbon-now-cli memakai Playwright; kalau browser belum ada:
node "$(npm root -g)/carbon-now-cli/node_modules/playwright/cli.js" install chromium
```

Jalankan dari akar repo:

```bash
python3 scripts/buat-screenshot-carbon.py
```

Skrip mengambil potongan langsung dari berkas sumber, menulis file sementara di
`/tmp/opencode/`, lalu memanggil `carbon-now`. Hasilnya ditimpa di
`docs/aset/pembuktian-oop-crud/`. Kalau `carbon.now.sh` lambat, skrip mencoba ulang
sampai tiga kali.

> Catatan: `carbon-now-cli` mengirim kode ke `carbon.now.sh` untuk dirender. Jangan
> pakai skrip ini untuk kode yang bersifat rahasia.
