# Dokumentasi Weather Search

Indeks isi `docs/`. Status pengerjaan **tidak** ditulis di sini — tempatnya di
[`progres/README.md`](progres/README.md).

## Struktur

| Folder | Isi | Untuk siapa |
| --- | --- | --- |
| `panduan/` | Langkah bertahap per sisi aplikasi (backend, nanti frontend) | Yang sedang mengerjakan |
| `acuan/` | Dokumen yang dibaca berulang: persyaratan, rancangan OOP, alasan tooling | Semua orang |
| `aset/` | Berkas biner: diagram draw.io, PNG, PDF/PPTX presentasi | Laporan & presentasi |
| `progres/` | Catatan kemajuan dan pelajaran per berkas kerja | Pemilik proyek + pendamping |

## Peta dokumen

| Dokumen | Kapan dibuka |
| --- | --- |
| [`panduan/backend.md`](panduan/backend.md) | **Mulai di sini.** Urutan membangun backend, dari model sampai tes |
| [`panduan/frontend.md`](panduan/frontend.md) | Urutan membangun frontend: diagram hubungan berkas, tipe, fetch, komponen, sampai uji empat skenario |
| [`panduan/deploy-vercel.md`](panduan/deploy-vercel.md) | Deploy frontend + backend ke satu project Vercel (Services) |
| [`panduan/pembuktian-oop-crud.md`](panduan/pembuktian-oop-crud.md) | Screenshot carbon-now-cli untuk membuktikan OOP dan CRUD ke dosen |
| [`../frontend/AGENTS.md`](../frontend/AGENTS.md) | **Kontrak kerja frontend.** Yang diserahkan ke orang/AI lain yang akan menambah komponen; aturan wajib + peta berkas + definisi selesai |
| [`acuan/requirements.md`](acuan/requirements.md) | Saat butuh nomor FR/NFR, aturan data, atau ruang lingkup |
| [`acuan/requirements-crud.md`](acuan/requirements-crud.md) | Saat mengerjakan CRUD daftar pantau: skema, endpoint, status kode, aturan penyimpanan |
| [`acuan/oop-dan-teknologi.md`](acuan/oop-dan-teknologi.md) | Saat butuh class diagram, alur runtime, atau penjelasan konsep OOP |
| [`acuan/setup.md`](acuan/setup.md) | Saat bertanya "kenapa scaffold-nya begini" |
| [`progres/README.md`](progres/README.md) | Saat ingin tahu apa yang sudah dan belum selesai |
| [`aset/weathertrack.drawio`](aset/weathertrack.drawio) | Sumber diagram; tiga halaman: **Backend**, **Frontend**, **CRUD (v1.1)** |
| `aset/weathertrack.png`, `aset/weathertrack-Frontend.drawio.png`, `aset/weathertrack-CRUD.png` | Hasil ekspor tiap halaman, dipakai di laporan dan presentasi |
| `aset/pembuktian-oop-crud/` | Screenshot kode (carbon-now-cli) sebagai bukti implementasi OOP dan CRUD |
| `aset/KEL4 OOP.pdf` + `.pptx` | Bahan presentasi kelompok |

### Mengekspor ulang diagram

Ubah `.drawio` di aplikasi draw.io, simpan, lalu ekspor halaman yang berubah:

```bash
# --page-index DIHITUNG DARI 1: 1 = Backend, 2 = Frontend, 3 = CRUD (v1.1)
drawio -x -f png --page-index 1 -o docs/aset/weathertrack.png docs/aset/weathertrack.drawio --scale 2
drawio -x -f png --page-index 2 -o docs/aset/weathertrack-Frontend.drawio.png docs/aset/weathertrack.drawio --scale 2
drawio -x -f png --page-index 3 -o docs/aset/weathertrack-CRUD.png docs/aset/weathertrack.drawio --scale 2
```

Kalau nomor halaman tertukar, hasilnya adalah halaman lain tanpa pesan error — jadi
buka PNG hasilnya sebelum menyimpannya ke laporan.

## Aturan penempatan

Berkas baru di `docs/` mengikuti aturan berikut, supaya folder ini tidak berubah jadi
gudang:

1. **Satu sisi aplikasi = satu berkas panduan.** Backend di `panduan/backend.md`,
   frontend di `panduan/frontend.md`. Jangan menambah panduan ketiga untuk hal yang
   masih bagian dari salah satunya; tambahkan bagian di berkas yang ada.
2. **Yang dibaca berulang masuk `acuan/`**, yang dibaca berurutan sekali masuk
   `panduan/`. Persyaratan dan rancangan tidak boleh punya urutan langkah.
3. **Berkas biner ke `aset/`.** Jangan menaruh PDF/PPTX/PNG di akar `docs/`.
4. **Nama berkas huruf kecil dengan tanda hubung** (`kebab-case`), berekstensi `.md`.
   Nama seperti `REQUIREMENTS-1.md` atau `PANDUAN-BACKEND.md` tidak dipakai lagi karena
   huruf besar dan nomor versi membuat tautan cepat rusak dan sulit diurutkan.
5. **Status bukan isi dokumen.** Jangan menulis "sudah selesai" di `panduan/` atau
   `acuan/`; kemajuan hanya di `progres/`.
6. **Setiap berkas baru didaftarkan di dua tempat:** tabel di atas, dan tabel dokumen di
   [`../README.md`](../README.md) kalau berkas itu relevan bagi orang luar.
