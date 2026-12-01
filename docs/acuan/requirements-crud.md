# CRUD Tambahan — Daftar Pantau dan Perbandingan Cuaca

**Versi:** 1.1 (tambahan atas `requirements.md` versi 1.0)
**Status:** Disetujui pemilik proyek, belum diimplementasi
**Alasan keberadaan:** tuntutan akademik setelah presentasi — proyek minimal harus
memuat konsep CRUD. Versi 1.0 sengaja tidak dihapus supaya riwayat keputusan tetap
terlihat.

## 1. Mengapa terpisah dari `requirements.md`

`requirements.md` §3.2 menaruh dua butir di luar ruang lingkup versi awal: *database
lokal* dan *perbandingan cuaca beberapa kota sekaligus*. Dokumen ini memindahkan
keduanya masuk ruang lingkup dengan bentuk yang dibatasi, dan `requirements.md` hanya
menyimpan catatan revisi beserta tautan ke sini. Tujuannya satu: tidak ada dua dokumen
yang saling bertentangan tentang apa yang boleh dikerjakan.

## 2. Ruang lingkup tambahan

### 2.1 Fitur yang masuk

- Menyimpan daftar kota pantau (*watchlist*) secara lokal di mesin pengguna.
- Membaca, mengubah, dan menghapus isi daftar tersebut.
- Menyajikan perbandingan cuaca seluruh kota dalam daftar sebagai satu tabel.

### 2.2 Tetap di luar ruang lingkup

- Akun, login, dan pengelolaan pengguna. Daftar pantau tidak punya pemilik di tingkat
  aplikasi; pemisahan antar pengguna terjadi di tingkat sistem operasi (berkas database
  ada di direktori home masing-masing).
- Sinkronisasi antar perangkat atau antar pengguna.
- Riwayat pencarian sebagai log. Daftar pantau **bukan** catatan apa yang pernah
  dicari; isinya hanya kota yang sengaja disimpan.
- Prakiraan cuaca untuk hari-hari mendatang.
- Berbagi daftar lewat tautan.

## 3. Entitas

Satu tabel, satu class model.

```sql
CREATE TABLE IF NOT EXISTS watchlist_item (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    city       TEXT    NOT NULL,
    label      TEXT,
    position   INTEGER NOT NULL,
    created_at TEXT    NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_watchlist_item_city
    ON watchlist_item (city COLLATE NOCASE);
```

Alasan tiap kolom:

| Kolom | Alasan |
| --- | --- |
| `id` | pengenal stabil untuk URL `PATCH`/`DELETE`; nama kota bisa berubah |
| `city` | teks yang diketik pengguna, divalidasi lewat geocoding saat dibuat |
| `label` | nama tampilan pilihan, mis. "Kota asal"; `NULL` berarti pakai `city` |
| `position` | urutan baris tabel; tanpa ini urutan bergantung `id` dan tidak bisa diubah |
| `created_at` | ISO-8601 UTC berbentuk teks — SQLite tidak punya tipe tanggal |

Indeks unik `COLLATE NOCASE` membuat `bandung` dan `Bandung` dianggap sama, sehingga
tidak ada dua baris untuk satu kota.

## 4. Endpoint

| Operasi | Method & path | Sukses | Gagal |
| --- | --- | --- | --- |
| Create | `POST /api/watchlist` | 201 + item | 409 kota sudah ada, 422 body salah, 404 kota tidak ditemukan di geocoding, 502 API gagal |
| Read | `GET /api/watchlist` | 200 + daftar | — |
| Update | `PATCH /api/watchlist/{item_id}` | 200 + item | 404 id tidak ada, 409 kota bentrok, 422 body salah |
| Delete | `DELETE /api/watchlist/{item_id}` | 204 tanpa body | 404 id tidak ada |
| Read (tabel) | `GET /api/comparison` | 200 + baris tabel | — |

Catatan penting soal `GET /api/comparison`: **selalu 200**, termasuk ketika sebagian
atau seluruh kota gagal diambil. Kegagalan per kota dilaporkan di barisnya sendiri,
bukan dengan menggagalkan seluruh respons. Alasannya, satu kota yang salah ketik tidak
boleh mengosongkan tabel yang sudah berisi empat kota benar.

## 5. Bentuk data

### 5.1 `WatchlistItem`

```json
{ "id": 1, "city": "Bandung", "label": "Kota asal", "position": 0,
  "created_at": "2026-11-29T03:12:44Z" }
```

### 5.2 Body `POST` dan `PATCH`

```json
{ "city": "Bandung", "label": null }
```

