# Lapisan `models/`

Bentuk data aplikasi: apa itu lokasi, cuaca saat ini, satu hari riwayat, dan satu
laporan. Tidak ada logika jaringan dan tidak ada HTTP. Semua lapisan lain memakai
kosakata dari sini.

## Status

| Berkas | Status | Catatan |
| --- | --- | --- |
| `location.py` | ✅ | [location](location.md) |
| `current_weather.py` | ✅ | [current-weather](current-weather.md) |
| `daily_weather.py` | ✅ | [daily-weather](daily-weather.md) |
| `weather_report.py` | ✅ | [weather-report](weather-report.md) |
| `watchlist_item.py` | ✅ | [watchlist-item](watchlist-item.md) — v1.1 |
| `comparison_row.py` | ✅ | [comparison-row](comparison-row.md) — v1.1 |
| `__init__.py` | ✅ | [init](init.md) — re-export 6 model + `__all__` |

## Aturan lapisan

- Hanya Pydantic. `import httpx` di sini adalah bug (lihat `AGENTS.md`).
- Nama field = kontrak JSON yang dibaca frontend, bukan selera penulis.
- Aturan **bentuk** ditegakkan di sini (`Field(min_length=7, max_length=7)`).
  Aturan **bisnis** ("7 hari sebelum hari ini") milik `services/`.
- Tanpa `__init__` tulisan sendiri. Alasannya di [`../../konsep.md`](../../konsep.md).

## Tanpa method

Tidak ada satu pun method di lapisan ini. `get_info()` yang disebut
`docs/acuan/requirements.md` §8.3–8.5 sengaja belum dibuat karena belum ada pemakai.
Kalau nanti dibutuhkan, bentuknya method biasa:

```python
def get_info(self) -> str:
    return f"{self.name}, {self.country}"
```

Bukan `__init__`, dan bukan alasan untuk meninggalkan `BaseModel`.

## Keputusan bersama lapisan ini

| Keputusan | Alasan singkat |
| --- | --- |
| `latitude`/`longitude`: `float` | dikirim ke API sebagai angka dan dipakai berhitung |
| `date`: `dt.date` | tanggal mustahil tertolak, selisih hari bisa dihitung |
| `weather_code`: `int` | kunci tabel pemetaan harus angka |
| `condition`: `str` turunan | teks dipetakan di satu modul, bukan di model |
| `daily_history` (bukan `daily_weather`) | kontrak `AGENTS.md` aturan 5 |
| tanpa nilai default pada field wajib | wajib berarti wajib diisi |

## Urutan pengerjaan

`location` -> `current_weather` -> `daily_weather` -> `weather_report` ->
`__init__.py`. Dari paling sederhana ke paling bergantung.
