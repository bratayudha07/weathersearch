# AGENTS.md — frontend Weather Search

Berlaku untuk siapa pun (manusia atau agent) yang menulis kode di `frontend/`.

Aturan proyek — batas lapisan, penamaan, gaya bahasa komentar, larangan commit otomatis,
larangan menyentuh `node_modules/` dan lockfile — ada di [`../AGENTS.md`](../AGENTS.md)
dan **tetap berlaku**. Berkas ini hanya memuat hal yang khusus frontend: peta berkas,
arah impor, kontrak data, dan definisi "selesai". Kalau keduanya berbeda, `../AGENTS.md`
yang menang.

**Repo:** <https://github.com/bratayudha07/weathersearch>

```bash
git clone https://github.com/bratayudha07/weathersearch.git
cd weathersearch/frontend
npm install          # sekali saja
```

Semua perintah di berkas ini dijalankan dari `frontend/` di dalam repo itu, bukan dari
folder lain. Kalau kloning ditolak karena repo masih privat, minta akses ke pemilik
(`bratayudha07`) — jangan membuat repo baru sendiri, karena pekerjaanmu akan terpisah
dari kode backend dan riwayat proyek.

---

## 1. Baca berurutan sebelum menulis kode

| # | Berkas | Untuk apa | Wajib? |
| --- | --- | --- | --- |
| 1 | [`../AGENTS.md`](../AGENTS.md) | aturan global + larangan visual | ya |
| 2 | [`../docs/panduan/frontend.md`](../docs/panduan/frontend.md) §3 | diagram hubungan berkas, arah impor, rincian isi tiap berkas | ya |
| 3 | [`../design-system/weather-search/MASTER.md`](../design-system/weather-search/MASTER.md) | token warna, tipografi, jarak, spesifikasi komponen | ya |
| 4 | [`../design-system/weather-search/pages/comparison.md`](../design-system/weather-search/pages/comparison.md) | susunan halaman + tabel perbandingan; **menimpa** MASTER untuk bagian itu | ya, untuk CRUD |
| 5 | [`../docs/panduan/frontend.md`](../docs/panduan/frontend.md) §15–16 | checklist sebelum menyatakan selesai | ya |
| 6 | [`../docs/acuan/requirements.md`](../docs/acuan/requirements.md) §8 | bentuk JSON backend (sumber kontrak) | saat menyentuh tipe |
| 7 | [`../docs/acuan/requirements-crud.md`](../docs/acuan/requirements-crud.md) | endpoint + status kode daftar pantau | saat mengerjakan CRUD |

§1–2 di panduan hanya bahan belajar React/TypeScript/Tailwind. Boleh dilewati kalau
sudah paham; jangan dilewati kalau belum, karena di situlah alasan tiap aturan dijelaskan.

## 2. Peta berkas

| Berkas | Isi | Status |
| --- | --- | --- |
| `src/main.tsx` | memasang `<App />` ke `#root` | sudah, jangan diubah |
| `src/index.css` | token `@theme` (Tailwind v4) | sudah, jangan diubah tanpa alasan |
| `src/App.tsx` | kerangka halaman + menyusun komponen tingkat atas | ada |
| `src/types/weather.ts` | `Location`, `CurrentWeather`, `DailyWeather`, `WeatherReport` | ada |
| `src/types/watchlist.ts` | `WatchlistItem`, `WatchlistItemInput`, `ComparisonRow` | belum |
| `src/lib/api.ts` | satu-satunya tempat `fetch` | ada (CRUD belum) |
| `src/lib/format.ts` | `formatDay` (tanggal ISO → "Sen, 24 Nov"), `formatNumber` (pembulatan `toFixed`) | ada |
| `src/lib/weather-icon.ts` | kode WMO → ikon Lucide | ada |
| `src/components/WeatherApp.tsx` | state pencarian + penyusun kartu & daftar | ada |
| `src/components/WeatherSearchForm.tsx` | input kota + tombol cari | ada |
| `src/components/CurrentWeatherCard.tsx` | kartu cuaca saat ini | ada |
| `src/components/DailyWeatherList.tsx` | tujuh hari terakhir | ada |
| `src/components/ComparisonApp.tsx` | state daftar pantau + tabel, pemanggil API | belum |
| `src/components/WatchlistPanel.tsx` | tambah / ubah / hapus kota pantau | belum |
| `src/components/ComparisonTable.tsx` | tabel perbandingan (tanpa state) | belum |

Urutan pengerjaan CRUD ada di panduan §16 (Langkah 12–16). Kerjakan dari tipe → api →
panel → tabel → perakit, bukan sebaliknya.

## 3. Arah impor

Hanya boleh mengarah ke bawah, tidak boleh berbalik dan tidak boleh melingkar:

```text
App.tsx
  └── components/*
        ├── lib/*
        │     └── types/*
        └── types/*
```

| Berkas | Boleh mengimpor | Tidak boleh |
| --- | --- | --- |
| `types/*` | tidak ada (hanya `import type` antar-tipe) | `react`, `lib/`, `components/` |
| `lib/*` | `types/` | `react`, `components/` |
| `components/*` | `react`, `types/`, `lib/`, ikon Lucide | `fetch` langsung, `App.tsx` |
| `App.tsx` | `components/` | logika API, `fetch` langsung |

Komponen **tidak** memanggil `fetch` dan **tidak** menulis URL. Semua permintaan lewat
`src/lib/api.ts`, dengan alamat relatif `'/api/...'`. Jangan pernah menulis
`http://localhost:8000` di kode: proxy Vite (`vite.config.ts`) yang mengurus tujuan.

## 4. Kontrak data

Bentuk objek mengikuti JSON backend apa adanya — `snake_case`, bukan `camelCase`:

