# Catatan Progres Backend

Indeks catatan belajar. Panduan langkahnya tetap di
[`../panduan/backend.md`](../panduan/backend.md). Catatan dipecah **per lapisan**,
supaya satu bagian bisa dibaca sendiri tanpa menggulir semuanya.

**Terakhir diperbarui:** 3 Desember 2026
**Posisi sekarang:** jalur CRUD backend (model, repository, service watchlist, controller
watchlist) selesai serta teruji. Yang tersisa: `services/weather_service.py` dan
`controllers/weather_controller.py` (bagian pemilik proyek), lalu
`controllers/comparison_controller.py`. Frontend bukan bagian dari catatan ini.

## Cek tahap

```bash
python3 scripts/cek-tahap.py
```

Skrip membaca berkas yang benar-benar ada di `backend/src/weather_search/` lalu
melaporkan berkas pertama yang belum selesai. Kalau hasilnya berbeda dengan tabel
di bawah, **filesystem yang benar** — perbarui tabelnya.

Skrip hanya tahu berkasnya ada, bukan benar. Bukti kebenaran ada di tabel
verifikasi pada catatan tiap berkas di `lapisan/`.

## Struktur

```text
docs/progres/
├── README.md        indeks + status keseluruhan (kamu di sini)
├── konsep.md        istilah & perilaku library, lintas lapisan
├── log-error.md     error nyata: gejala -> sebab -> perbaikan
├── keputusan.md     hal yang sengaja ditunda
└── lapisan/
    ├── models/      bentuk data
    ├── clients/     satu-satunya pintu ke internet
    ├── services/    aturan bisnis
    ├── controllers/ terjemah HTTP <-> Python
    ├── main.md      perakitan (bukan lapisan)
    └── tests.md     tes lintas lapisan (bukan lapisan)
```

Setiap folder lapisan punya `README.md` sendiri: tanggung jawab, aturan, tabel
status, dan tautan ke catatan tiap berkas.

## Status keseluruhan

Keterangan: ⬜ belum · 🟨 ditulis, belum diverifikasi · ✅ lolos verifikasi

Catatan boleh disiapkan lebih awal sebagai **rencana**, tapi statusnya tetap ⬜
sampai berkas kerjanya ditulis dan lolos cek.

