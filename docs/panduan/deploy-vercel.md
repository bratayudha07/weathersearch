# Deploy ke Vercel

Panduan ini men-deploy **frontend Vite dan backend FastAPI dalam satu project
Vercel**, memakai [Vercel Services](https://vercel.com/docs/services). Satu domain,
satu deployment, tanpa CORS: frontend memanggil `/api/...` dan Vercel meneruskannya
ke service backend.

## Berkas yang disiapkan

| Berkas | Fungsi |
| --- | --- |
| `vercel.json` | Mendefinisikan dua service (`frontend`, `backend`) dan aturan rewrite `/api/*` |
| `backend/vercel_entrypoint.py` | Entrypoint FastAPI untuk Vercel; mengarahkan SQLite ke `/tmp` sebelum app diimpor |
| `backend/requirements.txt` | Dependensi runtime yang dipasang Vercel (hasil `uv export`, tanpa dev dan tanpa uvicorn) |
| `backend/.python-version` | Pin Python 3.12 — versi yang didukung Vercel (3.12/3.13/3.14) |
| `.vercelignore` | Mengecualikan `.venv`, `node_modules`, tes, dan dokumentasi dari unggahan |

`frontend/package-lock.json` dipakai untuk dependency Node. `backend/uv.lock` tetap
menjadi sumber kebenaran versi di mesin lokal; `requirements.txt` hanya salinan
runtime untuk Vercel.

### Kalau dependency backend berubah

Jalankan ulang dari `backend/` supaya `requirements.txt` tidak tertinggal:

```bash
uv add <paket>        # atau uv remove <paket>
uv export --format requirements-txt --no-hashes --no-dev --no-emit-project \
  --prune uvicorn --output-file requirements.txt
```

`--no-dev` mencegah `basedpyright`, `pytest`, dan `ruff` ikut terpasang di Vercel.
`--prune uvicorn` membuang server lokal; Vercel menjalankan ASGI app dengan
handler-nya sendiri, jadi `uvicorn` tidak dibutuhkan di sana.

## Cara deploy

### Lewat dashboard (paling mudah)

1. Push repo ke GitHub.
2. Buka <https://vercel.com/new>, pilih repo `weathertrack`.
3. Biarkan **Root Directory** di akar repo. Jangan pilih `frontend/` atau `backend/` —
   keduanya sudah diatur `vercel.json`.
4. Klik **Deploy**. Vercel membaca `vercel.json`, membangun frontend dan backend
   secara terpisah, lalu menyatukannya di satu domain.
5. Buka domain hasil deploy. Frontend muncul di `/`, API di `/api/...`.

### Lewat CLI

```bash
npm install -g vercel
vercel login
vercel          # preview
vercel --prod   # produksi
```

## Hasil deploy

Deployment 7 Desember 2026: <https://weathersearch-phi.vercel.app/>

Yang sudah diverifikasi langsung ke domain tersebut:

| Cek | Hasil |
| --- | --- |
| `GET /` | `200`, halaman Vite termuat |
| `GET /api/weather?city=Bandung` | `200`, laporan lengkap |
| `GET /api/weather?city=zzzzz` | `404` |
| `GET /api/weather?city=a` | `422` |
| `GET /api/watchlist` | `200`, `[]` |
| `POST /api/watchlist` (`Bogor`) | `201` |
| `PATCH /api/watchlist/1` | `200`, label berubah |
| `DELETE /api/watchlist/1` | `204`, lalu `404` saat diulang |
| `GET /api/comparison` | `200`; setelah `Bandung` ditambahkan, berisi 1 baris lengkap |
| `DELETE` item uji | daftar pantau kembali kosong |

Item uji sudah dihapus kembali, jadi daftar pantau di deployment itu kosong saat
dicek. `GET /docs` perlu rewrite tersendiri karena hanya `/api/*` yang diarahkan ke
backend; `vercel.json` sudah memuat rewrite `/docs`, `/redoc`, dan `/openapi.json`.
Jalankan `vercel --prod` lagi setelah menarik perubahan ini.

## Yang perlu dicek setelah deploy

```bash
# Ganti dengan domain hasil deploy
curl -s "https://<domain>.vercel.app/api/weather?city=Bandung" | head -c 300
curl -s -o /dev/null -w "%{http_code}\n" "https://<domain>.vercel.app/api/comparison"
curl -s -o /dev/null -w "%{http_code}\n" "https://<domain>.vercel.app/docs"
```

| Cek | Harapan |
| --- | --- |
| `GET /` | halaman Weather Search tampil |
| `GET /api/weather?city=Bandung` | `200`, laporan 7 hari |
| `GET /api/weather?city=zzzzz` | `404` |
| `GET /api/weather?city=a` | `422` |
| `GET /api/comparison` | `200`, `{"items": [...]}` |
| `GET /docs` | dokumentasi FastAPI terbuka |

## Catatan penting: SQLite di Vercel

Vercel hanya mengizinkan penulisan di `/tmp`, dan `/tmp` **tidak permanen**. Artinya:

- daftar pantau bisa kembali kosong setelah function *cold start* atau pindah instance;
- data tidak dibagi antar-instance;
- untuk presentasi ini cukup: tambah kota lagi kalau tabel kosong.

`backend/vercel_entrypoint.py` sudah mengatur:

```python
os.environ.setdefault("WEATHER_SEARCH_DB", "/tmp/weather_search.db")
```

Kalau nanti butuh data permanen, pilih salah satu:

| Pilihan | Kapan dipakai |
| --- | --- |
| Database eksternal (Postgres/Turso) | CRUD harus benar-benar bertahan |
| Backend di host dengan disk tetap (Render/Railway/Fly.io) | Ingin tetap SQLite |
| Frontend Vercel + backend terpisah | Ingin memisahkan deployment |

Untuk mengubah path database tanpa mengedit kode, set environment variable
`WEATHER_SEARCH_DB` di dashboard Vercel. Nilai dari dashboard menang karena kode
memakai `setdefault`.

## Kalau gagal

| Gejala | Sebab yang paling sering | Perbaikan |
| --- | --- | --- |
| Build frontend gagal | versi Node terlalu tua untuk Vite | set Node.js 22.x di Project Settings → General |
| `/api/...` balas `404` | rewrite tidak terbaca | pastikan `vercel.json` ada di root repo dan service bernama `backend` |
| `/docs` balas `404` | hanya `/api/*` yang diarahkan ke backend | pastikan rewrite `/docs`, `/redoc`, dan `/openapi.json` ada di `vercel.json` |
| Function error `ModuleNotFoundError: weather_search` | `src/` tidak ikut ter-bundle | pastikan `backend/vercel_entrypoint.py` ada dan `entrypoint` di `vercel.json` menunjuk `vercel_entrypoint:app` |
| CRUD error `unable to open database file` | path database tidak writable | pastikan `WEATHER_SEARCH_DB` menunjuk `/tmp/...` |
| Cuaca gagal `502` | Open-Meteo tidak dapat dihubungi | coba lagi; Vercel butuh akses internet keluar |

## Menguji tanpa deploy

Cara lama tetap berlaku dan lebih cepat untuk coding harian:

```bash
# Terminal 1
cd backend && uv run uvicorn weather_search.main:app --reload

# Terminal 2
cd frontend && npm run dev
```

`vercel dev` juga bisa dipakai kalau ingin meniru routing Services, tetapi butuh
Vercel CLI dan login.
