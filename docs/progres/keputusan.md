# Keputusan

Hal yang sengaja belum diputuskan, supaya tidak dikira terlupa. Hapus barisnya
setelah keputusan diambil, dan pindahkan alasannya ke catatan langkah terkait.

## Ditunda

| Hal | Pilihan yang terbuka | Kapan diputuskan |
| --- | --- | --- |
| letak pemetaan `weather_code → condition` | satu modul khusus vs fungsi di model | saat masuk `clients/`/`services/`; `AGENTS.md` aturan 4 melarang duplikasi |
| `get_info()` di tiap model | tambah vs lewati | hanya kalau ada pemakai (REQUIREMENTS menyebut "jika diperlukan") |
| batasan `Field(...)` | mis. nama tidak boleh kosong | setelah semua model berjalan |
| penutupan `httpx.Client` | dibiarkan terbuka vs ditutup lewat `lifespan` FastAPI | saat `main.py` dirakit (langkah 10); untuk sekarang diterima terbuka |
| optimasi perbandingan | satu request multi-koordinat vs satu request per kota | hanya kalau tabel terasa lambat; bentuk respons per baris sudah tetap |

## Sudah diputuskan

| Keputusan | Alasan |
| --- | --- |
| nama field mengikuti kontrak JSON (`name`, bukan `nama`) | dipakai Open-Meteo dan frontend; mengganti nama = `undefined` di UI |
| `weather_code: int` | tabel pemetaan `{61: "Hujan"}` butuh kunci angka; `str` → `KeyError` atau teks salah tanpa error |
| `latitude`/`longitude`: `float` | dikirim ke API sebagai angka, dipakai berhitung |
| `models/__init__.py` berisi re-export 4 model + `__all__` | memudahkan REPL dan autocomplete; kode aplikasi tetap impor dari modul asal (`AGENTS.md`) |
| tanpa `__init__` tulisan sendiri | `BaseModel` sudah menyediakan, plus validasi |
| `date: dt.date` (bukan `str`) | tanggal mustahil tertolak, selisih hari bisa dihitung; JSON tetap ISO |
| `daily_history` sebagai nama field | kontrak `AGENTS.md` aturan 5 dan `requirements.md` §8.6 |
| CRUD memakai entitas `watchlist_item` | tabel perbandingan hanya `Read`; CRUD butuh entitas yang bisa dibuat dan dihapus. Daftar pantau juga jadi sumber isi tabel, bukan tempelan |
| penyimpanan SQLite lewat `sqlite3` bawaan | data bertahan setelah restart, tanpa dependency baru sehingga `uv.lock` tidak berubah |
| berkas database di `~/.local/share/weather-search/` | permintaan pemilik proyek: data lokal per pengguna sistem operasi; bisa dialihkan lewat `WEATHER_SEARCH_DB` untuk tes |
| lapisan baru `repositories/` | `clients/` adalah pintu internet; menyelipkan SQL di sana melanggar satu tanggung jawab per lapisan |
| repository mengembalikan model Pydantic | service tidak perlu memetakan baris SQL; SQL tetap terkunci di satu lapisan |
| `GET /api/comparison` selalu `200` | satu kota salah tidak boleh mengosongkan tabel; kegagalan dilaporkan per baris |
| batas 5 kota | 3 request Open-Meteo per kota; 5 kota = 15 request per muat tabel |
| tanpa autentikasi | aplikasi berjalan lokal; pemisahan pengguna diserahkan ke sistem operasi, bukan ke kode |
| halaman ketiga di `weathertrack.drawio`, bukan mengubah dua halaman lama | diagram Backend/Frontend sudah dipakai di laporan; menambah halaman tidak berisiko merusak yang sudah jadi, dan versi 1.0 tetap bisa ditunjukkan terpisah |
| panah komposisi memakai `mermaidDiamond` terisi | mermaid menulis `*--`, dan berlian kosong akan terbaca sebagai aggregation; `sketch=1` membuat berlian tergambar sebagai garis-garis, jadi hanya panah komposisi yang memakai garis halus |
