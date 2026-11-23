# Catatan Progres Backend

Indeks catatan belajar. Panduan langkahnya tetap di
[`../panduan/backend.md`](../panduan/backend.md). Catatan dipecah **per lapisan**,
supaya satu bagian bisa dibaca sendiri tanpa menggulir semuanya.

**Terakhir diperbarui:** 23 November 2026
**Posisi sekarang:** lapisan `models/` selesai (4 dari 4 berkas). Berikutnya
`models/__init__.py`, lalu lapisan `clients/`.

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
    └── controllers/ terjemah HTTP <-> Python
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
| 0 | `/docs` Uvicorn | ⬜ | — | — | belum dicek |
| 1 | `models/location.py` | ✅ | [models](lapisan/models/README.md) | [location](lapisan/models/location.md) | JSON benar, data cacat ditolak, `ruff` bersih |
| 2 | `models/current_weather.py` | ✅ | [models](lapisan/models/README.md) | [current-weather](lapisan/models/current-weather.md) | 4 cek lolos: fields, JSON, `int_parsing`, `ruff` |
| 3 | `models/daily_weather.py` | ✅ | [models](lapisan/models/README.md) | [daily-weather](lapisan/models/daily-weather.md) | 6 field, `date` = `datetime.date`, tanggal mustahil ditolak |
| 4 | `models/weather_report.py` | ✅ | [models](lapisan/models/README.md) | [weather-report](lapisan/models/weather-report.md) | 7 lolos, 1/6/8 ditolak, error di `daily_history.2.weather_code` |
| 5 | `models/__init__.py` | ⬜ | [models](lapisan/models/README.md) | [init](lapisan/models/init.md) (rencana) | masih kosong; opsional |
| 6 | `clients/weather_api_client.py` | ⬜ | [clients](lapisan/clients/README.md) | [weather-api-client](lapisan/clients/weather-api-client.md) (rencana) | butuh `exceptions.py` lebih dulu |
| 7 | `exceptions.py` | ⬜ | — | — | ditulis **sebelum** 6 |
| 8 | `services/weather_service.py` | ⬜ | [services](lapisan/services/README.md) | — | belum dimulai |
| 9 | `controllers/weather_controller.py` | ⬜ | [controllers](lapisan/controllers/README.md) | — | belum dimulai |
| 10 | `main.py` | ⬜ | — | — | masih 3 baris stub |
| 11 | `tests/` | ⬜ | — | — | belum dimulai |

## Konvensi

| Hal | Aturan |
| --- | --- |
| Folder | satu per lapisan, namanya sama dengan folder di `src/weather_search/` |
| Nama catatan | nama modul tanpa `.py`, huruf kecil, tanda hubung: `current_weather.py` -> `current-weather.md` |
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
