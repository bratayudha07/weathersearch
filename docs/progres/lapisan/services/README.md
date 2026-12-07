# Lapisan `services/`

Tempat aturan bisnis: menerjemahkan `dict` mentah dari client menjadi objek model,
dan memutuskan jendela tanggal mana yang diambil.

## Status

| Berkas | Status | Catatan |
| --- | --- | --- |
| `weather_service.py` | ✅ | [weather-service](weather-service.md) — 7 Des 2026, uji API asli + `basedpyright` 0 error |
| `watchlist_service.py` | ✅ | [watchlist-service](watchlist-service.md) — v1.1 |
| `comparison_service.py` | ✅ | [comparison-service](comparison-service.md) — 7 Des 2026, endpoint terhubung |

## Aturan lapisan

- Tidak boleh FastAPI, `HTTPException`, atau `httpx`.
- Client **disuntikkan** lewat constructor, tidak dibuat di dalam method.
  Ini yang membuat tes tanpa internet mungkin dilakukan.
- Melempar `LocationNotFoundError` (kota tidak ada) atau `WeatherAPIError`
  (penyedia gagal). Tidak menelan exception diam-diam.
- **Tidak pernah** mengembalikan data contoh ketika API gagal.

## Metode

### `__init__(self, api_client)`

Menerima client dari luar, tidak membuatnya sendiri:

```python
def __init__(self, api_client) -> None:
    self._api_client = api_client
```

Kenapa bukan `self._api_client = WeatherAPIClient()`? Karena tes nanti memberi client
palsu yang menjawab tanpa internet. Satu baris ini yang membuat lapisan ini bisa diuji.

### `get_weather_report(self, city: str) -> WeatherReport`

Satu-satunya method publik.

| Aspek | Isi |
| --- | --- |
| Masukan | nama kota, sudah divalidasi bentuknya oleh controller |
| Keluaran | objek `WeatherReport`, bukan `dict` |
| Gagal | `LocationNotFoundError` (kota tidak ada) atau `WeatherAPIError` (penyedia gagal / data tidak lengkap) |
| Tidak pernah | mengembalikan `None` atau data contoh ketika gagal |

## Enam tahap `get_weather_report(city)`

| Tahap | Yang dilakukan | Yang bisa salah |
| --- | --- | --- |
| 1 | `search_location(city)` | hasil kosong -> `LocationNotFoundError` |
| 2 | bentuk `Location` | nama field beda |
| 3 | `get_current_weather` -> `CurrentWeather` | `temperature_2m` lupa dipetakan |
| 4 | hitung jendela tanggal | memakai tanggal server, bukan zona waktu lokasi |
| 5 | `get_historical_weather` -> 7 `DailyWeather` | `zip` salah, jumlah hari bukan 7 |
| 6 | susun `WeatherReport` | Pydantic menolak |

## Tiga yang paling sering salah

1. **Jendela tanggal ikut zona waktu lokasi.** `dt.datetime.now(ZoneInfo(tz)).date()`,
   bukan `dt.date.today()`. Bentuknya: `start = hari ini - 7`, `end = hari ini - 1`.
2. **`zip` mengambil kolom, bukan baris.** Archive API mengirim lima array paralel;
   elemen ke-*i* milik hari yang sama.
3. **Bungkus kegagalan bentuk data.** `ValidationError` / `KeyError` diubah menjadi
   `WeatherAPIError`, jangan dibiarkan jadi 500 tanpa pesan.

## Pemetaan kode cuaca

Pemetaan `weather_code -> condition` ada di satu modul:
`backend/src/weather_search/weather_codes.py`. Service cuaca memakainya untuk cuaca
saat ini dan riwayat; model tidak menyimpan tabel WMO. Kode lengkapnya ada di
[weather-service](weather-service.md) bagian **Kode penuh**.