```ts
export interface WeatherReport {
  location: Location
  current_weather: CurrentWeather
  daily_history: DailyWeather[]   // tepat 7 item, dijamin backend
}
```

Aturan yang sudah diputuskan dan tidak boleh diubah sendiri:

- Tipe ditulis **sekali** di `src/types/`, bukan diulang di komponen.
- `daily_history` bernama begitu; jangan diganti `dailyHistory` atau `days`.
- Field yang bisa `null` ditulis `string | null`, bukan `string?`. Backend mengirim
  `null` secara eksplisit; `undefined` hanya muncul kalau field-nya tidak ada.
- `ComparisonRow.report` memakai `WeatherReport` yang sudah ada lewat
  `import type`, bukan definisi baru.
- `DailyWeather.date` adalah string ISO (`"2026-11-29"`), bukan `Date`. Konversi dan
  format terjadi di `lib/format.ts`.

## 5. Aturan yang tidak boleh dilanggar

| Aturan | Alasan |
| --- | --- |
| Tanpa React Router | belum perlu; menambah dependency baru butuh persetujuan pemilik |
| Tanpa modal/dialog | focus trap + `aria-modal` + Escape + kembalikan fokus = empat hal yang mudah salah; pakai sunting dan konfirmasi di tempat |
| Tanpa library state/form/tabel baru | yang sudah ada cukup; `npm install` mengubah `package-lock.json` |
| Tanpa `tailwind.config.js`, `postcss.config.js`, atau array `content` | Tailwind v4 memakai `@theme` di `src/index.css` |
| Tanpa emoji sebagai ikon | pakai `lucide-react` (`size={16}`, `aria-hidden="true"` kalau ada teks) |
| Tanpa `alert()` / `confirm()` | pesan lewat elemen `role="status"` / `role="alert"` di halaman |
| Jangan menghapus data tanpa konfirmasi | konfirmasi dua langkah di baris yang sama |
| Jangan mengosongkan seluruh tabel karena satu kota gagal | baris gagal ditandai sendiri |
| Jangan menampilkan `0` untuk data yang tidak ada | `0 mm` berarti "tidak hujan", `—` berarti "tidak tahu" |

Token warna dan jarak hanya dari `src/index.css` (`bg-card`, `text-muted-foreground`,
`p-lg`, `shadow-md`, …). Kalau butuh warna baru, tambahkan ke `@theme` **dan** ke
`MASTER.md` — jangan menulis hex langsung di `className`.

## 6. Keadaan yang wajib ada

Jangan hanya menulis cabang "berhasil". Setiap komponen yang memuat data punya empat
keadaan, dan tabel punya satu lagi:

| Keadaan | Yang tampil |
| --- | --- |
| Memuat | kerangka `animate-pulse` + `motion-reduce:animate-none`, `aria-busy="true"` |
| Kosong | kalimat ajakan, bukan kotak kosong atau tabel tanpa baris |
| Gagal | `role="alert"` + pesan dari `ApiError.message`, bukan "Terjadi kesalahan" |
| Berhasil | data |
| Sebagian gagal (tabel) | baris gagal ditandai ikon + teks, baris lain tetap tampil |

Pesan dari backend (`detail` pada 400/404/409/502) ditampilkan apa adanya. Pesan generik
membuat pengguna tidak tahu apakah kotanya salah atau servernya mati.

## 7. Gaya kode

- Prettier: **tanpa titik koma, kutip tunggal**, plugin Tailwind mengurutkan kelas.
  Jalankan `npx prettier --write .` sebelum memeriksa hasil.
- Komponen: satu komponen per berkas, nama berkas `PascalCase.tsx` sama dengan nama
  komponen. Hook/util `camelCase` (`useXxx.ts`).
- `type` untuk bentuk data; jangan `enum` (tidak bisa dihapus TypeScript tanpa jejak).
- Komentar menjelaskan **alasan**, bukan mengulang kode. Bahasa Indonesia.
- `key={item.id}`, bukan indeks array — setelah satu baris dihapus, indeks bergeser.

## 8. Perintah dan definisi selesai

```bash
cd frontend
npm run dev                 # http://localhost:5173, /api diteruskan ke :8000
npm run build               # tsc -b && vite build — wajib lulus
npm run lint                # oxlint
npx prettier --write .      # sebelum memeriksa hasil
```

Sebuah pekerjaan frontend baru dianggap selesai kalau **semua** ini benar:

1. `npm run build` lulus (type-check ikut di dalamnya).
2. `npm run lint` bersih.
3. Diuji di 375px, 768px, dan 1440px: tidak ada gulir horizontal di halaman, teks tidak
   terpotong, tombol terjangkau.
4. Keyboard bisa mencapai semua elemen interaktif, dan fokusnya terlihat
   (`focus-visible:ring-3 focus-visible:ring-ring/40`).
5. Empat keadaan di §6 benar-benar dicoba, bukan diasumsikan.
6. Tidak ada `fetch`, URL absolut, `alert()`, atau emoji ikon di komponen.
7. `docs/panduan/frontend.md` §2 (peta pekerjaan) dan §3 (diagram + tabel rincian)
   diperbarui kalau ada berkas baru — diagram yang tidak diperbarui lebih menyesatkan
   daripada tidak ada diagram.

## 9. Kalau backend belum siap

Frontend boleh ditulis lebih dulu, tetapi:

- endpoint yang dirujuk harus sudah ada di [`../docs/acuan/requirements-crud.md`](../docs/acuan/requirements-crud.md);
- jangan membuat data contoh di dalam komponen untuk "sementara" — data palsu yang lupa
  dihapus adalah bug yang paling lama hidup;
- untuk menguji tampilan tanpa backend, jalankan backend tiruan dari panduan §Lampiran D,
  di luar `src/`.
