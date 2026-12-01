# Halaman Perbandingan — override untuk MASTER.md

> **LOGIC:** Berkas ini menimpa [`MASTER.md`](../MASTER.md) hanya untuk bagian daftar
> pantau dan tabel perbandingan. Warna, tipografi, dan token tetap milik MASTER.
> Yang berubah di sini: tata letak, spesifikasi tabel, dan keadaan (state) yang belum
> dibahas MASTER.

**Halaman:** `App` → bagian "Kota pantau" + "Perbandingan cuaca"
**Ditambahkan:** versi 1.1 (CRUD daftar pantau)
**Sumber keputusan:** [`docs/acuan/requirements-crud.md`](../../../docs/acuan/requirements-crud.md)

---

## 1. Kenapa satu halaman, bukan rute baru

Proyek ini belum memakai React Router, dan menambahkannya hanya untuk dua bagian berarti
satu dependency baru, satu konsep baru (`<BrowserRouter>`, `<Link>`), dan satu tempat
baru yang bisa salah. Karena itu daftar pantau dan tabel perbandingan menjadi **bagian
kedua pada halaman yang sama**, di bawah pencarian.

Akibat yang harus dijaga: halaman menjadi panjang. Karena itu bagian perbandingan selalu
memberi judul yang terlihat (`<h2>`), supaya pengguna bisa melompat dengan navigasi
heading pembaca layar.

## 2. Susunan halaman

```text
┌──────────────────────────────────────────────────────────┐
│  Weather Search                              ← h1        │
│  Cuaca saat ini dan tujuh hari terakhir                  │
├──────────────────────────────────────────────────────────┤
│  [ WeatherSearchForm ]                                   │
│  [ pesan error pencarian ]                               │
│  [ CurrentWeatherCard ]                                  │
│  [ DailyWeatherList ]                                    │
├──────────────────────────────────────────────────────────┤
│  Kota pantau                                 ← h2        │
│  Pantau sampai lima kota, lalu bandingkan dalam satu tabel│
│  [ input kota ] [ Tambah ]                               │
│  [ pesan batas / pesan sukses ]                          │
│  [ WatchlistPanel: daftar kota + ubah + hapus ]          │
├──────────────────────────────────────────────────────────┤
│  Perbandingan cuaca                          ← h2        │
│  [ ComparisonTable ]                                     │
└──────────────────────────────────────────────────────────┘
```

Lebar halaman naik dari `max-w-3xl` ke `max-w-5xl` **hanya** karena tabel butuh ruang.
Teks paragraf tetap dibatasi: bungkus teks penjelas dengan `max-w-prose`.

## 3. Panel "Kota pantau"

### 3.1 Bentuk

```text
┌──────────────────────────────────────────────────────────┐
│  Kota pantau                                             │
│  Pantau sampai lima kota, lalu bandingkan dalam satu     │
│  tabel.                                                  │
│                                                          │
│  [ Bandung                                    ] [Tambah] │
│                                                          │
│  ┌────────────────────────────────────────────────────┐  │
│  │ Bandung · Indonesia            [Ubah] [Hapus]      │  │
│  │ "Kota asal"                                        │  │
│  ├────────────────────────────────────────────────────┤  │
│  │ Surabaya · Indonesia           [Ubah] [Hapus]      │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
```

### 3.2 Aturan visual

| Bagian | Kelas inti | Alasan |
| --- | --- | --- |
| Bingkai panel | `rounded-xl border border-border bg-card/70 p-lg shadow-md backdrop-blur-md` | sama dengan kartu cuaca; satu bahasa bentuk |
| Judul panel | `text-lg font-semibold text-foreground` | `<h2>`, bukan `<h3>` — pencarian sudah memakai `h1` |
| Teks bantuan | `text-sm text-muted-foreground` | kontras 4,5:1, jangan pakai `text-muted` mentah |
| Baris daftar | `flex items-center justify-between gap-md border-t border-border py-sm` | garis pemisah, bukan kotak bertumpuk |
| Nama kota | `font-medium text-foreground` | informasi utama baris |
| Negara | `text-sm text-muted-foreground` | informasi pendukung |
| Label pilihan | `text-xs text-muted-foreground` | hanya muncul kalau diisi |
| Tombol "Ubah" | `border-border text-foreground hover:bg-muted cursor-pointer rounded-lg border px-sm py-xs text-sm transition-colors duration-200` | aksi sekunder, bukan utama |
| Tombol "Hapus" | `text-destructive hover:bg-destructive/10 cursor-pointer rounded-lg px-sm py-xs text-sm transition-colors duration-200` | bahaya ditandai warna **dan** teks, bukan warna saja |

