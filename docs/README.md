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
| [`acuan/requirements.md`](acuan/requirements.md) | Saat butuh nomor FR/NFR, aturan data, atau ruang lingkup |
| [`acuan/oop-dan-teknologi.md`](acuan/oop-dan-teknologi.md) | Saat butuh class diagram, alur runtime, atau penjelasan konsep OOP |
| [`acuan/setup.md`](acuan/setup.md) | Saat bertanya "kenapa scaffold-nya begini" |
| [`progres/README.md`](progres/README.md) | Saat ingin tahu apa yang sudah dan belum selesai |
| `aset/weathertrack.drawio` + `.png` | Saat memperbarui diagram |
| `aset/KEL4 OOP.pdf` + `.pptx` | Bahan presentasi kelompok |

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
