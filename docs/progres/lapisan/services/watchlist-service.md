# `watchlist_service.py` ✅

**Status:** ✅ terverifikasi 3 Desember 2026
**Berkas:** `backend/src/weather_search/services/watchlist_service.py`

## Yang dibangun

Aturan bisnis daftar pantau. Service tidak menulis SQL dan tidak tahu HTTP; ia memanggil
repository dan client lewat kontrak sempit.

| Method | Tugas |
| --- | --- |
| `list_items()` | semua item, urut `position`, `id` |
| `add_item(city, label)` | validasi kota ke geocoding, cek duplikat & batas, lalu simpan |
| `update_item(item_id, patch)` | ubah sebagian field; `label: null` boleh |
| `remove_item(item_id)` | hapus; id tidak ada -> 404, bukan diam-diam sukses |

## Keputusan

| Keputusan | Alasan |
| --- | --- |
| constructor menerima `LocationSearchClient` (Protocol) | tes memakai client palsu; anotasi `WeatherAPIClient` akan menolaknya |
| duplikat dicek **sebelum** geocoding | tidak membuang request ke Open-Meteo untuk kota yang sudah ada |
| `city.strip()` sebelum disimpan | spasi tak sengaja tidak membuat dua baris berbeda |
| `position = max(position) + 1` | item baru selalu di bawah; celah akibat hapus tidak masalah |
| `WeatherAPIError` dibiarkan naik | controller yang menerjemahkan jadi 502; service tidak tahu HTTP |
| `ValueError` repository dipetakan ke `WatchlistConflictError` / `WatchlistItemNotFoundError` | service memberi arti, controller memberi status |

## Bukti verifikasi

```bash
cd backend
uv run pytest -q          # 28 passed (termasuk 11 tes service ini)
uv run ruff check .       # All checks passed!
uv run basedpyright       # 0 errors, 0 warnings
```

Uji HTTP nyata lewat Uvicorn (database sementara `WEATHER_SEARCH_DB=/tmp/crud_test.db`):

| Permintaan | Status | Balasan |
| --- | --- | --- |
| `POST {"city":"Bandung","label":"Kota asal"}` | 201 | `position: 0` |
| `POST {"city":"bandung"}` | 409 | `Kota 'bandung' sudah ada...` |
| `POST {"city":"zzzzz"}` | 404 | `Kota 'zzzzz' tidak ditemukan.` |
| `PATCH {"label":null}` | 200 | `label: null` |
| `DELETE` id yang sama dua kali | 204 lalu 404 | — |

## Pelajaran

- Indeks unik harus `COLLATE NOCASE`, kalau tidak `bandung` dan `Bandung` lolos jadi dua
  baris. Repository diperbaiki bersamaan dengan service ini.
- PATCH yang mengirim `{"label": null}` berbeda artinya dari PATCH tanpa `label`.
  Karena itu body PATCH memakai model Pydantic + `model_dump(exclude_unset=True)`,
  bukan parameter `Body(None)` biasa.
