# Weather Search

Aplikasi web untuk mencari kondisi cuaca sebuah kota: cuaca saat ini plus ringkasan
harian tujuh hari terakhir. Data dari [Open-Meteo](https://open-meteo.com/), dengan
SQLite lokal untuk daftar pantau.

- **Backend** — Python + FastAPI, dikelola dengan [uv](https://docs.astral.sh/uv/)
- **Frontend** — React + TypeScript + Vite + Tailwind CSS, dikelola dengan npm
- **Deploy** — satu project Vercel: Vite di `/`, FastAPI di `/api/*`

> **Status:** selesai. CRUD daftar pantau, perbandingan cuaca, dan 39 tes backend sudah
> berjalan. Demo: <https://weathersearch-phi.vercel.app/>. Cara deploy ada di
> [`docs/panduan/deploy-vercel.md`](docs/panduan/deploy-vercel.md).

## Prasyarat

| Tool | Versi di mesin ini | Minimum |
| --- | --- | --- |
| uv | 0.13.8 | 0.12 (butuh build system `uv_build`) |
| Node.js | 26.13.1 | 20.19 atau 22.12 (syarat Vite) |
| npm | 11.20.0 | 10 |
| Python | 3.12.16 (dikelola uv) | 3.12 |

## Menjalankan

Dua terminal, dua proses.

**Terminal 1 — backend**

```bash
cd backend
uv sync                                  # sekali saja / setelah dependency berubah
uv run uvicorn weather_search.main:app --reload
```

- API: <http://127.0.0.1:8000>
- Dokumentasi interaktif: <http://127.0.0.1:8000/docs>

**Terminal 2 — frontend**

```bash
cd frontend
npm install                              # sekali saja
npm run dev
```

- Aplikasi: <http://localhost:5173>
- Permintaan ke `/api/...` diteruskan Vite ke `http://127.0.0.1:8000` (lihat proxy di
  `frontend/vite.config.ts`), jadi **tidak perlu** konfigurasi CORS saat dev.

## Struktur

```text
weathertrack/
├── backend/                     distribusi: weather-search
│   ├── pyproject.toml           dependency + config ruff/pytest
│   ├── uv.lock                  versi terkunci, di-commit
│   ├── .python-version          pin 3.12 (didukung Vercel)
│   ├── requirements.txt         dependency runtime untuk Vercel (hasil uv export)
│   ├── vercel_entrypoint.py     entrypoint Vercel + SQLite di /tmp
│   ├── src/weather_search/      package induk
│   │   ├── main.py              ← merakit router + lifespan
│   │   ├── exceptions.py        ← error aplikasi
│   │   ├── weather_codes.py     ← pemetaan kode WMO
│   │   ├── controllers/         ← lapisan Controller (APIRouter)
│   │   ├── services/            ← lapisan Service (aturan bisnis)
│   │   ├── repositories/        ← SQLite (daftar pantau)
│   │   ├── clients/             ← lapisan API Client (httpx → Open-Meteo)
│   │   └── models/              ← lapisan Models (Pydantic)
│   └── tests/
├── frontend/
│   ├── AGENTS.md                ← kontrak kerja frontend (peta berkas, arah impor)
│   ├── src/App.tsx              ← halaman utama
│   ├── src/index.css            ← @theme: design token dari MASTER.md
│   ├── src/components/          ← WeatherApp, ComparisonApp, dll.
│   └── vite.config.ts           ← plugin Tailwind + proxy /api
├── design-system/weather-search/MASTER.md
├── docs/
│   ├── README.md                ← indeks + aturan penempatan
│   ├── panduan/                 ← backend, frontend, deploy, pembuktian
│   ├── acuan/                   ← requirements, oop-dan-teknologi, setup
│   ├── aset/                    ← diagram draw.io, PNG, PDF/PPTX
│   └── progres/                 ← catatan kemajuan + pelajaran
├── scripts/                     ← cek-tahap + pembuat screenshot carbon
├── vercel.json                  ← dua service: frontend + backend
└── AGENTS.md                    ← aturan kerja untuk agent/kolaborator
```

## Perintah harian

```bash
# backend — selalu dari folder backend/
uv add <paket>              # tambah dependency produksi
uv add --dev <paket>        # tambah dependency dev
uv run pytest               # jalankan tes
uv run ruff check .         # lint
uv run ruff format .        # format
uv run basedpyright         # cek tipe — wajib 0 error
uv lock --upgrade-package <paket>

# frontend — selalu dari folder frontend/
npm run dev                 # dev server :5173
npm run build               # type-check + build produksi ke dist/
npm run preview             # cek hasil build
npm run lint                # oxlint
npx prettier --write .      # format
```

## Design token

Warna, spacing, dan shadow diambil dari `design-system/weather-search/MASTER.md` dan
didefinisikan di `frontend/src/index.css` lewat `@theme` (Tailwind v4). Pakai sebagai
utility biasa:

```tsx
<div className="bg-card text-card-foreground border border-border rounded-lg p-lg shadow-md">
  <h1 className="text-primary text-3xl font-semibold">Bandung</h1>
  <p className="text-muted-foreground mt-sm text-sm">Mendung · 27.4 °C</p>
</div>
```

## Dokumen

| Dokumen | Isi |
| --- | --- |
| [`docs/README.md`](docs/README.md) | Indeks seluruh dokumentasi + aturan penempatan berkas baru |
| [`AGENTS.md`](AGENTS.md) | Aturan kerja proyek untuk agent/kolaborator: lapisan, penamaan, larangan |
| [`frontend/AGENTS.md`](frontend/AGENTS.md) | **Kontrak kerja frontend.** Peta berkas, arah impor, kontrak data, definisi selesai — serahkan berkas ini kalau orang/AI lain mengerjakan frontend |
| [`docs/panduan/backend.md`](docs/panduan/backend.md) | **Mulai di sini.** Panduan bertahap membangun backend untuk pemula |
| [`docs/panduan/frontend.md`](docs/panduan/frontend.md) | Panduan bertahap membangun frontend React + Tailwind, termasuk diagram hubungan berkas (mermaid) |
| [`docs/panduan/deploy-vercel.md`](docs/panduan/deploy-vercel.md) | Deploy frontend + backend ke satu project Vercel |
| [`docs/panduan/pembuktian-oop-crud.md`](docs/panduan/pembuktian-oop-crud.md) | Screenshot carbon-now-cli untuk pembuktian OOP dan CRUD |
| [`docs/acuan/requirements.md`](docs/acuan/requirements.md) | Persyaratan fungsional/nonfungsional, rancangan sistem |
| [`docs/acuan/requirements-crud.md`](docs/acuan/requirements-crud.md) | Rancangan CRUD daftar pantau + perbandingan cuaca (v1.1) |
| [`docs/acuan/oop-dan-teknologi.md`](docs/acuan/oop-dan-teknologi.md) | Class diagram, alur runtime, penjelasan OOP |
| [`docs/acuan/setup.md`](docs/acuan/setup.md) | Alasan di balik struktur, penamaan, dan tooling |
| [`docs/progres/README.md`](docs/progres/README.md) | Status pengerjaan backend per berkas |
| [`design-system/weather-search/MASTER.md`](design-system/weather-search/MASTER.md) | Palet warna, tipografi, spesifikasi komponen |
