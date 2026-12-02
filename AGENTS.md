# AGENTS.md — aturan proyek Weather Search

Berlaku untuk siapa pun (manusia atau agent AI) yang mengubah repo ini.

## Pembagian kepemilikan

- **Logika backend ditulis oleh pemilik proyek.** Jangan membuat endpoint, service,
  client, repository, atau model baru kecuali diminta secara eksplisit. Stub `main.py`
  sengaja kosong. CRUD daftar pantau (versi 1.1) sudah diminta eksplisit, jadi
  berkas-berkasnya boleh dikerjakan.
- Boleh tanpa diminta: memperbaiki typo, merapikan config, memperbarui dokumentasi,
  menambah tes untuk kode yang **sudah ada**.
- Jangan pernah meng-commit otomatis. Jangan menyentuh `.venv/`, `node_modules/`,
  `dist/`, atau file lock secara manual (`uv.lock`, `package-lock.json` hanya berubah
  lewat `uv add` / `npm install`).

## Perintah

```bash
# backend (dari backend/)
uv sync
uv run uvicorn weather_search.main:app --reload
uv run pytest
uv run ruff check . && uv run ruff format .
uv run basedpyright          # pemeriksaan tipe; wajib 0 error

# database lokal daftar pantau (opsional, hanya untuk memeriksa isi)
sqlite3 ~/.local/share/weather-search/weather_search.db '.tables'

# frontend (dari frontend/)
npm run dev
npm run build      # tsc -b && vite build — wajib lulus sebelum dianggap selesai
npm run lint
npx prettier --write .
```

## Batas arsitektur (dari `docs/acuan/requirements.md`)

Arah dependensi hanya ke bawah: `controllers → services → {repositories, clients}`.
`models` dipakai bersama. `repositories` dan `clients` tidak saling memanggil.

| Lapisan | Boleh tahu | Tidak boleh tahu |
| --- | --- | --- |
| `controllers/` | FastAPI, `Depends`, status HTTP | `httpx`, URL Open-Meteo, bentuk JSON mentah, `sqlite3` |
| `services/` | aturan bisnis, model, memanggil client & repository | FastAPI, `HTTPException`, `httpx`, `sqlite3`, SQL |
| `repositories/` | `sqlite3`, SQL, model, path berkas database | FastAPI, `httpx`, URL Open-Meteo |
| `clients/` | `httpx`, URL, timeout | Pydantic model, aturan 7 hari, `sqlite3` |
| `models/` | Pydantic, validasi | jaringan, HTTP, database |

Aturan lain yang wajib dipatuhi:

1. `httpx` **hanya** boleh diimpor di `clients/`. Kalau muncul di `controllers/` atau
   `services/`, itu bug.
2. `sqlite3` **hanya** boleh diimpor di `repositories/`. SQL juga hanya boleh ditulis
   di sana; service meminta data, bukan menulis query.
3. URL eksternal dikumpulkan di satu tempat (NFR-07), tidak disebar.
4. Pemetaan `weather_code → condition` hanya boleh ada di satu modul dan dipakai semua
   lapisan. Jangan menduplikasi tabel kode WMO.
5. Rantai error: client melempar `WeatherAPIError`, service melempar
   `LocationNotFoundError`, controller menerjemahkan ke 502 dan 404. Jangan menelan
   exception diam-diam dan **jangan pernah** mengembalikan data contoh seolah-olah data
   nyata ketika API gagal.
6. `WeatherReport.daily_history` harus tepat 7 item — ditegakkan oleh Pydantic, bukan
   sekadar komentar.
7. Baris perbandingan yang gagal diisi `report: null` + `error`, bukan angka `0`.

## Pemeriksaan tipe (basedpyright)

`uv run basedpyright` wajib **0 error** untuk seluruh `backend/`. Ini bukan gaya
penulisan, melainkan kesepakatan bentuk data: begitu anotasi bohong, editor berhenti
membantu dan bug baru ketahuan setelah data dari API sudah masuk.

Aturan anotasi:

1. Jangan menulis `dict`, `list`, `tuple`, atau `set` polos. Selalu beri isi:
   `dict[str, int]`, `list[WatchlistItem]`, `tuple[object, ...]`.
2. Parameter yang hanya **dibaca** memakai `Mapping[...]` dari `collections.abc`,
   bukan `dict[...]`. Pemanggil tetap boleh mengirim `dict` biasa, dan `TypedDict`
   hanya kompatibel dengan `Mapping`.
3. Nilai kembali JSON memakai `dict[str, Any]`. `Any` di sini disengaja: bentuk JSON
   Open-Meteo tidak dijamin, dan yang memvalidasinya adalah model Pydantic. Karena itu
   `reportExplicitAny` dimatikan di `pyproject.toml`; `reportAny` tetap aktif, jadi
   `Any` yang bocor ke kode bertipe tetap dilaporkan.
4. Di luar batas JSON, jangan pakai `Any`. Kalau nilainya hanya diteruskan ke fungsi
   lain, `object` cukup — misalnya payload mock untuk `json.dumps` cukup
   `dict[str, object]`.
5. Stub tipe `sqlite3` mengembalikan `Any`. Jangan biarkan menyebar: bungkus
   `fetchone()`/`fetchall()` dalam helper yang memakai `cast`, lalu petakan kolom per
   field ke model. Jangan pakai `cast(dict, ...)` ke TypedDict — basedpyright
   melaporkannya sebagai `reportInvalidCast`.
