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

## Isi final

**Taruh di:** `backend/src/weather_search/services/watchlist_service.py`

```python
"""Aturan bisnis daftar pantau: validasi kota, batas jumlah, dan pemetaan error."""

from typing import Any, Protocol

from weather_search.exceptions import (
    LocationNotFoundError,
    WatchlistConflictError,
    WatchlistItemNotFoundError,
)
from weather_search.models.watchlist_item import WatchlistItem
from weather_search.repositories import (
    add,
    delete,
    find_by_city,
    find_by_id,
    list_all,
    update,
)
from weather_search.repositories.watchlist_repository import MAX_ITEMS


class LocationSearchClient(Protocol):
    """Bagian client yang dibutuhkan service. Client asli dan fake sama-sama cocok."""

    def search_location(self, city: str) -> dict[str, Any]: ...


class WatchlistService:
    """Mengatur isi daftar pantau; tidak tahu HTTP dan tidak menulis SQL."""

    def __init__(self, api_client: LocationSearchClient) -> None:
        self._api_client: LocationSearchClient = api_client

    def list_items(self) -> list[WatchlistItem]:
        """Semua item, sudah terurut `position` lalu `id` oleh repository."""
        return list_all()

    def add_item(self, city: str, label: str | None) -> WatchlistItem:
        """Menyimpan kota baru setelah dipastikan ada di geocoding."""
        city = city.strip()
        if not city:
            raise ValueError("Nama kota tidak boleh kosong")

        if find_by_city(city) is not None:
            raise WatchlistConflictError(f"Kota '{city}' sudah ada di daftar pantau")

        items = list_all()
        if len(items) >= MAX_ITEMS:
            raise WatchlistConflictError(f"Maksimal {MAX_ITEMS} kota")

        # WeatherAPIError dibiarkan naik; controller yang menerjemahkannya jadi 502.
        raw = self._api_client.search_location(city)
        if not raw.get("results"):
            raise LocationNotFoundError(f"Kota '{city}' tidak ditemukan.")

        position = max((item.position for item in items), default=-1) + 1
        try:
            return add(city, label, position)
        except ValueError as exc:  # bentrok dari indeks unik (balapan antar request)
            raise WatchlistConflictError(str(exc)) from exc

    def update_item(self, item_id: int, patch: dict[str, str | int | None]) -> WatchlistItem:
        """Mengubah sebagian field. Field yang tidak ada di `patch` tidak disentuh."""
        if not patch:
            raise ValueError("Tidak ada field yang diupdate")
        if "city" in patch:
            city = patch["city"]
            if not isinstance(city, str) or not city.strip():
                raise ValueError("Nama kota tidak boleh kosong")
            patch = {**patch, "city": city.strip()}
        if "position" in patch and patch["position"] is None:
            raise ValueError("Position tidak boleh kosong")

        if find_by_id(item_id) is None:
            raise WatchlistItemNotFoundError(f"Item dengan id {item_id} tidak ditemukan")

        try:
            return update(item_id, patch)
        except ValueError as exc:
            message = str(exc)
            if "tidak ditemukan" in message:
                raise WatchlistItemNotFoundError(message) from exc
            raise WatchlistConflictError(message) from exc

    def remove_item(self, item_id: int) -> None:
        """Menghapus item; id yang tidak ada dianggap 404, bukan diam-diam sukses."""
        if find_by_id(item_id) is None:
            raise WatchlistItemNotFoundError(f"Item dengan id {item_id} tidak ditemukan")
        delete(item_id)
```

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
