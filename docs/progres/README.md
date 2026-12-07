# Catatan Progres Backend

Indeks catatan belajar. Panduan langkahnya tetap di
[`../panduan/backend.md`](../panduan/backend.md). Catatan dipecah **per lapisan**,
supaya satu bagian bisa dibaca sendiri tanpa menggulir semuanya.

**Terakhir diperbarui:** 7 Desember 2026
**Posisi sekarang:** seluruh jalur backend selesai dan teruji, termasuk
`comparison_controller.py` dan 39 tes otomatis. Deploy Vercel sudah live di
<https://weathersearch-phi.vercel.app/> dan screenshot pembuktian OOP/CRUD sudah
dibuat; rewrite halaman dokumentasi masih menunggu deploy berikutnya. Frontend
bukan bagian dari catatan ini.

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
| 0 | `/docs` Uvicorn | ✅ | — | — | `TestClient`: `/docs` 200; OpenAPI memuat `/api/watchlist`, `/api/watchlist/{item_id}`, `/api/weather` |
| 1 | `models/location.py` | ✅ | [models](lapisan/models/README.md) | [location](lapisan/models/location.md) | JSON benar, data cacat ditolak, `ruff` bersih |
| 2 | `models/current_weather.py` | ✅ | [models](lapisan/models/README.md) | [current-weather](lapisan/models/current-weather.md) | 4 cek lolos: fields, JSON, `int_parsing`, `ruff` |
| 3 | `models/daily_weather.py` | ✅ | [models](lapisan/models/README.md) | [daily-weather](lapisan/models/daily-weather.md) | 6 field, `date` = `datetime.date`, tanggal mustahil ditolak |
| 4 | `models/weather_report.py` | ✅ | [models](lapisan/models/README.md) | [weather-report](lapisan/models/weather-report.md) | 7 lolos, 1/6/8 ditolak, error di `daily_history.2.weather_code` |
| 5 | `models/__init__.py` | ✅ | [models](lapisan/models/README.md) | [init](lapisan/models/init.md) | `__all__` 9 nama, `ruff` bersih |
| 6 | `clients/weather_api_client.py` | ✅ | [clients](lapisan/clients/README.md) | [weather-api-client](lapisan/clients/weather-api-client.md) | 3 method diuji ke API asli; kota tidak ada = 200 tanpa `results`; `basedpyright` 0 warning |
| 7 | `exceptions.py` | ✅ | — | — | empat class terimpor, nama sesuai `AGENTS.md` aturan 5 |
| 8 | `services/weather_service.py` | ✅ | [services](lapisan/services/README.md) | [weather-service](lapisan/services/weather-service.md) | 7 Des 2026: Bandung -> 7 hari, `zzzzz` -> `LocationNotFoundError`, `ruff` bersih, `basedpyright` 0 error |
| 9 | `controllers/weather_controller.py` | ✅ | [controllers](lapisan/controllers/README.md) | [weather-controller](lapisan/controllers/weather-controller.md) | HTTP 200/404/422 lewat `TestClient`; `basedpyright` 0 error |
| 10 | `main.py` | ✅ | — | [main](lapisan/main.md) | `lifespan` + tiga router aktif; `/docs` 200; OpenAPI memuat 4 path |
| 11 | `tests/` | ✅ | — | [tests](lapisan/tests.md) (ditulis AI) | 39 tes lulus (13 repository + 11 watchlist + 4 comparison service + 5 weather service + 4 weather controller + 2 comparison controller) |
| 12 | `models/watchlist_item.py` + `comparison_row.py` | ✅ | [models](lapisan/models/README.md) | [watchlist-item](lapisan/models/watchlist-item.md), [comparison-row](lapisan/models/comparison-row.md) | v1.1: 4 input cacat ditolak, JSON sesuai kontrak, `basedpyright` 0 error |
| 13 | `repositories/watchlist_repository.py` | ✅ | [repositories](lapisan/repositories/README.md) | [watchlist-repository](lapisan/repositories/watchlist-repository.md) | v1.1: SQLite + `init_schema()`, smoke test CRUD lolos, `basedpyright` 0 error |
| 14 | `services/watchlist_service.py` | ✅ | [services](lapisan/services/README.md) | [watchlist-service](lapisan/services/watchlist-service.md) | v1.1: 11 tes lulus, CRUD HTTP 201/409/404/204/404 teruji |
| 15 | `services/comparison_service.py` | ✅ | [services](lapisan/services/README.md) | [comparison-service](lapisan/services/comparison-service.md) | v1.1: 4 tes lulus; endpoint `/api/comparison` terhubung |
| 16 | `controllers/watchlist_controller.py` | ✅ | [controllers](lapisan/controllers/README.md) | [watchlist-controller](lapisan/controllers/watchlist-controller.md) | v1.1: 201/204/404/409/422 teruji lewat curl |
| 17 | `controllers/comparison_controller.py` | ✅ | [controllers](lapisan/controllers/README.md) | [comparison-controller](lapisan/controllers/comparison-controller.md) | v1.1: selalu `200`, kegagalan per baris; 2 tes lulus |

Baris 10 (`main.py`) memuat tiga router: daftar pantau, cuaca, dan perbandingan.
Baris 11 (`tests/`) kini memuat tes service cuaca serta tes kedua controller HTTP;
tidak ada tes yang memanggil jaringan atau database asli.

### Deploy & pembuktian presentasi

Berkas ini tidak mengubah logika backend; ia hanya menyiapkan cara menjalankannya di
Vercel dan membuktikan implementasi ke dosen.

| # | Berkas | Status | Bukti |
| --- | --- | --- | --- |
| D1 | `backend/vercel_entrypoint.py` | ✅ | `ruff`/`basedpyright` bersih; `TestClient` lewat entrypoint: `/docs` 200, CRUD 201/200, 4 path OpenAPI |
| D2 | `backend/requirements.txt` | ✅ | hasil `uv export` tanpa dev/uvicorn; 16 baris paket runtime |
| D3 | `backend/.python-version` | ✅ | 3.12; `uv sync` + 39 tes lulus di Python 3.12.16 |
| D4 | `vercel.json` + `.vercelignore` | ✅ | deploy live <https://weathersearch-phi.vercel.app/>: `/` 200, cuaca 200/404/422, CRUD 201/200/204/404; item uji dihapus |
| D5 | `docs/aset/pembuktian-oop-crud/` (11 PNG) | ✅ | dibuat `scripts/buat-screenshot-carbon.py` dari kode repo; peta gambar ada di [`../panduan/pembuktian-oop-crud.md`](../panduan/pembuktian-oop-crud.md) |
| D6 | rewrite `/docs`, `/redoc`, `/openapi.json` | 🟨 | ditambahkan setelah deploy pertama; menunggu `vercel --prod` berikutnya |

Status D4 ✅ karena deployment benar-benar dibuka dan diuji. Status D6 sengaja 🟨
sampai rewrite dokumentasi ikut ter-deploy. Jangan menandai ✅ berdasarkan pembacaan
`vercel.json` saja.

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
