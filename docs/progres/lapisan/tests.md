# `tests/` ⬜

**Status:** 🟨 sebagian — repository (13), service watchlist (11), comparison (4)
lulus; `test_weather_service.py` menunggu `services/weather_service.py`.
**Lokasi:** `backend/tests/`
**Panduan langkah:** [`../../panduan/backend.md`](../../panduan/backend.md) §10

**Keputusan 2 Desember 2026:** tes ditulis oleh AI, bukan pemilik proyek, karena waktu
menuju tenggat tinggal seminggu. Pemilik proyek tetap **meninjau** hasilnya dengan
checklist di bawah; tes yang tidak bisa gagal tidak membuktikan apa pun.

## Prasyarat

`services/weather_service.py` harus ada lebih dulu. Tes menguji perilaku service,
bukan client. Untuk `test_watchlist_repository.py`, `repositories/watchlist_repository.py`
sudah siap.

## Aturan tes di proyek ini

1. **Tanpa internet.** Tidak ada `httpx`, tidak ada panggilan Open-Meteo.
2. Client diganti `FakeClient` yang memenuhi `WeatherAPI` (Protocol di service).
3. Setiap tes harus bisa **gagal**. Kalau menghapus aturan yang diuji (mis. mengubah 7
   menjadi 6) tes tetap hijau, tes itu tidak berguna.
4. Database tes memakai berkas sementara lewat `WEATHER_SEARCH_DB`, bukan database asli
   di `~/.local/share/weather-search/`.

## Berkas dan isi

### `tests/test_weather_service.py`

| Tes | Yang dibuktikan |
| --- | --- |
| `test_report_has_seven_days` | `daily_history` tepat 7, tanggal berurutan |
| `test_unknown_city_raises_location_not_found` | `results` kosong -> `LocationNotFoundError` |
| `test_incomplete_history_raises_weather_api_error` | 6 hari -> `WeatherAPIError`, bukan 500/`ValidationError` |
| `test_history_window_uses_location_timezone` | jendela tanggal ikut `ZoneInfo`, bukan tanggal server |
| `test_current_weather_mapping` | `temperature_2m` -> `temperature`, `weather_code` -> `condition` |
| `test_never_returns_sample_data_on_failure` | gagal = exception, bukan laporan palsu |

Bentuk `FakeClient`:

```python
class FakeClient:
    """Memenuhi WeatherAPI tanpa menyentuh jaringan."""

    def __init__(self, *, history_days: int = 7, found: bool = True) -> None: ...

    def search_location(self, city: str) -> dict[str, Any]: ...
    def get_current_weather(self, latitude: float, longitude: float) -> dict[str, Any]: ...
    def get_historical_weather(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> dict[str, Any]: ...
```

Tanggal tidak boleh diambil dari `datetime.now()` di dalam tes tanpa kontrol; pakai
`monkeypatch` pada modul service supaya hasilnya deterministik.

### `tests/test_watchlist_repository.py` ✅

| Tes | Yang dibuktikan |
| --- | --- |
| `test_add_and_list` | item tersimpan dan terbaca |
| `test_duplicate_city_rejected` | `ValueError` |
| `test_max_five_items` | item ke-6 ditolak |
| `test_update_changes_only_given_fields` | field lain tidak berubah |
| `test_delete_is_idempotent` | hapus id yang tidak ada bukan error |
| `test_created_at_is_datetime` | teks SQLite diubah menjadi `datetime` |

## Hasil verifikasi backend (3 Desember 2026)

| Berkas | Perintah | Hasil |
| --- | --- | --- |
| `test_watchlist_repository.py` | `uv run pytest -v` | 13 passed |
| `test_watchlist_service.py` | `uv run pytest -v` | 11 passed |
| `test_comparison_service.py` | `uv run pytest -v` | 4 passed |
| seluruh backend | `uv run ruff check .` | `All checks passed!` |
| seluruh backend | `uv run basedpyright` | `0 errors, 0 warnings` |

Tes repository memakai fixture autouse yang mengarahkan `WEATHER_SEARCH_DB` ke
`tmp_path`, jadi database asli tidak tersentuh dan tiap tes mulai dari kosong.

## Menjalankan

```bash
cd backend
uv run pytest -v
```

## Checklist peninjauan (untuk pemilik proyek)

- [ ] `grep -rn "httpx" backend/tests/` kosong
- [ ] setiap tes punya `assert` yang bisa gagal
- [ ] jumlah hari diuji sebagai 7, bukan `>= 0`
- [ ] tidak ada `time.sleep` dan tidak ada akses jaringan
- [ ] `uv run pytest` lulus, dan sengaja merusak satu aturan membuat tes terkait merah
- [ ] `uv run basedpyright` tetap 0 error (tes ikut diperiksa)