Ikon dari Lucide, ukuran `size={16}`, `aria-hidden="true"` karena selalu didampingi teks:
`Pencil` untuk Ubah, `Trash2` untuk Hapus, `Plus` untuk Tambah.

### 3.3 Alur ubah dan hapus tanpa modal

Modal memerlukan focus trap, `aria-modal`, penanganan Escape, dan pengembalian fokus.
Itu empat hal yang mudah salah dan sulit diuji pemula. Karena itu:

**Ubah** — baris berubah menjadi mode sunting di tempat:

```text
┌──────────────────────────────────────────────────────────┐
│ Bandung · Indonesia                                      │
│ [ Kota asal                        ] [Simpan] [Batal]    │
└──────────────────────────────────────────────────────────┘
```

- Hanya satu baris boleh dalam mode sunting. Menyunting baris lain menutup yang lama.
- `Simpan` mengirim `PATCH`, `Batal` mengembalikan nilai lama tanpa memanggil backend.
- Enter di input = Simpan; Escape = Batal. Ini yang diharapkan pengguna keyboard.

**Hapus** — konfirmasi dua langkah di baris yang sama:

```text
│ Bandung · Indonesia     Hapus kota ini? [Ya, hapus] [Batal] │
```

- Langkah pertama mengubah tombol menjadi pertanyaan. Tidak ada dialog.
- `Ya, hapus` mengirim `DELETE`; `Batal` mengembalikan tombol semula.
- Tombol konfirmasi tetap `text-destructive` dan diberi `aria-describedby` ke nama kota,
  supaya pembaca layar menyebut kota mana yang akan dihapus.

Alasan memilih pola ini: tetap memenuhi aturan "konfirmasi sebelum menghapus" dari
pedoman UX, tanpa menambah komponen modal yang belum ada di proyek.

## 4. Tabel perbandingan

### 4.1 Kolom

| # | Kolom | Isi | Rata | Alasan |
| --- | --- | --- | --- | --- |
| 1 | Kota | `label ?? city`, negara di bawahnya | kiri | pembeda utama baris |
| 2 | Suhu | `formatNumber(temperature)` + `°C` | kanan | angka dibandingkan per kolom |
| 3 | Hujan | `formatNumber(precipitation)` + `mm` | kanan | sama |
| 4 | Kondisi | ikon + `condition` | kiri | teks, bukan angka |
| 5 | Status | kosong, atau penanda gagal | kiri | hanya terisi saat gagal |

Lima kolom sudah cukup untuk membandingkan. Rata-rata tujuh hari **tidak** dimasukkan:
itu perhitungan baru yang tidak diminta, dan menambah satu lagi tempat aturan bisa
berbeda dengan backend.

### 4.2 Markup wajib

```html
<table>
  <caption>Perbandingan cuaca kota pantau</caption>
  <thead>
    <tr>
      <th scope="col">Kota</th>
      <th scope="col" class="text-right">Suhu</th>
      ...
```

- `<caption>` selalu ada. Boleh `sr-only` kalau judul visual sudah cukup, tetapi jangan
  dihilangkan: pembaca layar memakai caption untuk menyebut tabel ini apa.
- `<th scope="col">` di kepala, `<th scope="row">` untuk nama kota di setiap baris.
  Tanpa `scope`, pembaca layar menebak dan sering salah.
- `<tbody>` wajib. Tanpa itu, beberapa pembaca layar membacakan seluruh tabel sebagai
  satu blok.

### 4.3 Aturan visual

| Bagian | Kelas inti |
| --- | --- |
| Pembungkus gulir | `overflow-x-auto rounded-xl border border-border bg-card/70 shadow-md` |
| Tabel | `w-full min-w-[34rem] border-collapse text-sm` |
| Kepala kolom | `text-muted-foreground border-b border-border px-md py-sm text-left text-xs font-medium tracking-wide uppercase` |
| Sel | `border-b border-border px-md py-sm align-middle` |
| Baris | `hover:bg-muted/60 transition-colors duration-150` |
| Angka | `text-right tabular-nums` |
| Baris gagal | `bg-destructive/10 text-destructive` |
| Penanda gagal | ikon `TriangleAlert` + teks "Gagal diambil" |

`tabular-nums` penting di sini lebih dari di kartu: angka yang tidak rata membuat kolom
suhu terlihat bergerigi saat dibandingkan naik-turun.