`PATCH` menerima sebagian field saja; field yang tidak dikirim tidak diubah. Ini alasan
`PATCH` dipakai, bukan `PUT`.

### 5.3 `GET /api/comparison`

```json
{ "items": [
  { "city": "Bandung", "label": "Kota asal",
    "report": { "location": {}, "current_weather": {}, "daily_history": [] },
    "error": null },
  { "city": "Kota Ngawur", "label": null,
    "report": null,
    "error": "Kota tidak ditemukan." }
] }
```

`report` memakai `WeatherReport` yang sudah ada, tanpa field baru. Dengan begitu
frontend memakai tipe `WeatherReport` yang sama untuk kartu tunggal maupun tabel.
`report` dan `error` tidak boleh terisi bersamaan, dan salah satunya wajib terisi.

## 6. Aturan perilaku

1. **Batas jumlah kota: 5.** Setiap kota memakan tiga permintaan ke Open-Meteo
   (geocoding, forecast, archive). Lima kota berarti 15 permintaan per pemuatan tabel.
   `POST` ke-6 ditolak `409` dengan pesan yang menyebut batasnya.
2. **Validasi kota saat `POST`.** Nama kota diperiksa lewat geocoding memakai
   `WeatherAPIClient` yang sudah ada. Jangan membuat client kedua. Nama yang tidak
   ditemukan ditolak `404`; yang ditemukan disimpan apa adanya (bukan nama hasil
   geocoding) supaya pengguna melihat tulisannya sendiri.
3. **Tanpa data contoh.** Baris yang gagal berisi `report: null` dan `error` berisi
   pesan. Tidak boleh diisi suhu `0` atau kondisi "Cerah" sebagai pengganti.
4. **Tanpa autentikasi.** Tidak ada header, token, atau sesi. Pemisahan pengguna
   diserahkan ke sistem operasi. Aplikasi dijalankan di mesin pengguna dan **tidak
   direncanakan untuk dideploy ke server**, jadi tidak ada kebutuhan multi-pengguna di
   tingkat kode.
5. **Urutan baris** ditentukan `position` lalu `id`. `PATCH` boleh mengubah `position`.

## 7. Penyimpanan

- SQLite lewat modul `sqlite3` bawaan Python. **Tidak ada dependency baru**, jadi
  `uv.lock` tidak berubah dan tidak perlu `uv add`.
- Lokasi berkas: `~/.local/share/weather-search/weather_search.db`
  (mengikuti konvensi XDG, satu berkas per pengguna sistem operasi).
- Bisa dialihkan lewat variabel lingkungan `WEATHER_SEARCH_DB`, dipakai tes supaya
  tidak menyentuh database asli.
- Skema dibuat saat aplikasi mulai lewat `CREATE TABLE IF NOT EXISTS`, jadi tidak ada
  langkah migrasi manual.
- Tidak ada ORM. SQL ditulis tangan dan hanya hidup di lapisan `repositories/`.

## 8. Lapisan baru

CRUD menambah satu lapisan: `repositories/`.

```text
controllers → services → repositories   (baca/tulis SQLite)
                       → clients        (HTTP ke Open-Meteo)
```

Aturan lapisannya dicatat di `AGENTS.md`, bukan diulang di sini. Ringkasnya:
`sqlite3` hanya boleh diimpor di `repositories/`, dan repository tidak boleh tahu
FastAPI maupun `httpx`.

## 9. Kriteria penerimaan

1. `POST` menambah kota; kota duplikat (beda huruf besar/kecil) ditolak `409`.
2. `GET /api/watchlist` mengembalikan semua kota terurut `position`, `id`.
3. `PATCH` mengubah `label`, `city`, atau `position`; id tidak dikenal `404`.
4. `DELETE` menghapus; id tidak dikenal `404`, termasuk saat dihapus dua kali.
5. `GET /api/comparison` menghasilkan satu baris per kota pantau.
6. Satu kota gagal tidak menggagalkan baris lain dan tidak mengubah status respons.
7. Data tetap ada setelah backend dijalankan ulang.
8. Tes berjalan tanpa jaringan: repository memakai direktori sementara, service memakai
   client palsu.
9. `uv run ruff check .` bersih dan `uv run pytest` lulus.

## 10. Yang sengaja tidak dibuat

- Tabel kedua untuk "grup perbandingan". Satu tabel sudah memenuhi empat operasi CRUD;
  grup menambah relasi dan `cascade delete` tanpa menambah nilai akademik.
- Kolom `updated_at`. Belum ada yang membacanya.
- Migrasi berversi (Alembic). Satu tabel, satu skema; `IF NOT EXISTS` cukup.
