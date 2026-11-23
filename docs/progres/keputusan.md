# Keputusan

Hal yang sengaja belum diputuskan, supaya tidak dikira terlupa. Hapus barisnya
setelah keputusan diambil, dan pindahkan alasannya ke catatan langkah terkait.

## Ditunda

| Hal | Pilihan yang terbuka | Kapan diputuskan |
| --- | --- | --- |
| letak pemetaan `weather_code → condition` | satu modul khusus vs fungsi di model | saat masuk `clients/`/`services/`; `AGENTS.md` aturan 3 melarang duplikasi |
| isi `models/__init__.py` | impor ringkas 4 model | setelah keempat model ada, kalau tidak → `ImportError` |
| `get_info()` di tiap model | tambah vs lewati | hanya kalau ada pemakai (REQUIREMENTS menyebut "jika diperlukan") |
| batasan `Field(...)` | mis. nama tidak boleh kosong | setelah semua model berjalan |
| penutupan `httpx.Client` | dibiarkan terbuka vs ditutup lewat `lifespan` FastAPI | saat `main.py` dirakit (langkah 10); untuk sekarang diterima terbuka |

## Sudah diputuskan

| Keputusan | Alasan |
| --- | --- |
| nama field mengikuti kontrak JSON (`name`, bukan `nama`) | dipakai Open-Meteo dan frontend; mengganti nama = `undefined` di UI |
| `weather_code: int` | tabel pemetaan `{61: "Hujan"}` butuh kunci angka; `str` → `KeyError` atau teks salah tanpa error |
| `latitude`/`longitude`: `float` | dikirim ke API sebagai angka, dipakai berhitung |
| `models/__init__.py` dibiarkan kosong | impor ke model yang belum ada → `ImportError` |
| tanpa `__init__` tulisan sendiri | `BaseModel` sudah menyediakan, plus validasi |
| `date: dt.date` (bukan `str`) | tanggal mustahil tertolak, selisih hari bisa dihitung; JSON tetap ISO |
| `daily_history` sebagai nama field | kontrak `AGENTS.md` aturan 5 dan `requirements.md` §8.6 |
