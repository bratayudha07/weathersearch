# Lapisan `repositories/` (v1.1)

Tempat satu-satunya yang berbicara dengan media penyimpanan. Untuk proyek ini media
penyimpanannya SQLite: satu berkas di direktori home pengguna.

Lapisan ini ada karena CRUD daftar pantau butuh data yang bertahan setelah server
dimatikan, dan `clients/` bukan tempatnya — `clients/` adalah pintu ke internet.

## Status

| Berkas | Status | Catatan |
| --- | --- | --- |
| `watchlist_repository.py` | ✅ | [watchlist-repository](watchlist-repository.md) — lolos `ruff`, `basedpyright` 0 error, smoke test CRUD |

Rancangan kolom, indeks unik, dan aturan perilaku ada di
[`../../../acuan/requirements-crud.md`](../../../acuan/requirements-crud.md) §3 dan §6.

## Aturan lapisan

Batas lapisan dan larangan impor ada di [`../../../../AGENTS.md`](../../../../AGENTS.md);
jangan diulang di sini. Yang khusus untuk lapisan ini:

- Satu class per tabel. Saat ini hanya `WatchlistRepository`.
- Bentuk penyimpanan tidak boleh bocor ke service: service memanggil method, bukan
  menulis query.
- Repository mengembalikan model Pydantic, bukan `sqlite3.Row` mentah. Service tidak
  perlu tahu bentuk baris.
- `init_schema()` idempoten — dijalankan setiap start, aman diulang.
- Koneksi dibuka sekali saat start dan ditutup saat shutdown (`lifespan` di `main.py`),
  bukan dibuka-tutup per request.
- Path database bisa diganti lewat `WEATHER_SEARCH_DB`, supaya tes tidak menyentuh
  database asli.

## Kenapa bukan di `clients/`

`clients/` punya satu tanggung jawab: HTTP ke Open-Meteo. Menaruh SQL di sana membuat
satu folder punya dua alasan untuk berubah — API berubah, atau skema berubah. Selain
itu, `httpx` dan `sqlite3` akan bercampur dalam satu modul yang sama.
