# Panduan Membangun Frontend Weather Search

Panduan ini untuk **kamu yang sudah menyelesaikan (atau sedang menyelesaikan) backend**.
Tujuannya sama seperti panduan backend: kamu menulis sendiri, satu berkas kecil setiap
kali, dan setiap langkah punya cara memastikan dirinya benar sebelum lanjut.

Yang **tidak** kamu kerjakan di sini: mengambil data cuaca, memetakan kode cuaca menjadi
teks, atau menghitung tujuh hari. Semua itu sudah dilakukan backend. Frontend hanya
**meminta, menunggu, lalu menggambar**.

> Bagian dari dokumentasi: [`docs/README.md`](../README.md) ·
> Status pengerjaan: [`docs/progres/README.md`](../progres/README.md) ·
> Panduan backend: [`docs/panduan/backend.md`](backend.md)

---

## 0. Cara pakai panduan ini

1. **Kerjakan berurutan.** Berkas paling bawah (`types`) dipakai semua berkas di atasnya.
   Menulis komponen sebelum ada tipe data itu seperti menggambar denah sebelum tahu
   tanahnya.
2. **Satu langkah = satu `✅ Cek`.** Jangan menumpuk tiga perubahan lalu berharap semuanya
   benar. Kalau nanti rusak, kamu tidak tahu mana yang salah.
3. **Ketik ulang, jangan salin-tempel.** Panduan memberi potongan kecil dan daftar kelas
   Tailwind yang sudah pasti. Menyalin tanpa membaca membuat kamu buta saat ada error.
4. **Jangan mengarang desain.** Semua warna, jarak, dan bayangan sudah ditentukan di
   [`MASTER.md`](../../design-system/weather-search/MASTER.md). Tugasmu menerjemahkannya,
   bukan memilih sendiri.
5. **Buka browser setiap langkah.** Frontend yang "tidak error di terminal" belum tentu
   tampil benar.