6. `@contextmanager` dianotasi `Generator[T, None, None]`, bukan `Iterator[T]`
   (bentuk `Iterator` sudah deprecated dan dilaporkan `reportDeprecated`).

Anotasi hilang setelah program berjalan. basedpyright **tidak** menggantikan tes:
ia menangkap bentuk yang salah, bukan nilai yang salah.

## Penamaan

| Hal | Aturan |
| --- | --- |
| Distribusi Python | `weather-search` (tanda hubung) |
| Package Python | `weather_search` (garis bawah, PEP 8) |
| Modul | `snake_case`, contoh `weather_controller.py` |
| Class | `PascalCase` |
| Entrypoint | `weather_search.main:app` |
| Lapisan | `controllers/`, `services/`, `repositories/`, `clients/`, `models/` — pertahankan nama ini |
| Komponen React | file `PascalCase.tsx`, nama sama dengan komponennya |
| Hook/util React | `camelCase`, file `useXxx.ts` |

Impor selalu dari modul asalnya, bukan lewat re-export `__init__.py`:
`from weather_search.models.location import Location`.

## Frontend

- Tailwind **v4**, token lewat `@theme` di `src/index.css`. **Jangan** membuat
  `tailwind.config.js`, `postcss.config.js`, atau array `content`.
- Nama token mengikuti namespace Tailwind: `--color-*`, `--spacing-*`, `--font-*`,
  `--shadow-*`. `--space-*` tidak menghasilkan utility apa pun.
- Sumber kebenaran visual: `design-system/weather-search/MASTER.md`. Kalau ada
  `design-system/weather-search/pages/<page>.md`, file itu menang.
- Larangan dari MASTER.md: emoji sebagai ikon (pakai SVG/Lucide/Heroicons), elemen
  klik tanpa `cursor-pointer`, hover tanpa transisi, teks kontras < 4.5:1, state fokus
  tak terlihat, `prefers-reduced-motion` diabaikan.
- HTTP hanya lewat `fetch('/api/...')`. Jangan menulis URL absolut `localhost:8000` di
  kode — proxy Vite yang mengurus tujuan.
- Tipe kontrak `WeatherReport` ditulis manual sekali di `src/`, jangan menyebar bentuk
  objek ad-hoc di banyak komponen.

## Gaya

- Komentar dan dokumentasi berbahasa Indonesia, mengikuti gaya
  `docs/acuan/oop-dan-teknologi.md` (kalimat utuh, bukan singkatan misterius).
- Komentar menjelaskan **alasan**, bukan mengulang kode.
- Frontend: tanpa titik koma, kutip tunggal (lihat `.prettierrc`), format dengan
  Prettier + plugin Tailwind.
- Backend: `ruff` wajib bersih, line-length 100.
- Dokumentasi baru mengikuti aturan penempatan di [`docs/README.md`](docs/README.md):
  panduan per sisi di `docs/panduan/`, bahan acuan di `docs/acuan/`, berkas biner di
  `docs/aset/`. Nama berkas huruf kecil dengan tanda hubung.

## Catatan progres

Kemajuan dan pelajaran dicatat di `docs/progres/`, terpisah dari panduan langkah:

| Berkas | Isi |
| --- | --- |
| `README.md` | indeks + status keseluruhan — satu-satunya tempat status global |
| `<lapisan>/README.md` | ringkasan satu lapisan: tanggung jawab, aturan, status, tautan |
| `<lapisan>/<berkas>.md` | satu catatan per berkas kerja; nama modul tanpa `.py`, huruf kecil, tanda hubung |
| `konsep.md` | istilah & perilaku library yang berulang, ditulis sekali |
| `log-error.md` | error nyata: gejala → sebab → perbaikan; hanya bertambah |
| `keputusan.md` | hal yang sengaja ditunda + kapan harus diputuskan |

Aturan:

1. Status ✅ hanya boleh kalau ada perintah yang benar-benar dijalankan dan lolos.
   Status berdasarkan ingatan lebih berbahaya daripada status kosong.
2. Catatan `<lapisan>/<berkas>.md` dibuat saat berkas kerjanya **mulai** dikerjakan. Boleh
   disiapkan lebih awal sebagai catatan rencana, asalkan statusnya tetap ⬜ dan
   isinya bukan kerangka kosong — jangan membuat belasan berkas tanpa isi.
3. Jangan menduplikasi isi `AGENTS.md` (batas lapisan, penamaan) di catatan; tautkan.
4. Siapa pun yang mendampingi (agent) memperbarui catatan ini setiap satu berkas
   lolos verifikasi: status, bukti, dan pelajaran baru.

## Sebelum menyatakan selesai

1. `uv run ruff check .` bersih, `uv run basedpyright` 0 error, dan `uv run pytest`
   lulus untuk tes yang ada.
2. `npm run build` sukses (type-check ikut jalan di dalamnya).
3. Kalau menyentuh `vite.config.ts` atau `src/index.css`, cek cepat dengan
   `curl "http://localhost:5173/api/weather?city=Bandung"` — balasan JSON dari FastAPI
   membuktikan proxy masih hidup.
4. Kalau mengubah dependency, sebutkan perintah `uv add`/`npm install` yang dijalankan
   agar lockfile ikut ter-commit.
5. `docs/progres/README.md`, `README.md` lapisan terkait, dan catatan berkasnya sudah
   diperbarui: status, bukti verifikasi, dan pelajaran baru.