| # | Berkas | Status | Lapisan | Catatan | Bukti |
| --- | --- | --- | --- | --- | --- |
| 0 | `uv sync` | ✅ | — | — | `uv run` berjalan, `uv.lock` ada |
| 0 | `basedpyright` (dev) | ✅ | — | — | `uv run basedpyright` -> `0 errors, 0 warnings` |
| 0 | `/docs` Uvicorn | ⬜ | — | — | belum dicek |
| 1 | `models/location.py` | ✅ | [models](lapisan/models/README.md) | [location](lapisan/models/location.md) | JSON benar, data cacat ditolak, `ruff` bersih |
| 2 | `models/current_weather.py` | ✅ | [models](lapisan/models/README.md) | [current-weather](lapisan/models/current-weather.md) | 4 cek lolos: fields, JSON, `int_parsing`, `ruff` |
| 3 | `models/daily_weather.py` | ✅ | [models](lapisan/models/README.md) | [daily-weather](lapisan/models/daily-weather.md) | 6 field, `date` = `datetime.date`, tanggal mustahil ditolak |
| 4 | `models/weather_report.py` | ✅ | [models](lapisan/models/README.md) | [weather-report](lapisan/models/weather-report.md) | 7 lolos, 1/6/8 ditolak, error di `daily_history.2.weather_code` |
| 5 | `models/__init__.py` | ✅ | [models](lapisan/models/README.md) | [init](lapisan/models/init.md) | `__all__` 6 nama, `ruff` bersih |
| 6 | `clients/weather_api_client.py` | ✅ | [clients](lapisan/clients/README.md) | [weather-api-client](lapisan/clients/weather-api-client.md) | 3 method diuji ke API asli; kota tidak ada = 200 tanpa `results`; `basedpyright` 0 warning |
| 7 | `exceptions.py` | ✅ | — | — | dua class terimpor, nama sesuai `AGENTS.md` aturan 5 |
| 8 | `services/weather_service.py` | ⬜ | [services](lapisan/services/README.md) | [weather-service](lapisan/services/weather-service.md) (rencana) | belum dimulai |
| 9 | `controllers/weather_controller.py` | ⬜ | [controllers](lapisan/controllers/README.md) | [weather-controller](lapisan/controllers/weather-controller.md) (rencana) | belum dimulai |
| 10 | `main.py` | 🟨 | — | [main](lapisan/main.md) | v1.1: `lifespan` + router watchlist aktif; router cuaca & perbandingan menyusul |
| 11 | `tests/` | 🟨 | — | [tests](lapisan/tests.md) (ditulis AI) | 28 tes lulus (13 repository + 11 service watchlist + 4 comparison); tes weather service menunggu service |
| 12 | `models/watchlist_item.py` + `comparison_row.py` | ✅ | [models](lapisan/models/README.md) | [watchlist-item](lapisan/models/watchlist-item.md), [comparison-row](lapisan/models/comparison-row.md) | v1.1: 4 input cacat ditolak, JSON sesuai kontrak, `basedpyright` 0 error |
| 13 | `repositories/watchlist_repository.py` | ✅ | [repositories](lapisan/repositories/README.md) | [watchlist-repository](lapisan/repositories/watchlist-repository.md) | v1.1: SQLite + `init_schema()`, smoke test CRUD lolos, `basedpyright` 0 error |
| 14 | `services/watchlist_service.py` | ✅ | [services](lapisan/services/README.md) | [watchlist-service](lapisan/services/watchlist-service.md) | v1.1: 11 tes lulus, CRUD HTTP 201/409/404/204/404 teruji |
| 15 | `services/comparison_service.py` | 🟨 | [services](lapisan/services/README.md) | [comparison-service](lapisan/services/comparison-service.md) | v1.1: 4 tes lulus; endpoint menunggu `weather_service.py` |
| 16 | `controllers/watchlist_controller.py` | ✅ | [controllers](lapisan/controllers/README.md) | [watchlist-controller](lapisan/controllers/watchlist-controller.md) | v1.1: 201/204/404/409/422 teruji lewat curl |
| 17 | `controllers/comparison_controller.py` | ⬜ | [controllers](lapisan/controllers/README.md) | — | v1.1: menunggu `services/weather_service.py` |

Baris 10 (`main.py`) dan 11 (`tests/`) ikut bertambah isinya untuk CRUD: `lifespan`
untuk membuka/menutup koneksi dan tes repository tanpa jaringan.

## Urutan pengerjaan

Baris 1–11 diselesaikan lebih dulu, baru 12–17. Alasannya bukan formalitas: pola
`service` + `controller` di jalur utama menjadi contoh untuk CRUD. Kalau CRUD dikerjakan
duluan, dua pola ditulis bersamaan dan tidak ada yang bisa dijadikan pembanding.

Rancangan CRUD ada di [`../acuan/requirements-crud.md`](../acuan/requirements-crud.md).

## Konvensi

| Hal | Aturan |
| --- | --- |
| Folder | satu per lapisan, namanya sama dengan folder di `src/weather_search/` |
| Nama catatan | nama modul tanpa `.py`, huruf kecil, tanda hubung: `current_weather.py` -> `current-weather.md` |
| Bukan lapisan | `main.py` dan `tests/` dicatat langsung di `lapisan/` karena tidak punya folder sendiri |
| `README.md` lapisan | ringkasan + tabel status + keputusan bersama; bukan riwayat panjang |
| Nomor | hanya di tabel status di atas, mengikuti urutan panduan |

## Aturan main

| Peran | Tugas |
| --- | --- |
| Pemilik proyek | mengetik kode, menjalankan verifikasi, memahami alasan tiap baris |
| Agent | memandu urutan, menjelaskan konsep, membongkar error (debugging) |

Aturan kepemilikan tetap mengacu ke [`../../AGENTS.md`](../../AGENTS.md).

## Cara memperbarui

Setelah satu berkas **lolos verifikasi**:

1. ubah status di `README.md` lapisan dan di tabel status atas;
2. isi catatan berkasnya: isi final, tabel hasil cek, pelajaran;
3. tambahkan baris di `log-error.md` kalau memang ada error;
4. hapus baris di `keputusan.md` kalau keputusannya sudah diambil.

Jangan menandai ✅ tanpa perintah yang benar-benar dijalankan. Status yang salah
lebih berbahaya daripada status kosong.