Kalau mentok di tengah jalan, lompat ke [Lampiran D](#lampiran-d--kalau-mentok), lalu
kembali.

---

## 1. Bekal konsep (15 menit, jangan dilewati)

### 1.1 React tidak menggambar sekali, tapi berulang

Di HTML biasa, kamu menulis layar sekali lalu mengubahnya manual dengan
`document.querySelector`. Di React, kamu menulis **aturan**: "kalau `report` berisi data,
gambarlah kartu cuaca". Setiap kali data berubah, React menjalankan ulang fungsi komponen
dan memperbarui layar.

```
data berubah  ──►  React menjalankan ulang komponen  ──►  layar diperbarui
     ▲                                                        │
     └──────────── pengguna mengetik / menekan tombol ◄────────┘
```

Akibatnya ada satu aturan keras: **jangan mengubah data secara langsung**. Kalau kamu
menulis `report.current_weather.temperature = 30`, layar tidak akan berubah. Kamu harus
memakai fungsi `set...` dari `useState` supaya React tahu ada yang berubah.

### 1.2 Komponen = fungsi yang mengembalikan tampilan

```tsx
function Judul() {
  return <h1 className="text-2xl font-semibold">Weather Search</h1>
}
```

Nama komponen **wajib huruf besar** (`Judul`, bukan `judul`). Itu cara React membedakan
komponen dari tag HTML biasa. Berkasnya juga `PascalCase.tsx`, sesuai aturan proyek di
[`AGENTS.md`](../../AGENTS.md).

### 1.3 Props turun, event naik

Data mengalir **ke bawah** lewat `props`. Kejadian mengalir **ke atas** lewat fungsi yang
dikirim sebagai prop. Ini yang membuat komponen kecil tetap bodoh dan mudah dites.

```
        WeatherApp                    (pemilik data)
       /     |      \
  props↓  props↓   props↓
     /        |        \
Form      CurrentCard  DailyList      (hanya menggambar)
     \        |        /
      event↑ (hanya form yang punya event)
```

`WeatherSearchForm` tidak tahu cara mengambil data. Ia hanya memanggil `onSearch("Bandung")`
dan menyerahkan urusan ke `WeatherApp`.

### 1.4 Dua jenis state, jangan dicampur

| Jenis | Contoh | Disimpan di |
| --- | --- | --- |
| State milik satu komponen | Teks yang sedang diketik di input | Di dalam komponen itu |
| State milik bersama | `report`, `loading`, `error` | Di `WeatherApp`, diberikan ke bawah |

**Turunan jangan dijadikan state.** Misalnya "apakah ada data?" tidak perlu state
tersendiri; cukup periksa `report !== null`. State yang bisa dihitung dari state lain
selalu berpotensi tidak sinkron.

### 1.5 `fetch` itu asinkron: tiga keadaan yang harus kamu tangani

Meminta data butuh waktu. Selama menunggu, aplikasi harus terlihat **sedang bekerja**,
bukan membeku. Jadi setiap pencarian punya tiga kemungkinan:

```
        ┌──────────┐  tekan Cari   ┌───────────┐  200      ┌──────────┐
        │  kosong  │ ────────────► │  memuat   │ ────────► │  berhasil│
        └──────────┘               └───────────┘           └──────────┘
             ▲                          │
             │                          │ 4xx / 5xx / jaringan putus
             │                          ▼
             └─────────────────────  ┌──────────┐
                                    │  gagal   │
                                    └──────────┘
```

Kesalahan paling umum pemula: hanya menulis cabang "berhasil". Akibatnya tombol terlihat
tidak bereaksi ketika kota tidak ditemukan, dan pengguna menekannya berulang kali.

### 1.6 `fetch` tidak melempar error untuk 404

Ini jebakan nomor satu di frontend. `fetch` hanya gagal kalau **jaringan** putus. Kalau
server membalas `404` atau `502`, `fetch` tetap dianggap sukses. Kamu harus memeriksa
`response.ok` sendiri:

```ts
if (!response.ok) {
  // ini yang membedakan "berhasil" dari "server menolak"
}
```

### 1.7 TypeScript: `type`, bukan `enum`

Proyek ini memakai `erasableSyntaxOnly`, artinya hanya sintaks TypeScript yang bisa
dihapus tanpa mengubah perilaku. Karena itu:

- Pakai `type` atau `interface` untuk bentuk data.
- **Jangan** pakai `enum` (pakai objek `as const` atau gabungan string).
- Untuk impor yang hanya berupa tipe, wajib `import type { ... }`. Tanpa `type`, build
  akan menolak karena `verbatimModuleSyntax`.

Tipe tidak menambah keamanan saat aplikasi berjalan; ia hanya menahan kesalahan ketik
**sebelum** kode dijalankan. Itu sudah cukup berharga.

### 1.8 Tailwind v4: token menjadi nama kelas

Token di `src/index.css` sudah ditulis dengan namespace yang benar. Nama token
menentukan kelas yang lahir:

| Token | Kelas yang bisa dipakai | Contoh pemakaian |
| --- | --- | --- |
| `--color-primary` | `bg-primary`, `text-primary`, `border-primary` | Suhu besar, judul |
| `--color-accent` | `bg-accent`, `text-accent` | Tombol cari |
| `--color-card` | `bg-card` | Latar kartu |
| `--color-muted-foreground` | `text-muted-foreground` | Teks keterangan |
| `--color-border` | `border-border` | Garis kartu dan input |
| `--spacing-md` | `p-md`, `px-md`, `gap-md`, `mt-md` | Jarak |
| `--shadow-md` | `shadow-md` | Bayangan kartu |
| `--font-sans` | `font-sans` | Font Inter (sudah otomatis di `body`) |

> **Jangan** membuat `tailwind.config.js`, `postcss.config.js`, atau array `content`.
> Tailwind v4 tidak membutuhkannya, dan menambahkannya membuat token di `@theme` diabaikan.

### 1.9 Kenapa memanggil `/api/...`, bukan `localhost:8000`

Frontend berjalan di `localhost:5173`, backend di `127.0.0.1:8000`. Kalau kamu menulis
alamat backend langsung, browser menganggapnya beda asal (CORS) dan memblokirnya.

`vite.config.ts` sudah memasang **proxy**: setiap permintaan ke `/api/...` diteruskan ke
backend. Jadi di kode kamu cukup:

```ts
fetch('/api/weather?city=Bandung')
```

Alamat absolut `http://localhost:8000` tidak boleh muncul di kode frontend, sesuai aturan
proyek.

### 1.10 Perjalanan satu pencarian (versi frontend)

```text
Pengguna mengetik "Bandung" lalu menekan Cari
  └─ WeatherSearchForm memanggil onSearch("Bandung")
       └─ WeatherApp.handleSearch()
            ├─ setLoading(true), setError(null)
            ├─ fetchWeather("Bandung")                  ← src/lib/api.ts
            │    └─ fetch("/api/weather?city=Bandung")
            │         └─ proxy Vite → FastAPI :8000
            │              └─ WeatherReport (JSON)
            │    ← diubah jadi objek JavaScript
            ├─ response.ok? tidak → lempar ApiError
            ├─ setReport(report)
            └─ setLoading(false)
                 └─ React menggambar ulang:
                      CurrentWeatherCard + DailyWeatherList
```

Perhatikan: **frontend tidak pernah menyentuh Open-Meteo**. Satu-satunya pintu keluar
adalah `/api`, dan satu-satunya bentuk data yang dikenal adalah `WeatherReport`.

---

## 2. Peta pekerjaan

Sembilan berkas, satu urutan. Bangun dari yang paling tidak bergantung pada yang lain.

| # | Berkas | Tanggung jawab | Cara memastikan benar |
| --- | --- | --- | --- |
| 1 | `src/types/weather.ts` | Bentuk data yang diterima dari backend | `npm run build` tidak protes |
| 2 | `src/lib/weather-icon.ts` | `weather_code` → ikon Lucide | Tabel 6 kode tampil beda ikon |
| 3 | `src/lib/format.ts` | Format tanggal dan angka cara Indonesia | Tanggal tidak bergeser satu hari |
| 4 | `src/lib/api.ts` | Satu-satunya yang memanggil `/api` | Kota palsu → pesan error, bukan crash |
| 5 | `src/components/WeatherSearchForm.tsx` | Input kota + tombol cari | Enter dan klik sama-sama bekerja |
| 6 | `src/components/CurrentWeatherCard.tsx` | Lokasi, suhu, hujan, kondisi saat ini | Angka & ikon sesuai data |
| 7 | `src/components/DailyWeatherList.tsx` | Tujuh ringkasan harian | Selalu 7 baris, tanggal urut |
| 8 | `src/components/WeatherApp.tsx` | State bersama + penyusun tampilan | Empat keadaan tampil benar |
| 9 | `src/App.tsx` | Kerangka halaman + `WeatherApp` | Halaman utuh di 375px dan desktop |

Urutan ini juga urutan yang enak untuk commit: satu berkas, satu commit.

---

## 3. Diagram hubungan berkas

Bagian ini memakai **notasi class diagram**, sama seperti
[`requirements.md`](../acuan/requirements.md) §9, tetapi isinya bukan class Python.
Setiap kotak adalah **satu berkas frontend**, dan kotaknya dibagi tiga bagian:

```text
┌──────────────────────────────────────┐
│        WeatherSearchForm.tsx         │  ← 1. nama berkas / komponen
├──────────────────────────────────────┤
│ + onSearch: fungsi                   │  ← 2. atribut = props
│ + loading: boolean                   │
│ - city: string                       │  ←    atribut = state
├──────────────────────────────────────┤
│ + WeatherSearchForm() JSX            │  ← 3. method = yang diekspor
│ - handleSubmit(event) void            │  ←    method = handler internal
└──────────────────────────────────────┘
```

Dengan begitu, pertanyaan "berkas ini nyambung ke apa" dan "isinya apa" dijawab oleh satu
gambar yang sama.

### 3.1 Cara membaca kotaknya

| Bagian kotak | Class diagram | Arti di frontend |
| --- | --- | --- |
| Nama | Nama class | Nama berkas dan komponen di dalamnya |
| Atribut `+` | Atribut publik | **Props** — data masuk dari komponen induk |
| Atribut `-` | Atribut privat | **State** — data milik komponen (`useState`) |
| Method `+` | Method publik | **Ekspor** — fungsi/komponen yang boleh dipakai berkas lain |
| Method `-` | Method privat | **Handler internal**, mis. `handleSubmit` |
| `<<...>>` | Stereotype | Jenis berkas: komponen, modul, tipe, konfigurasi |

Bedanya dengan class diagram backend: **tidak ada constructor** (komponen menerima props),
dan **tidak ada method yang mengubah state sendiri** (perubahan lewat `set...` React).
Karena itu "method" di sini lebih tepat dibaca sebagai "fungsi yang diekspor" dan "handler
yang dipanggil pengguna".

### 3.2 Peta ketergantungan

```mermaid
classDiagram
    direction TB

    class IndexHtml["index.html"] {
        <<titik masuk>>
        +root: elemen div
    }

    class MainTsx["src/main.tsx"] {
        <<titik masuk>>
        +bootstrap() void
    }

    class IndexCss["src/index.css"] {
        <<gaya>>
        +token: warna, jarak, bayangan, font
    }

    class AppTsx["src/App.tsx"] {
        <<halaman>>
        +App() JSX
    }

    class WeatherApp["components/WeatherApp.tsx"] {
        <<komponen>>
        -report: WeatherReport?
        -loading: boolean
        -error: string?
        +WeatherApp() JSX
        -handleSearch(city) Promise~void~
    }

    class WeatherSearchForm["components/WeatherSearchForm.tsx"] {
        <<komponen>>
        +onSearch: fungsi
        +loading: boolean
        -city: string
        +WeatherSearchForm() JSX
        -handleSubmit(event) void
    }

    class CurrentWeatherCard["components/CurrentWeatherCard.tsx"] {
        <<komponen>>
        +location: Location
        +current: CurrentWeather
        +CurrentWeatherCard() JSX
    }

    class DailyWeatherList["components/DailyWeatherList.tsx"] {
        <<komponen>>
        +days: list~DailyWeather~
        +DailyWeatherList() JSX
    }

    class ApiTs["src/lib/api.ts"] {
        <<modul>>
        +fetchWeather(city) Promise~WeatherReport~
    }

    class ApiError["ApiError"] {
        <<class galat>>
        +status: number
        +message: string
    }

    class Error {
        <<bawaan JavaScript>>
    }

    class FormatTs["src/lib/format.ts"] {
        <<modul>>
        +formatDay(isoDate) string
        +formatNumber(value) string
    }

    class WeatherIconTs["src/lib/weather-icon.ts"] {
        <<modul>>
        +iconForCode(code) LucideIcon
    }

    class WeatherTypes["src/types/weather.ts"] {
        <<tipe>>
        +WeatherReport
        +Location
        +CurrentWeather
        +DailyWeather
    }

    class ViteConfig["vite.config.ts"] {
        <<konfigurasi>>
        -proxy: /api
        -target: 127.0.0.1:8000
        -plugins: react dan tailwindcss
    }

    class Backend["Backend FastAPI"] {
        <<luar frontend>>
        +endpoint: GET /api/weather
        +port: 8000
    }

    IndexHtml ..> MainTsx : memuat
    MainTsx ..> AppTsx : merender
    MainTsx ..> IndexCss : mengimpor
    AppTsx *-- WeatherApp : menyusun

    WeatherApp *-- WeatherSearchForm : menyusun
    WeatherApp *-- CurrentWeatherCard : menyusun
    WeatherApp *-- DailyWeatherList : menyusun
    WeatherSearchForm ..> WeatherApp : onSearch(city)

    WeatherApp ..> ApiTs : memanggil
    WeatherApp ..> WeatherTypes : memakai tipe
    ApiTs ..> WeatherTypes : memakai tipe
    ApiTs ..> ApiError : melempar
    Error <|-- ApiError : diwarisi
    CurrentWeatherCard ..> WeatherTypes : memakai tipe
    DailyWeatherList ..> WeatherTypes : memakai tipe

    CurrentWeatherCard ..> FormatTs : memakai
    DailyWeatherList ..> FormatTs : memakai
    CurrentWeatherCard ..> WeatherIconTs : memakai
    DailyWeatherList ..> WeatherIconTs : memakai

    ApiTs ..> ViteConfig : fetch /api/weather
    ViteConfig ..> Backend : meneruskan ke port 8000
```

Arti garisnya sama dengan class diagram:

| Garis | Arti | Contoh di gambar |
| --- | --- | --- |
| `*--` | Composition — induk menyusun anaknya | `WeatherApp` menyusun tiga komponen |
| `..>` | Dependency — mengimpor atau memanggil | `ApiTs` memanggil `ViteConfig` |
| `<|--` | Inheritance — mewarisi class | `ApiError` mewarisi `Error` |
| `"1"` / `"7"` | Jumlah objek wajib | Tidak dipakai di sini; lihat 3.3 tabel data |

Tiga hal yang langsung terlihat:

1. **`WeatherTypes` menjadi pusat.** Semua berkas yang butuh bentuk data menunjuk ke sana;
   ia sendiri tidak menunjuk ke mana pun, jadi tidak mungkin ada lingkaran.
2. **Hanya `ApiTs` yang menyentuh `ViteConfig` dan `/api`.** Tidak ada komponen yang
   memanggil `fetch` sendiri. Kalau alamat endpoint berubah, satu berkas saja yang diedit.
3. **`WeatherApp` adalah satu-satunya yang mengenal ketiga komponen.** Form, kartu, dan
   daftar tidak saling mengenal; mereka hanya menerima props.

### 3.3 Data yang mengalir

Kotak di 3.2 menunjukkan *berkas*, bukan objek data. Bentuk data yang mengalir tetap satu:
`WeatherReport` dari backend, dengan composition seperti diagram backend §9.

| Tipe | Atribut | Dipakai oleh |
| --- | --- | --- |
| `WeatherReport` | `location`, `current_weather`, `daily_weather` | `WeatherApp` (state `report`) |
| `Location` | `name`, `country`, `latitude`, `longitude` | `CurrentWeatherCard` (prop `location`) |
| `CurrentWeather` | `temperature`, `precipitation`, `weather_code`, `condition` | `CurrentWeatherCard` (prop `current`) |
| `DailyWeather` | `date`, `temp_max`, `temp_min`, `precipitation`, `weather_code`, `condition` | `DailyWeatherList` (prop `days`) |

`WeatherReport` wajib berisi tepat **tujuh** `DailyWeather`. Aturan itu ditegakkan backend,
bukan frontend; frontend hanya menampilkan apa yang diterima.

> Kalau backend-mu menamai daftar harian `daily_history` (sesuai requirements §8.6), ganti
> `daily_weather` pada tabel ini **dan** di `src/types/weather.ts`. Jangan ubah salah satu
> saja.

### 3.4 Rincian isi tiap berkas

Diagram hanya memuat yang penting. Tabel ini versi lengkapnya, termasuk handler internal
dan fungsi bawaan yang dipakai.

**Komponen React**

| Berkas | Props (masuk) | State (internal) | Handler / event | Menyusun |
| --- | --- | --- | --- | --- |
| `App.tsx` | — | — | — | `WeatherApp` |
| `WeatherApp.tsx` | — | `report`, `loading`, `error` | `handleSearch(city)` | form, kartu, daftar |
| `WeatherSearchForm.tsx` | `onSearch`, `loading` | `city` | `handleSubmit(event)` → `onSearch` | — |
| `CurrentWeatherCard.tsx` | `location`, `current` | — | — | — |
| `DailyWeatherList.tsx` | `days` | — | — | — |

**Modul dan tipe**

| Berkas | Ekspor | Masukan | Keluaran | Dipakai oleh |
| --- | --- | --- | --- | --- |
| `types/weather.ts` | `WeatherReport`, `Location`, `CurrentWeather`, `DailyWeather` | — | — | `api.ts` + semua komponen |
| `lib/api.ts` | `fetchWeather`, `ApiError` | `city: string` | `Promise<WeatherReport>` / melempar `ApiError` | `WeatherApp` |
| `lib/format.ts` | `formatDay`, `formatNumber` | `string` / `number` | `string` | dua kartu |
| `lib/weather-icon.ts` | `iconForCode` | `number` | `LucideIcon` | dua kartu |
| `index.css` | — | — | — | `main.tsx` (impor) |
| `vite.config.ts` | konfigurasi Vite | — | — | otomatis dibaca Vite |

Kolom **Masukan** dan **Keluaran** adalah pengganti parameter dan return type pada method
class diagram. `fetchWeather` menerima satu string dan mengembalikan `Promise<WeatherReport>`;
kalau gagal, ia **melempar** `ApiError`, bukan mengembalikan `null`. Perbedaan itu penting:
`null` mudah terlupakan, `throw` memaksa pemanggil menangani.

### 3.5 Sambungan ke backend (alur permintaan)

Diagram 3.2 menjawab "berkas mana memakai berkas mana". Diagram berikut menjawab pertanyaan
berbeda: "saat tombol Cari ditekan, permintaan itu lewat siapa saja". Karena itu bentuknya
flowchart, bukan class diagram.

```mermaid
flowchart LR
    api["lib/api.ts"]
    proxy["vite.config.ts<br/>proxy /api"]
    ctrl["controllers/<br/>weather_controller.py"]
    svc["services/<br/>weather_service.py"]
    client["clients/<br/>weather_api_client.py"]
    model["models/<br/>weather_report.py"]
    om["Open-Meteo"]

    api -->|"GET /api/weather?city=Bandung"| proxy
    proxy --> ctrl
    ctrl --> svc
    svc --> client
    client --> om
    svc --> model
    svc -.->|"WeatherReport"| ctrl
    ctrl -.->|"JSON 200"| api
```

Di diagram ini panah utuh berarti "meminta", sedangkan panah putus-putus berarti
"membalas". Perhatikan batas tanggung jawabnya: frontend hanya tahu **satu bentuk data**
(`WeatherReport`) dan **satu alamat** (`/api/weather`). Ia tidak tahu ada Open-Meteo, tidak
tahu ada tiga API berbeda, dan tidak tahu bagaimana tujuh hari dihitung.

### 3.6 Aturan arah impor

Arah panah di 3.2 bukan kebetulan; itu aturan yang harus kamu jaga. Kalau dilanggar,
aplikasi tetap jalan tetapi lama-lama jadi lingkaran yang sulit dibongkar.

| Berkas | Boleh mengimpor | Tidak boleh |
| --- | --- | --- |
| `src/main.tsx` | `index.css`, `App.tsx` | komponen lain langsung |
| `src/App.tsx` | `components/WeatherApp.tsx` | `lib/*`, `fetch` |
| `components/WeatherApp.tsx` | 3 komponen anak, `lib/api.ts`, `types/weather.ts` | `fetch` langsung, `index.css` |
| `components/WeatherSearchForm.tsx` | `react`, ikon Lucide | `lib/api.ts`, `types/weather.ts` |
| `components/CurrentWeatherCard.tsx` | `types/weather.ts`, `lib/format.ts`, `lib/weather-icon.ts` | `lib/api.ts` |
| `components/DailyWeatherList.tsx` | `types/weather.ts`, `lib/format.ts`, `lib/weather-icon.ts` | `lib/api.ts` |
| `lib/api.ts` | `types/weather.ts` | `react`, `components/*` |
| `lib/format.ts`, `lib/weather-icon.ts` | pustaka luar saja | `types/*`, `components/*` |
| `types/weather.ts` | tidak ada | apa pun |

Dua larangan yang paling penting:

- **Jangan ada lingkaran.** Kalau `api.ts` mengimpor `WeatherApp.tsx` dan `WeatherApp.tsx`
  mengimpor `api.ts`, saat modul dimuat salah satu akan bernilai `undefined`. Gejalanya
  membingungkan: "fungsi tidak ditemukan" padahal filenya ada.
- **Komponen tidak boleh memanggil `fetch` sendiri.** Satu komponen yang nekat memanggil
  `/api` berarti kamu punya dua cara menangani error, dua cara membaca `detail`, dan dua
  tempat yang harus diubah saat kontrak berubah.

### 3.7 Padanan dengan lapisan backend

Supaya tidak bingung memetakan dua sisi aplikasi:

| Backend | Frontend | Berkas frontend |
| --- | --- | --- |
| `main.py` (entrypoint) | Titik masuk React | `src/main.tsx` |
| `controllers/` (HTTP) | Halaman + pemilik state | `src/App.tsx`, `WeatherApp.tsx` |
| `services/` (aturan bisnis) | **Tidak ada** — tetap di backend | — |
| `clients/` (HTTPX) | Pemanggil `fetch` | `src/lib/api.ts` |
| `models/` (Pydantic) | Tipe kontrak TypeScript | `src/types/weather.ts` |

Baris "tidak ada" itu bukan kekurangan. Frontend yang mengulang aturan bisnis (misalnya
memotong riwayat menjadi tujuh hari) akan berbeda hasil dengan backend begitu salah satu
sisi diubah. Satu tempat untuk aturan, satu tempat untuk tampilan.

---

## 4. Langkah 0 — pastikan panggung siap

**Prasyarat:** backend sudah menjawab `GET /api/weather?city=Bandung` dengan status 200.
Kalau belum, selesaikan dulu [`backend.md`](backend.md) sampai Langkah 6. Frontend boleh
ditulis lebih awal, tetapi tidak bisa diuji tanpa data nyata — dan menebak bentuk JSON
adalah cara tercepat menghabiskan waktu. Kalau kamu tetap ingin mulai sekarang, lihat
[Lampiran D](#lampiran-d--kalau-mentok) bagian data sementara.

```bash
# terminal 1 — backend
cd backend
uv run uvicorn weather_search.main:app --reload

# terminal 2 — frontend
cd frontend
npm run dev
```

Buka <http://localhost:5173>. Yang terlihat sekarang masih halaman scaffold (judul
"Weather Search" dan kotak "Scaffold siap"). Itu benar.

Uji rantai proxy sebelum menulis kode apa pun:

```bash
# terminal 3
curl -s "http://localhost:5173/api/weather?city=Bandung"
```

- Balasan **JSON** berisi `location`, `current_weather`, `daily_weather` → panggung siap.
- Balasan `{"detail":"Not Found"}` → backend hidup tetapi endpoint belum ada. Kembali ke
  panduan backend.
- Balasan **HTML** (`<!doctype html>`) → proxy tidak jalan; periksa `vite.config.ts`.

✅ **Cek:** `npm run dev` menampilkan alamat `localhost:5173`, dan `curl` lewat port 5173
mengembalikan JSON, bukan HTML.

---

## 5. Langkah 1 — `src/types/weather.ts`: satu kontrak, sekali tulis

### Konsep

Backend dan frontend adalah dua program berbeda yang hanya sepakat lewat **bentuk JSON**.
Kalau bentuk itu ditulis ulang di lima komponen, satu perubahan nama field akan membuat
empat komponen rusak tanpa error. Karena itu bentuknya ditulis **sekali** di sini, lalu
diimpor semua orang.

### Kerjakan

Buat folder `src/types/` dan berkas `weather.ts`. Isinya empat tipe, mengikuti model
Pydantic di backend:

| Tipe | Field | Tipe field |
| --- | --- | --- |
| `Location` | `name`, `country` | `string` |
| | `latitude`, `longitude` | `number` |
| `CurrentWeather` | `temperature`, `precipitation` | `number` |
| | `weather_code` | `number` |
| | `condition` | `string` |
| `DailyWeather` | `date` | `string` (format `YYYY-MM-DD`) |
| | `temp_max`, `temp_min`, `precipitation` | `number` |
| | `weather_code` | `number` |
| | `condition` | `string` |
| `WeatherReport` | `location` | `Location` |
| | `current_weather` | `CurrentWeather` |
| | `daily_weather` | `DailyWeather[]` |

Bentuk akhirnya seperti ini (ketik sendiri, jangan tempel):

```ts
export type Location = {
  name: string
  country: string
  latitude: number
  longitude: number
}

export type WeatherReport = {
  location: Location
  current_weather: CurrentWeather
  daily_weather: DailyWeather[]
}
```

> **Kenapa `snake_case`, bukan `camelCase`?** Karena ini **kontrak**, bukan kode internal.
> Nama field harus sama persis dengan JSON backend. Kalau diubah jadi `weatherCode`, kamu
> harus menulis penerjemah di setiap tempat, dan setiap field baru menambah pekerjaan.
> Biarkan tidak nyaman sedikit di sini supaya tidak ada kejutan di runtime.

> **Catatan kontrak:** backend-mu saat ini menamai daftar harian `daily_weather`.
> [`requirements.md`](../acuan/requirements.md) §8.6 menulis `daily_history`. Pilih satu
> nama dan samakan di kedua sisi. Panduan ini memakai `daily_weather` supaya cocok dengan
> kode backend yang sudah ada. Kalau nanti kamu mengganti nama field di backend, satu-
> satunya tempat yang perlu diubah di frontend adalah berkas ini — itulah gunanya
> memusatkan kontrak.

Contoh JSON yang akan kamu terima (dipotong):

```json
{
  "location": { "name": "Bandung", "country": "Indonesia", "latitude": -6.92, "longitude": 107.61 },
  "current_weather": { "temperature": 27.4, "precipitation": 0.4, "weather_code": 3, "condition": "Mendung" },
  "daily_weather": [
    { "date": "2026-11-20", "temp_max": 29.1, "temp_min": 21.3, "precipitation": 6.2, "weather_code": 61, "condition": "Hujan" }
  ]
}
```

`date` dikirim Pydantic sebagai teks `YYYY-MM-DD`, bukan objek tanggal. Itu disengaja:
JSON tidak punya tipe tanggal, dan teks seperti ini tidak bergeser karena zona waktu saat
dikirim.

✅ **Cek:** `npm run build` selesai tanpa error. Berkas ini belum dipakai siapa pun, jadi
yang diuji baru sintaksnya.

---

## 6. Langkah 2 — `src/lib/weather-icon.ts`: kode angka menjadi ikon

### Konsep

Backend sudah mengirim `condition` berupa teks ("Cerah", "Hujan"), jadi kamu **tidak**
perlu memetakan kode cuaca lagi. Yang belum ada adalah **gambar**. `weather_code` dari
Open-Meteo adalah standar WMO; satu fungsi kecil di sini menerjemahkannya menjadi ikon
Lucide.

Kenapa dipusatkan? Karena aturan proyek melarang pemetaan yang sama ditulis di banyak
tempat. Kalau besok kamu ingin mengganti ikon hujan, kamu hanya membuka satu berkas.

### Kerjakan

Buat `src/lib/weather-icon.ts`. Ekspor satu fungsi `iconForCode(code: number): LucideIcon`.

| Kode WMO | Arti | Ikon Lucide |
| --- | --- | --- |
| `0` | Cerah | `Sun` |
| `1`, `2` | Cerah berawan | `CloudSun` |
| `3` | Mendung | `Cloud` |
| `45`, `48` | Kabut | `CloudFog` |
| `51`–`57` | Gerimis | `CloudDrizzle` |
| `61`–`67`, `80`–`82` | Hujan | `CloudRain` |
| `71`–`77`, `85`, `86` | Salju | `CloudSnow` |
| `95`–`99` | Badai petir | `CloudLightning` |
| lainnya | Tidak dikenal | `Cloudy` |

Pola yang dipakai: periksa dari yang paling spesifik, lalu kembalikan **komponen**-nya
(bukan elemen JSX), supaya pemanggil yang menentukan ukuran dan warnanya.

```ts
import { Cloud, Sun, type LucideIcon } from 'lucide-react'

export function iconForCode(code: number): LucideIcon {
  if (code === 0) return Sun
  if (code === 3) return Cloud
  return Cloud
}
```

> Perhatikan `type LucideIcon`. Karena `verbatimModuleSyntax` aktif, tipe harus diimpor
> dengan `type`, sementara `Sun` dan `Cloud` adalah nilai biasa. Menulis
> `import { LucideIcon }` akan gagal saat build.

`lucide-react` sudah terpasang di `package.json` (versi 1.77.0). Tidak perlu
`npm install` lagi. Semua nama ikon di tabel di atas sudah diperiksa ada di versi itu.

✅ **Cek:** buat sementara di `App.tsx` tiga ikon dengan kode `0`, `3`, dan `61`. Ketiganya
harus tampil **berbeda**. Setelah yakin, kembalikan `App.tsx` seperti semula.

---

## 7. Langkah 3 — `src/lib/format.ts`: angka dan tanggal cara Indonesia

### Konsep

Data mentah tidak enak dibaca: `27.4` dan `2026-11-20`. Dua fungsi kecil di sini mengubahnya
menjadi `27,4°C` dan `Jumat, 20 Nov`. Dua-duanya dipakai di beberapa komponen, jadi
tempatnya di `lib/`, bukan di dalam komponen.

### Kerjakan

Buat `src/lib/format.ts` dengan dua fungsi:

**`formatDay(isoDate: string): string`** — mengubah `"2026-11-20"` menjadi
`"Jumat, 20 Nov"`.

**`formatNumber(value: number, digits = 1): string`** — membulatkan dan memakai koma
desimal Indonesia.

#### Jebakan tanggal yang wajib kamu tahu

`new Date("2026-11-20")` dibaca sebagai **tengah malam UTC**. Di Indonesia (UTC+7) hasilnya
masih tanggal yang sama, tetapi di zona waktu negatif (misalnya Amerika) tanggalnya
**mundur satu hari**. Karena itu jangan biarkan JavaScript menebak:

```ts
const [year, month, day] = isoDate.split('-').map(Number)
const date = new Date(year, month - 1, day) // bulan dimulai dari 0
```

Angka `month - 1` bukan salah ketik: `Date` menghitung Januari sebagai `0`. Ini salah satu
dari sedikit tempat di JavaScript yang indeksnya mulai dari nol.

Untuk menampilkannya:

```ts
new Intl.DateTimeFormat('id-ID', {
  weekday: 'long',
  day: 'numeric',
  month: 'short',
}).format(date)
```

`Intl` sudah ada di browser; tidak perlu pustaka tanggal seperti `date-fns` atau `dayjs`.

✅ **Cek:** panggil `formatDay('2026-11-20')` sementara lewat `console.log` di `App.tsx`.
Harus keluar `Jumat, 20 Nov`, bukan `Kamis, 19 Nov`. Hapus `console.log` setelahnya.

---

## 8. Langkah 4 — `src/lib/api.ts`: satu pintu ke backend

### Konsep

Kalau setiap komponen memanggil `fetch` sendiri, kamu akan punya lima cara berbeda
menangani error. Berkas ini menjadi **satu-satunya** tempat yang tahu alamat `/api` dan
bentuk kegagalan.

### Kerjakan

Buat `src/lib/api.ts` yang mengekspor:

1. `class ApiError extends Error` dengan properti `status: number`.
2. `async function fetchWeather(city: string): Promise<WeatherReport>`.

Alurnya:

```text
fetchWeather(city)
  ├─ encodeURIComponent(city)              ← "New York" jadi "New%20York"
  ├─ fetch(`/api/weather?city=${...}`)
  ├─ response.ok?  tidak → baca body, lempar ApiError(status, pesan)
  ├─ response.json()                       ← bisa gagal kalau balasan bukan JSON
  └─ kembalikan sebagai WeatherReport
```

Tiga hal yang harus benar:

**a. `encodeURIComponent`.** Nama kota bisa berisi spasi, `&`, atau tanda kutip. Tanpa
encoding, `?city=New York` mengirim dua hal yang salah dan backend membalas 422.

**b. Pesan error diambil dari backend.** FastAPI membalas `{"detail": "..."}` untuk 404
dan 502. Untuk 422, `detail` berupa **array** objek, bukan teks. Jadi:

```ts
const body = await response.json().catch(() => null)
const detail = body?.detail
const message =
  typeof detail === 'string'
    ? detail
    : 'Nama kota tidak valid. Coba minimal dua huruf.'
throw new ApiError(response.status, message)
```

`.catch(() => null)` penting: kalau server membalas HTML (misalnya proxy mati), `json()`
melempar error yang membingungkan. Kita ingin pesan kita sendiri, bukan
`Unexpected token '<'`.

**c. Jaringan putus bukan `ApiError`.** Kalau backend mati, `fetch` melempar `TypeError`.
Tangkap di sini dan ubah menjadi `ApiError(0, 'Backend tidak bisa dihubungi...')`, supaya
komponen di atas hanya perlu mengenal satu jenis error.

> **Jangan** memakai `alert()`. Pesan error ditampilkan di halaman (Langkah 8), karena
> `alert` memblokir browser, tidak bisa dibaca pembaca layar dengan baik, dan tidak bisa
> ditata sesuai design system.

✅ **Cek:** di `App.tsx`, panggil `fetchWeather('Bandung')` lalu `console.log` hasilnya.
Harus keluar objek `WeatherReport`. Lalu coba `fetchWeather('zzzzz')`: harus melempar
`ApiError` dengan `status` 404 dan pesan dari backend, bukan crash.

---

## 9. Langkah 5 — `WeatherSearchForm.tsx`: input dan tombol

### Konsep

Form adalah satu-satunya komponen yang punya state lokal: **teks yang sedang diketik**.
Teks itu tidak perlu diketahui aplikasi sampai pengguna menekan Cari. Ini contoh yang baik
dari "state milik satu komponen".

### Kerjakan

Props:

| Prop | Tipe | Arti |
| --- | --- | --- |
| `onSearch` | `(city: string) => void` | Dipanggil saat form dikirim |
| `loading` | `boolean` | Untuk menonaktifkan tombol selama menunggu |

Isi komponen:

1. `useState('')` untuk `city`.
2. `<form onSubmit={...}>` — **selalu form**, bukan `<div>` dengan tombol. Alasannya:
   menekan Enter otomatis mengirim form, dan pembaca layar tahu ini area pencarian.
3. Di handler submit: `event.preventDefault()`, `trim()` teksnya, jangan kirim kalau
   kosong, lalu `onSearch(teks)`.
4. `<label htmlFor="city">` yang terlihat, atau `className="sr-only"` kalau desain tidak
   menginginkan label. Placeholder **bukan** pengganti label.
5. Tombol `type="submit"` dengan `disabled={loading}`.

Susunan dan kelas Tailwind (dari MASTER.md: input radius 8px, padding 12/16, tombol amber,
transisi 200ms):

```tsx
<form className="flex flex-col gap-sm sm:flex-row">
  <input
    className="border-border bg-card text-foreground placeholder:text-muted-foreground focus:border-primary focus:ring-ring/20 min-w-0 flex-1 rounded-lg border px-md py-sm text-base transition-colors duration-200 outline-none focus:ring-3"
    /* ... */
  />
  <button
    type="submit"
    className="bg-accent text-on-accent hover:bg-accent/90 focus-visible:ring-ring inline-flex cursor-pointer items-center justify-center gap-sm rounded-lg px-lg py-sm font-semibold shadow-md transition-all duration-200 hover:-translate-y-0.5 focus-visible:ring-3 focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-60 motion-reduce:transition-none motion-reduce:hover:translate-y-0"
  >
    {/* ikon Search + teks "Cari" */}
  </button>
</form>
```

Perhatikan bagian yang **bukan** hiasan:

| Kelas | Alasan |
| --- | --- |
| `cursor-pointer` | Tombol yang bisa diklik wajib terlihat bisa diklik |
| `focus-visible:ring-3` | Pengguna keyboard harus melihat fokusnya |
| `disabled:opacity-60` + `disabled:cursor-not-allowed` | Bedakan jelas saat tidak bisa ditekan |
| `motion-reduce:*` | Hormati pengguna yang mematikan animasi |
| `min-w-0` pada input | Tanpa ini, input di dalam flex bisa melebar melewati layar di ponsel |

> **Soal kontras:** MASTER.md menulis tombol utama berwarna `#F59E0B` dengan teks putih.
> Putih di atas amber hanya sekitar 2:1, jauh di bawah batas 4,5:1 yang **MASTER.md
> sendiri** wajibkan. Token proyek sudah menyediakan `--color-on-accent: #0F172A`, dan
> itulah yang dipakai (`text-on-accent`). Saat dua aturan bertabrakan, aksesibilitas
> menang. Ini keputusan sadar, bukan kelalaian.

✅ **Cek:** tombol "Cari" tidak bereaksi saat input kosong. Mengetik `Bandung` lalu menekan
**Enter** memanggil `onSearch` (buktikan dengan `console.log` sementara di `App.tsx`).
Tombol tampak redup saat `loading` bernilai `true`.

---

## 10. Langkah 6 — `CurrentWeatherCard.tsx`: kartu utama

### Konsep

Kartu ini **tidak punya state** dan **tidak mengambil data**. Ia menerima dua potong data
dan menggambarnya. Komponen seperti ini paling mudah dites dan paling mudah dipakai ulang.

### Kerjakan

Props:

| Prop | Tipe |
| --- | --- |
| `location` | `Location` |
| `current` | `CurrentWeather` |

Hierarki yang harus terlihat (pola *Hero-Centric* + *Glassmorphism*):

```text
┌───────────────────────────────────────────────┐
│  BANDUNG, INDONESIA          ← 12px, spasi    │
│                                               │
│  27,4°          [ikon]       ← 56px, primary  │
│  Mendung · Hujan 0,4 mm      ← 14px, muted    │
└───────────────────────────────────────────────┘
```

Susunan: nama kota di atas (huruf besar, `text-xs uppercase tracking-wide
text-muted-foreground`), lalu baris berisi suhu besar dan ikon di kanan, lalu kondisi dan
curah hujan di bawahnya.

```tsx
<section className="border-border/60 bg-card/70 gap-md p-lg shadow-lg relative flex flex-col rounded-xl border backdrop-blur-md sm:p-xl">
```

| Bagian | Kelas inti |
| --- | --- |
| Bingkai kartu | `rounded-xl border border-border/60 bg-card/70 p-lg shadow-lg backdrop-blur-md` |
| Nama kota | `text-xs font-medium tracking-wide uppercase text-muted-foreground` |
| Suhu | `text-5xl font-semibold tracking-tight text-primary tabular-nums sm:text-6xl` |
| Ikon | ukuran `size={48}`, `text-primary`, `aria-hidden="true"` |
| Keterangan | `text-sm text-muted-foreground` |

`tabular-nums` membuat semua angka punya lebar sama, sehingga suhu tidak "bergoyang" saat
berubah dari `9,1` ke `27,4`. Detail kecil yang membuat tampilan terasa tenang.

Ikon harus `aria-hidden="true"`, karena teks "Mendung" sudah menyampaikan hal yang sama.
Membiarkannya terbaca pembaca layar hanya menambah kebisingan.

Gunakan `formatNumber(current.temperature)` dan `formatNumber(current.precipitation)` dari
Langkah 3, jangan `toFixed` yang tersebar.

> **Jangan** memakai emoji sebagai ikon (☀️ 🌧️). MASTER.md melarangnya, dan tampilannya
> berbeda-beda di tiap sistem operasi.

✅ **Cek:** beri data contoh sementara di `App.tsx` (`temperature: 27.4`, `condition:
"Mendung"`, `weather_code: 3`, `precipitation: 0.4`). Semua nilai tampil, tidak ada
`undefined`, dan ikon muncul.

---

## 11. Langkah 7 — `DailyWeatherList.tsx`: tujuh hari

### Konsep

Daftar selalu berisi tepat tujuh item; backend sudah menjaminnya. Frontend **tidak perlu**
memotong atau mengurutkan ulang — kalau kamu mulai menambal di sini, berarti backend-nya
yang perlu diperbaiki.

### Kerjakan

Props: `days: DailyWeather[]`.

Gunakan `<ul>` dan `<li>`, dengan `key={day.date}`. **Jangan** memakai indeks array sebagai
`key`; tanggal lebih tepat karena unik dan tidak berubah.

```tsx
<ul className="grid grid-cols-2 gap-sm sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-7">
```

Setiap kartu berisi empat baris:

```text
┌─────────────┐
│ Jum, 20 Nov │ ← 12px, muted
│    [ikon]   │ ← ikon 24px, primary
│  29° / 21°  │ ← max tebal, min muted
│  6,2 mm     │ ← ikon Droplets + angka
└─────────────┘
```

| Bagian | Kelas inti |
| --- | --- |
| Bingkai | `rounded-xl border border-border bg-card/70 p-md shadow-sm backdrop-blur-sm` |
| Tanggal | `text-xs font-medium text-muted-foreground` |
| Suhu maks | `text-base font-semibold text-foreground` |
| Suhu min | `text-base text-muted-foreground` |
| Curah hujan | `text-xs text-muted-foreground` |

Grid 2 kolom di ponsel, 7 kolom di layar lebar. Jangan membuat satu baris panjang yang
memaksa pengguna menggeser ke samping — MASTER.md melarang gulir horizontal di ponsel.

Beri judul bagian yang tidak terlihat atau terlihat, misalnya `<h2 className="text-sm
font-semibold">Tujuh hari terakhir</h2>`. "Tujuh hari terakhir" lebih jujur daripada
"Riwayat", karena hari ini memang tidak termasuk.

✅ **Cek:** dengan data contoh berisi 7 tanggal berurutan, muncul 7 kartu, urut dari yang
paling lama ke terbaru, dan tidak ada peringatan `key` di konsol browser.

---

## 12. Langkah 8 — `WeatherApp.tsx`: menyatukan semuanya

### Konsep

Ini satu-satunya komponen yang tahu "sedang terjadi apa". Ia memegang tiga state:

| State | Tipe awal | Arti |
| --- | --- | --- |
| `report` | `WeatherReport \| null` | Hasil terakhir yang berhasil |
| `loading` | `boolean` | Sedang menunggu backend |
| `error` | `string \| null` | Pesan kegagalan terakhir |

Empat keadaan tampilan diturunkan dari tiga state itu — tidak perlu state keempat:

| Kondisi | Yang tampil |
| --- | --- |
| `loading` | Form (tombol redup) + "Mencari cuaca…" + ikon berputar |
| `error` | Form + kotak pesan kesalahan |
| `report` ada | Form + kartu saat ini + daftar tujuh hari |
| semuanya kosong | Form + ajakan singkat ("Cari kota untuk memulai") |

### Kerjakan

```text
WeatherApp
  ├─ state: report, loading, error
  ├─ handleSearch(city)
  │    ├─ setLoading(true); setError(null)
  │    ├─ try  → fetchWeather(city) → setReport(...)
  │    ├─ catch → setError(pesan)
  │    └─ finally → setLoading(false)
  ├─ render WeatherSearchForm  (onSearch, loading)
  ├─ render error?  <p role="alert">
  └─ render report? CurrentWeatherCard + DailyWeatherList
```

Tiga hal yang mudah salah:

**a. `finally`, bukan dua `setLoading(false)`.** Kalau kamu menaruh `setLoading(false)` di
akhir `try` saja, jalur `catch` akan meninggalkan tombol redup selamanya.

**b. Jangan kosongkan `report` saat memulai pencarian baru.** Kalau dikosongkan, kartu
berkedip hilang lalu muncul. Biarkan hasil lama tampil sampai hasil baru siap; cukup
tampilkan indikator memuat. Ini yang membuat aplikasi terasa cepat.

**c. Tombol nonaktif selama memuat.** Ini cara termurah mencegah dua permintaan berjalan
bersamaan dan saling menimpa. Kalau nanti kamu ingin tetap mengizinkan pencarian beruntun,
baru pakai `AbortController`; untuk versi ini, menonaktifkan tombol sudah cukup.

Pesan error:

```tsx
<p role="alert" className="rounded-lg border border-destructive/30 bg-destructive/10 px-md py-sm text-sm text-destructive">
```

`role="alert"` membuat pembaca layar langsung membacakan pesan itu. Tanpa ini, pengguna
tunanetra tidak tahu pencariannya gagal.

Bungkus area hasil dengan `aria-live="polite"` dan `aria-busy={loading}` supaya perubahan
diumumkan tanpa memotong apa yang sedang dibaca.

✅ **Cek:** empat keadaan tampil sesuai tabel di atas:
1. Awal: ajakan singkat.
2. Tekan Cari: tombol redup, teks "Mencari cuaca…".
3. Sukses: kartu dan 7 hari muncul.
4. Ketik `zzzzz`: kotak merah berisi pesan dari backend, hasil lama tetap ada.

---

## 13. Langkah 9 — `App.tsx`: kerangka halaman

### Konsep

`App` hanya menyediakan **kerangka**: latar, lebar maksimum, judul, dan tempat untuk
`WeatherApp`. Semua logika sudah tinggal di dalam `WeatherApp`, jadi `App` tetap bisa
dibaca dalam satu kali lihat.

### Kerjakan

Ganti isi `src/App.tsx` yang masih scaffold. Strukturnya:

```text
┌──────────────────────────────────────────────┐
│ Weather Search                ← h1, primary   │
│ Cuaca saat ini dan tujuh hari terakhir        │
├──────────────────────────────────────────────┤
│ WeatherSearchForm                             │
│ (pesan error, kalau ada)                      │
│ CurrentWeatherCard                            │
│ "Tujuh hari terakhir"                         │
│ DailyWeatherList                              │
└──────────────────────────────────────────────┘
```

Kelas kerangka:

```tsx
<main className="mx-auto flex min-h-screen w-full max-w-3xl flex-col gap-lg px-md py-2xl">
```

`max-w-3xl` menjaga baris tidak terlalu panjang di monitor lebar; `px-md` memberi napas di
ponsel. `main.tsx` **tidak perlu diubah** — ia sudah memasang `StrictMode` dan mengimpor
`index.css`.

> **Tentang `StrictMode`:** di mode pengembangan, React sengaja menjalankan beberapa hal
> dua kali untuk menemukan efek samping yang salah. Kalau kamu melihat dua permintaan di
> tab Network, itu bukan bug. Jangan mematikan `StrictMode` untuk "memperbaikinya".

✅ **Cek:** `npm run dev`, lalu buka halaman di lebar 375px (DevTools → mode ponsel).
Tidak ada gulir horizontal, judul tidak terpotong, form tetap bisa dipakai.

---

## 14. Langkah 10 — uji empat skenario

Bukan cukup satu kota yang berhasil. Uji semuanya, karena tiap cabang kode baru terbukti
saat dipakai.

| # | Skenario | Cara | Yang harus terjadi |
| --- | --- | --- | --- |
| 1 | Sukses | Cari `Bandung` | Kartu + 7 hari, tanpa pesan error |
| 2 | Tidak ditemukan | Cari `zzzzzz` | Kotak error berisi pesan 404 dari backend |
| 3 | Input tidak valid | Cari `a` (satu huruf) | Pesan "Nama kota tidak valid…", bukan layar putih |
| 4 | Backend mati | Hentikan Uvicorn, lalu cari kota | Pesan "Backend tidak bisa dihubungi…", bukan crash |

Untuk skenario 4, perhatikan: browser akan mencatat error jaringan di konsol. Itu wajar.
Yang penting **halaman tetap hidup** dan pesanmu muncul.

Uji juga dua hal yang tidak terlihat:

- **Keyboard saja:** Tab dari awal halaman. Fokus harus terlihat di input dan tombol.
  Tekan Enter di input — pencarian berjalan.
- **Reduced motion:** aktifkan "prefers-reduced-motion" di DevTools → Rendering. Tombol
  tidak lagi bergerak naik-turun saat disentuh kursor.

Checklist kesesuaian dengan requirements §16.6:

- [ ] Form menerima nama kota atau daerah (FR-01)
- [ ] Respons berhasil menampilkan cuaca saat ini (FR-05)
- [ ] Respons berhasil menampilkan tujuh ringkasan **sebelum hari ini** (FR-06/07/08)
- [ ] Respons gagal menampilkan pesan yang sesuai (FR-09/10)
- [ ] Hanya memanggil `/api/weather?city=...`, tidak ada alamat absolut di kode

---

## 15. Langkah 11 — sebelum bilang selesai

### Perintah wajib

```bash
cd frontend
npm run lint          # oxlint
npx prettier --write .
npm run build         # tsc -b && vite build
```

`npm run build` adalah pemeriksaan terpenting: ia menjalankan pemeriksaan tipe TypeScript
**dan** build produksi. Kalau ini lulus, tidak ada `undefined` yang lolos tanpa peringatan.

`npm run lint` memakai **oxlint** (bawaan template Vite terbaru), bukan ESLint. Jangan
menambahkan `eslint.config.js`; itu hanya membuat dua alat saling bertengkar.

### Checklist desain (dari MASTER.md)

- [ ] Tidak ada emoji sebagai ikon; semua ikon dari Lucide
- [ ] Semua yang bisa diklik punya `cursor-pointer`
- [ ] Hover memakai transisi 150–300ms, bukan perubahan mendadak
- [ ] Teks kontras minimal 4,5:1 (terutama teks muted di atas kartu putih)
- [ ] Fokus keyboard terlihat
- [ ] `prefers-reduced-motion` dihormati (`motion-reduce:*`)
- [ ] Diuji di 375px, 768px, dan 1440px
- [ ] Tidak ada gulir horizontal di ponsel
- [ ] Tidak ada konten tertutup elemen tetap

### Urutan commit

1. `feat: tipe kontrak WeatherReport untuk frontend`
2. `feat: pemetaan kode cuaca ke ikon Lucide`
3. `feat: format tanggal dan angka Indonesia`
4. `feat: client fetch ke /api/weather dengan penanganan error`
5. `feat: form pencarian kota`
6. `feat: kartu cuaca saat ini`
7. `feat: daftar tujuh hari`
8. `feat: WeatherApp menyatukan state dan tampilan`
9. `style: rapikan halaman dengan token design system`

---

## Lampiran A — peta istilah

| Istilah | Arti satu kalimat |
| --- | --- |
| JSX | Tulisan mirip HTML di dalam JavaScript, diubah React menjadi elemen layar |
| Komponen | Fungsi yang mengembalikan JSX; nama wajib huruf besar |
| Props | Data yang dikirim dari komponen induk ke anak, hanya ke bawah |
| State | Data milik komponen yang perubahannya membuat layar digambar ulang |
| `useState` | Fungsi React yang mengembalikan nilai state dan fungsi pengubahnya |
| Render | Proses React menjalankan ulang komponen untuk memperbarui layar |
| Kontrak | Bentuk data yang disepakati dua program; di sini `WeatherReport` |
| `Promise` | Janji bahwa hasil akan datang nanti, berhasil atau gagal |
| `async`/`await` | Cara menulis kode asinkron seolah berurutan |
| Proxy | Penerus permintaan dari `/api` di Vite ke backend `:8000` |
| Token | Variabel warna, jarak, dan bayangan yang menjadi sumber kebenaran desain |
| `aria-live` | Penanda bahwa perubahan di area itu perlu diumumkan pembaca layar |

## Lampiran B — rujukan

**Internal**

- [`../acuan/requirements.md`](../acuan/requirements.md) — §16 rancangan frontend dan
  kriteria penerimaan
- [`../../design-system/weather-search/MASTER.md`](../../design-system/weather-search/MASTER.md)
  — warna, tipografi, jarak, spesifikasi komponen, checklist desain
- [`../acuan/oop-dan-teknologi.md`](../acuan/oop-dan-teknologi.md) — alur data dari sisi
  backend
- [`../acuan/setup.md`](../acuan/setup.md) — alasan tooling dan token Tailwind
- [`../../AGENTS.md`](../../AGENTS.md) — batas arsitektur dan aturan penamaan
- [`backend.md`](backend.md) — panduan backend yang menghasilkan data ini

**Resmi**

- React — Belajar: <https://react.dev/learn>
- React — `useState`: <https://react.dev/reference/react/useState>
- TypeScript — Everyday Types: <https://www.typescriptlang.org/docs/handbook/2/everyday-types.html>
- Tailwind CSS v4 — Theme variables: <https://tailwindcss.com/docs/theme>
- Vite — Server options (proxy): <https://vite.dev/config/server-options>
- MDN — `fetch`: <https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch>
- MDN — `Intl.DateTimeFormat`:
  <https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/DateTimeFormat>
- Lucide — Ikon: <https://lucide.dev/icons/>

## Lampiran C — struktur akhir

```text
frontend/src/
├── App.tsx                     ← kerangka halaman
├── main.tsx                    ← sudah jadi, jangan diubah
├── index.css                   ← token @theme, sudah jadi
├── types/
│   └── weather.ts              ← kontrak WeatherReport
├── lib/
│   ├── api.ts                  ← fetch + ApiError
│   ├── format.ts               ← tanggal & angka Indonesia
│   └── weather-icon.ts         ← kode WMO → ikon Lucide
└── components/
    ├── WeatherApp.tsx
    ├── WeatherSearchForm.tsx
    ├── CurrentWeatherCard.tsx
    └── DailyWeatherList.tsx
```

## Lampiran D — kalau mentok

1. **Baca error dari baris pertama yang menyebut berkasmu.** Pesan TypeScript panjang,
   tetapi intinya di akhir: "Type 'X' is not assignable to type 'Y'".
2. **`undefined` di layar hampir selalu nama field salah.** Bandingkan dengan JSON asli di
   tab Network, bukan dengan ingatan. `daily_weather` ≠ `daily_history`, `temp_max` ≠
   `max_temp`.
3. **Layar kosong tanpa error?** Periksa konsol browser. Biasanya ada satu error yang
   menghentikan seluruh render, misalnya ikon yang tidak ada atau `import type` yang lupa.
4. **Halaman HTML, bukan JSON, saat memanggil `/api`?** Proxy mati atau backend mati.
   Pastikan `vite.config.ts` tidak diubah dan Uvicorn masih berjalan.
5. **Kecilkan masalah.** Uji satu berkas lewat `console.log`, bukan seluruh aplikasi. Kalau
   `fetchWeather` sudah mengembalikan objek, masalahnya di komponen, bukan di jaringan.

### Data sementara kalau backend belum selesai

Hanya untuk berlatih tampilan. **Jangan di-commit**, dan hapus sebelum menyerahkan tugas —
data contoh tidak boleh tampil seolah-olah data nyata.

Buat `frontend/public/contoh-bandung.json` berisi satu `WeatherReport` dengan tujuh entri
`daily_weather`. Lalu sementara ubah satu baris di `api.ts`:

```ts
const response = await fetch('/contoh-bandung.json')
```

Setelah backend siap, kembalikan ke `/api/weather?city=...` dan hapus berkas JSON itu.
Kalau kamu lupa, aplikasi akan menampilkan Bandung untuk kota apa pun — bug yang
menyesatkan.