### 4.4 Penyimpangan sadar dari MASTER

MASTER melarang gulir horizontal di ponsel. Tabel empat kolom tidak mungkin muat di
375px tanpa memotong informasi. Penyelesaiannya:

- gulir horizontal **hanya di dalam** kotak tabel (`overflow-x-auto`), bukan di halaman;
- pembungkusnya diberi `role="region"`, `aria-label="Tabel perbandingan"`, dan
  `tabindex="0"` supaya pengguna keyboard bisa menggesernya dengan tombol panah;
- `min-w-[34rem]` menjaga kolom tidak gepeng, bukan memaksa lebar layar.

Ini pengecualian yang disengaja dan dicatat, bukan kelalaian. Alternatif "tabel menjadi
kartu di ponsel" ditolak karena menuntut dua susunan markup untuk satu data, dan pemula
akan menghabiskan waktu menyamakan keduanya.

## 5. Keadaan (state) yang wajib ada

Tabel dan panel punya keadaan yang berbeda dari pencarian. Jangan hanya menulis cabang
"berhasil".

| Keadaan | Panel pantau | Tabel |
| --- | --- | --- |
| Memuat awal | kerangka 2 baris, `aria-busy="true"` | 3 baris kerangka, `aria-busy="true"` |
| Kosong | "Belum ada kota pantau. Tambahkan kota untuk mulai membandingkan." | tabel **tidak** dirender; cukup ajakan yang sama |
| Ada isi | daftar baris | baris sesuai jumlah kota |
| Sebagian gagal | — | baris gagal ditandai, baris lain tetap tampil |
| Semua gagal | — | `role="alert"` di atas tabel: "Sebagian data gagal diambil." |
| Batas tercapai | input + tombol nonaktif, teks "Maksimal 5 kota" | — |
| Aksi berhasil | pesan singkat `role="status"`: "Bandung ditambahkan." | — |
| Aksi gagal | pesan `role="alert"` di atas daftar | — |

Kerangka memuat memakai `animate-pulse`, dan **wajib** dimatikan dengan
`motion-reduce:animate-none`.

## 6. Aksesibilitas

- Setiap tombol ikon-saja dilarang di halaman ini. Semua aksi memakai ikon **dan** teks.
- Fokus terlihat di semua elemen yang bisa diklik: `focus-visible:ring-3
  focus-visible:ring-ring/40 focus-visible:outline-none`.
- Perubahan jumlah kota diumumkan lewat `role="status"`, bukan hanya perubahan visual.
- Baris yang gagal tidak boleh dibedakan hanya dengan warna: ada ikon dan teks.
- Input "Tambah kota" memakai `<label>` terlihat atau `sr-only`, bukan placeholder saja.
- Urutan heading: `h1` (Weather Search) → `h2` (Kota pantau) → `h2` (Perbandingan
  cuaca). Tidak ada `h3` yang melompat.

## 7. Larangan khusus halaman ini

- ❌ Emoji sebagai ikon (🌡️ 💧 🗑️) — pakai Lucide.
- ❌ Tabel dari `<div>` dengan `display: grid` — hilangkan semantik tabel.
- ❌ Menghapus tanpa konfirmasi.
- ❌ Mengosongkan seluruh tabel ketika satu kota gagal.
- ❌ `alert()` untuk pesan sukses atau gagal.
- ❌ Menyembunyikan tombol hapus sampai baris di-hover — tidak bisa dipakai di layar
  sentuh dan tidak terjangkau keyboard.

## 8. Checklist sebelum dianggap selesai

- [ ] `<table>` dengan `<caption>`, `<thead>`, `<tbody>`, `scope` lengkap
- [ ] Gulir horizontal hanya di dalam pembungkus tabel, halaman tidak bergeser
- [ ] Pembungkus tabel bisa difokus keyboard (`tabindex="0"` + `role="region"`)
- [ ] Semua tombol punya `cursor-pointer` dan transisi 150–300ms
- [ ] Fokus keyboard terlihat di input, tombol, dan pembungkus tabel
- [ ] Baris gagal punya ikon + teks, bukan warna saja
- [ ] Keadaan kosong, memuat, sebagian gagal, dan batas 5 kota semuanya ada
- [ ] `motion-reduce` mematikan `animate-pulse`
- [ ] Diuji di 375px, 768px, dan 1440px
- [ ] Tidak ada emoji, tidak ada `alert()`
