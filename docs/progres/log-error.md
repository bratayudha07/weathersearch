# Log Error

Kesalahan nyata yang terjadi saat membangun. Hanya bertambah; jangan dihapus,
karena pola error cenderung berulang.

| Tanggal | Gejala | Sebab | Perbaikan |
| --- | --- | --- | --- |
| 19 Nov 2026 | `1 validation error for Location` → `nama` → `Field required`, padahal yang dikirim `name=` | field ditulis `nama: str` | samakan dengan kontrak: `name` |
| 19 Nov 2026 | `ModuleNotFoundError: No module named 'weather_search'` | perintah dijalankan dari repo root (tidak ada `pyproject.toml` di sana) | `cd backend` dulu |
| 21 Nov 2026 | `WeatherReport` memakai `daily_weather`, padahal kontrak menyebut `daily_history`; semua validasi tetap lolos | nama field tidak dicocokkan dengan `AGENTS.md` aturan 5 / `requirements.md` §8.6 | ganti jadi `daily_history` sebelum lapisan atas memakainya |
| 21 Nov 2026 | docstring menulis "Ringkasa" dan "Laporn"; `ruff` tetap bersih | salah ketik bukan error sintaks | dibetulkan manual |

## Pelajaran: error "Field required" yang menyesatkan

Pydantic mengabaikan field asing. Akibatnya salah ketik nama tidak muncul sebagai
"nama field tidak dikenal", tetapi sebagai `Field required` untuk field yang benar.
Baca pesan sampai baris alasan, jangan berhenti di judul.

Cara memastikan tanpa menebak:

```bash
uv run python -c "from weather_search.models.location import Location; print(list(Location.model_fields))"
```

## Pelajaran: `ModuleNotFoundError`

`uv run` hanya membaca proyek di direktori saat ini, tidak menelusuri folder induk.
Urutan pemeriksaan:

| # | Cek | Perintah | Kalau salah |
| --- | --- | --- | --- |
| 1 | folder | `pwd` | `cd backend` |
| 2 | venv terisi | `ls .venv` | `uv sync` |

Petunjuk tambahan: error menyebut `weather_search` (paket) berarti soal lokasi;
kalau menyebut `cannot import name 'Location'` berarti soal isi berkas.

## Pelajaran: `ruff` bersih bukan berarti benar

`ruff` memeriksa gaya dan sebagian kesalahan sintaks. Ia tidak tahu:

- nama field yang **seharusnya** dipakai (kontrak hanya ada di dokumen);
- salah ketik di docstring atau komentar;
- logika yang jalan tetapi salah.

Karena itu urutan pemeriksaan yang benar: baca kontrak → jalankan cek perilaku →
baru `ruff`. Urutan terbalik membuat "All checks passed!" terasa seperti jaminan
yang tidak pernah ia berikan.
