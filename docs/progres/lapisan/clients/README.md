# Lapisan `clients/`

Satu-satunya tempat `httpx` boleh muncul. Tugasnya: bicara HTTP ke Open-Meteo dan
mengembalikan `dict` mentah. Tidak tahu Pydantic, tidak tahu aturan bisnis.

## Status

| Berkas | Status | Catatan |
| --- | --- | --- |
| `weather_api_client.py` | ✅ | [weather-api-client](weather-api-client.md) — 3 method diuji ke API asli, `basedpyright` 0 warning |

## Prasyarat di luar lapisan ini

`backend/src/weather_search/exceptions.py` harus ada lebih dulu, karena client
mengimpor `WeatherAPIError` dari sana. Nomor di panduan menaruhnya setelah client,
padahal ketergantungannya terbalik. Isinya empat class kosong (dua untuk cuaca, dua
untuk daftar pantau); kode lengkapnya ada di
[weather-api-client](weather-api-client.md).

## Aturan lapisan

- `httpx` hanya di sini (aturan 1 `AGENTS.md`).
- URL eksternal dikumpulkan di satu tempat, tidak disebar (NFR-07).
- Mengembalikan `dict`, bukan model Pydantic.
- Kegagalan HTTP dilempar sebagai `WeatherAPIError`, bukan exception `httpx` mentah.
- Selalu ada `timeout`, selalu `raise_for_status()`.

## Tiga URL

| Atribut | Layanan | Dipakai untuk |
| --- | --- | --- |
| `_base_url` | Forecast API | cuaca saat ini |
| `_geocoding_url` | Geocoding API | nama kota -> koordinat |
| `_archive_url` | Archive API | riwayat 7 hari |

## Yang perlu diingat saat menguji

Panggilan ini butuh internet, jadi hasilnya tidak deterministik. Untuk tes otomatis
nanti, client diganti objek palsu di `services/` — bukan dengan memanggil API asli.
