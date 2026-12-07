# `tests/` ✅

**Status:** ✅ terverifikasi 7 Desember 2026 — 39 tes lulus: repository (13),
service watchlist (11), comparison service (4), weather service (5), weather
controller (4), comparison controller (2).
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

Bentuk `FakeClient` lengkap ada di [Kode penuh](#kode-penuh) di bawah.

Tanggal tidak boleh diambil dari `datetime.now()` di dalam tes tanpa kontrol; pakai
`monkeypatch` pada modul service supaya hasilnya deterministik.

### `tests/test_weather_controller.py`

| Tes | Yang dibuktikan |
| --- | --- |
| `test_success_returns_200_and_seven_days` | respons `200`, `location.name`, 7 item |
| `test_unknown_city_returns_404` | `LocationNotFoundError` -> `404` |
| `test_weather_api_failure_returns_502` | `WeatherAPIError` -> `502`, tanpa memutus internet |
| `test_short_city_returns_422` | `Query(min_length=2)` menolak `city=a` |

Tes memakai `TestClient` dan mengganti dependency `get_weather_service` dengan
`FakeService`, jadi tidak ada permintaan ke Open-Meteo.

### `tests/test_comparison_controller.py`

| Tes | Yang dibuktikan |
| --- | --- |
| `test_empty_watchlist_returns_empty_items` | daftar kosong -> `200`, `{"items": []}` |
| `test_failed_row_still_returns_200` | baris gagal tetap `200`; `report: null` + `error` |

### `tests/test_watchlist_repository.py` ✅

| Tes | Yang dibuktikan |
| --- | --- |
| `test_add_and_list` | item tersimpan dan terbaca |
| `test_duplicate_city_rejected` | `ValueError` |
| `test_max_five_items` | item ke-6 ditolak |
| `test_update_changes_only_given_fields` | field lain tidak berubah |
| `test_delete_is_idempotent` | hapus id yang tidak ada bukan error |
| `test_created_at_is_datetime` | teks SQLite diubah menjadi `datetime` |

## Kode penuh

Semua berkas di bawah ini siap salin dan **sudah ada** di `backend/tests/`.

### `tests/conftest.py`

**Taruh di:** `backend/tests/conftest.py`

```python
"""Fixture bersama: setiap tes memakai database SQLite sementara yang kosong."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from weather_search.repositories import init_schema


@pytest.fixture(autouse=True)
def db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Mengarahkan WEATHER_SEARCH_DB ke folder sementara, lalu membuat skema."""
    monkeypatch.setenv("WEATHER_SEARCH_DB", str(tmp_path / "weather_search.db"))
    init_schema()
    yield
```

### `tests/test_weather_service.py` (isi final)

**Taruh di:** `backend/tests/test_weather_service.py`

```python
"""Tes `services/weather_service.py` dengan client palsu, tanpa jaringan."""

import datetime as dt
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from weather_search.exceptions import LocationNotFoundError, WeatherAPIError
from weather_search.services.weather_service import WeatherService


class FakeClient:
    """Memenuhi `WeatherApi` tanpa menyentuh internet."""

    def __init__(self, *, history_days: int = 7, found: bool = True) -> None:
        self._history_days: int = history_days
        self._found: bool = found
        self.start_date: str | None = None
        self.end_date: str | None = None

    def search_location(self, city: str) -> dict[str, Any]:
        _ = city
        if not self._found:
            return {}
        return {
            "results": [
                {
                    "name": "Bandung",
                    "country": "Indonesia",
                    "latitude": -6.92,
                    "longitude": 107.61,
                }
            ]
        }

    def get_current_weather(self, latitude: float, longitude: float) -> dict[str, Any]:
        _ = (latitude, longitude)
        return {
            "timezone": "Asia/Jakarta",
            "current": {
                "temperature_2m": 27.4,
                "precipitation": 0.0,
                "weather_code": 3,
            },
        }

    def get_historical_weather(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> dict[str, Any]:
        _ = (latitude, longitude)
        self.start_date = start_date
        self.end_date = end_date
        start = dt.date.fromisoformat(start_date)
        days = [(start + dt.timedelta(days=i)).isoformat() for i in range(self._history_days)]
        return {
            "daily": {
                "time": days,
                "temperature_2m_max": [30.0] * self._history_days,
                "temperature_2m_min": [21.0] * self._history_days,
                "precipitation_sum": [0.0] * self._history_days,
                "weather_code": [3] * self._history_days,
            }
        }


def test_report_has_seven_days() -> None:
    report = WeatherService(FakeClient()).get_weather_report("Bandung")

    assert len(report.daily_history) == 7
    dates = [day.date for day in report.daily_history]
    assert dates == sorted(dates)


def test_unknown_city_raises_location_not_found() -> None:
    with pytest.raises(LocationNotFoundError):
        _ = WeatherService(FakeClient(found=False)).get_weather_report("zzzzz")


def test_incomplete_history_raises_weather_api_error() -> None:
    with pytest.raises(WeatherAPIError):
        _ = WeatherService(FakeClient(history_days=6)).get_weather_report("Bandung")


def test_current_weather_mapping() -> None:
    report = WeatherService(FakeClient()).get_weather_report("Bandung")

    assert report.current_weather.temperature == 27.4
    assert report.current_weather.weather_code == 3
    assert report.current_weather.condition == "Mendung"


def test_history_window_uses_location_timezone() -> None:
    client = FakeClient()
    _ = WeatherService(client).get_weather_report("Bandung")

    today = dt.datetime.now(ZoneInfo("Asia/Jakarta")).date()
    assert client.end_date == (today - dt.timedelta(days=1)).isoformat()
    assert client.start_date == (today - dt.timedelta(days=7)).isoformat()
```

### `tests/test_watchlist_repository.py`

**Taruh di:** `backend/tests/test_watchlist_repository.py`

```python
"""Tes `repositories/watchlist_repository.py` tanpa menyentuh database asli.

Setiap tes memakai berkas SQLite sementara lewat `WEATHER_SEARCH_DB`, sehingga
database di `~/.local/share/weather-search/` tidak pernah tersentuh.
"""

import datetime as dt

import pytest

from weather_search.repositories import (
    add,
    delete,
    find_by_city,
    find_by_id,
    list_all,
    update,
)


def test_add_and_list() -> None:
    item = add("Bandung", None, 0)

    assert item.id == 1
    assert item.city == "Bandung"
    assert item.label is None
    assert [i.city for i in list_all()] == ["Bandung"]


def test_list_orders_by_position_then_id() -> None:
    _ = add("Bandung", None, 1)
    _ = add("Cirebon", None, 0)

    assert [i.city for i in list_all()] == ["Cirebon", "Bandung"]


def test_duplicate_city_rejected() -> None:
    _ = add("Bandung", None, 0)

    with pytest.raises(ValueError, match="sudah ada"):
        _ = add("Bandung", None, 1)


def test_max_five_items() -> None:
    for i in range(5):
        _ = add(f"Kota {i}", None, i)

    with pytest.raises(ValueError, match="Maksimal 5"):
        _ = add("Kota 5", None, 5)


def test_update_changes_only_given_fields() -> None:
    item = add("Bandung", "kota asal", 0)
    created_at = item.created_at

    updated = update(item.id, {"label": "rumah"})

    assert updated.label == "rumah"
    assert updated.city == "Bandung"
    assert updated.position == 0
    assert updated.created_at == created_at


def test_update_city_rejects_duplicate() -> None:
    _ = add("Bandung", None, 0)
    cirebon = add("Cirebon", None, 1)

    with pytest.raises(ValueError, match="sudah ada"):
        _ = update(cirebon.id, {"city": "Bandung"})


def test_update_without_fields_rejected() -> None:
    item = add("Bandung", None, 0)

    with pytest.raises(ValueError, match="Tidak ada field"):
        _ = update(item.id, {})


def test_update_unknown_id_rejected() -> None:
    with pytest.raises(ValueError, match="tidak ditemukan"):
        _ = update(999, {"label": "x"})


def test_delete_is_idempotent() -> None:
    item = add("Bandung", None, 0)

    delete(item.id)
    delete(item.id)

    assert list_all() == []


def test_find_by_city() -> None:
    _ = add("Bandung", None, 0)

    found = find_by_city("Bandung")
    assert found is not None
    assert found.city == "Bandung"
    assert find_by_city("Cirebon") is None


def test_created_at_is_datetime() -> None:
    item = add("Bandung", None, 0)

    assert isinstance(item.created_at, dt.datetime)


def test_find_by_id() -> None:
    item = add("Bandung", None, 0)

    found = find_by_id(item.id)
    assert found is not None
    assert found.city == "Bandung"
    assert find_by_id(999) is None


def test_duplicate_city_is_case_insensitive() -> None:
    _ = add("Bandung", None, 0)

    with pytest.raises(ValueError, match="sudah ada"):
        _ = add("bandung", None, 1)
```

### `tests/test_watchlist_service.py`

**Taruh di:** `backend/tests/test_watchlist_service.py`

```python
"""Tes `services/watchlist_service.py` dengan client palsu, tanpa jaringan."""

from typing import Any

import pytest

from weather_search.exceptions import (
    LocationNotFoundError,
    WatchlistConflictError,
    WatchlistItemNotFoundError,
)
from weather_search.services.watchlist_service import WatchlistService

KOTA_DIKENAL = {"Bandung", "Cirebon", "Jakarta", "Surabaya", "Medan", "Bogor"}


class FakeClient:
    """Memenuhi `LocationSearchClient` tanpa menyentuh internet."""

    def search_location(self, city: str) -> dict[str, Any]:
        if city.lower() in {k.lower() for k in KOTA_DIKENAL}:
            return {"results": [{"name": city}]}
        return {}


def service() -> WatchlistService:
    return WatchlistService(FakeClient())


def test_add_item_geocodes_and_appends() -> None:
    svc = service()

    first = svc.add_item("Bandung", "kota asal")
    second = svc.add_item("Cirebon", None)

    assert first.position == 0
    assert second.position == 1
    assert [i.city for i in svc.list_items()] == ["Bandung", "Cirebon"]


def test_add_item_trims_whitespace() -> None:
    item = service().add_item("  Bandung  ", None)

    assert item.city == "Bandung"


def test_duplicate_city_is_case_insensitive() -> None:
    svc = service()
    _ = svc.add_item("Bandung", None)

    with pytest.raises(WatchlistConflictError, match="sudah ada"):
        _ = svc.add_item("bandung", None)


def test_unknown_city_raises_location_not_found() -> None:
    with pytest.raises(LocationNotFoundError):
        _ = service().add_item("zzzzz", None)


def test_max_five_items() -> None:
    svc = service()
    for city in ["Bandung", "Cirebon", "Jakarta", "Surabaya", "Medan"]:
        _ = svc.add_item(city, None)

    with pytest.raises(WatchlistConflictError, match="Maksimal 5"):
        _ = svc.add_item("Bogor", None)


def test_update_can_clear_label() -> None:
    svc = service()
    item = svc.add_item("Bandung", "kota asal")

    updated = svc.update_item(item.id, {"label": None})

    assert updated.label is None
    assert updated.city == "Bandung"


def test_update_rejects_empty_patch() -> None:
    svc = service()
    item = svc.add_item("Bandung", None)

    with pytest.raises(ValueError, match="Tidak ada field"):
        _ = svc.update_item(item.id, {})


def test_update_unknown_id_raises_not_found() -> None:
    with pytest.raises(WatchlistItemNotFoundError):
        _ = service().update_item(999, {"label": "x"})


def test_update_to_existing_city_conflicts() -> None:
    svc = service()
    _ = svc.add_item("Bandung", None)
    cirebon = svc.add_item("Cirebon", None)

    with pytest.raises(WatchlistConflictError, match="sudah ada"):
        _ = svc.update_item(cirebon.id, {"city": "Bandung"})


def test_remove_item() -> None:
    svc = service()
    item = svc.add_item("Bandung", None)

    svc.remove_item(item.id)

    assert svc.list_items() == []


def test_remove_unknown_id_raises_not_found() -> None:
    with pytest.raises(WatchlistItemNotFoundError):
        service().remove_item(999)
```

### `tests/test_comparison_service.py`

**Taruh di:** `backend/tests/test_comparison_service.py`

```python
"""Tes `services/comparison_service.py`: gagal per baris, bukan per tabel."""

import datetime as dt

from weather_search.exceptions import WeatherAPIError
from weather_search.models.comparison_row import ComparisonRow
from weather_search.models.current_weather import CurrentWeather
from weather_search.models.daily_weather import DailyWeather
from weather_search.models.location import Location
from weather_search.models.weather_report import WeatherReport
from weather_search.repositories import add
from weather_search.services.comparison_service import ComparisonService


def make_report(city: str) -> WeatherReport:
    return WeatherReport(
        location=Location(name=city, country="Indonesia", latitude=-6.9, longitude=107.6),
        current_weather=CurrentWeather(
            temperature=27.0, precipitation=0.0, weather_code=3, condition="Mendung"
        ),
        daily_history=[
            DailyWeather(
                date=dt.date(2026, 11, 20) + dt.timedelta(days=i),
                temp_max=28.0,
                temp_min=20.0,
                precipitation=0.0,
                weather_code=3,
                condition="Mendung",
            )
            for i in range(7)
        ],
    )


class FakeProvider:
    def __init__(self, gagal: set[str] | None = None) -> None:
        self.gagal: set[str] = gagal or set()

    def get_weather_report(self, city: str) -> WeatherReport:
        if city in self.gagal:
            raise WeatherAPIError(f"Data {city} tidak tersedia.")
        return make_report(city)


def test_empty_watchlist_gives_empty_items() -> None:
    assert ComparisonService(FakeProvider()).get_comparison() == []


def test_one_row_per_item_in_order() -> None:
    _ = add("Bandung", "kota asal", 0)
    _ = add("Cirebon", None, 1)

    rows = ComparisonService(FakeProvider()).get_comparison()

    assert [r.city for r in rows] == ["Bandung", "Cirebon"]
    assert rows[0].label == "kota asal"
    assert rows[1].label is None


def test_failed_city_does_not_break_other_rows() -> None:
    _ = add("Bandung", None, 0)
    _ = add("Kota Ngawur", None, 1)
    _ = add("Cirebon", None, 2)

    rows = ComparisonService(FakeProvider(gagal={"Kota Ngawur"})).get_comparison()

    assert len(rows) == 3
    assert rows[0].report is not None and rows[0].error is None
    assert rows[1].report is None
    assert rows[1].error == "Data Kota Ngawur tidak tersedia."
    assert rows[2].report is not None


def test_report_and_error_never_both_filled() -> None:
    _ = add("Bandung", None, 0)
    _ = add("Kota Ngawur", None, 1)

    rows = ComparisonService(FakeProvider(gagal={"Kota Ngawur"})).get_comparison()

    for row in rows:
        assert isinstance(row, ComparisonRow)
        assert (row.report is None) != (row.error is None)
```

### `tests/test_weather_controller.py`

**Taruh di:** `backend/tests/test_weather_controller.py`

```python
"""Tes endpoint cuaca dengan service palsu, tanpa jaringan."""

# Starlette mengetik TestClient lewat `httpx2` (belum terpasang), sehingga basedpyright
# melihat method TestClient sebagai unknown. Dua aturan ini dimatikan khusus tes HTTP.
# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false

import datetime as dt
from collections.abc import Iterator
from typing import Any, cast

import pytest
from fastapi.testclient import TestClient

from weather_search.controllers.weather_controller import get_weather_service
from weather_search.exceptions import LocationNotFoundError, WeatherAPIError
from weather_search.main import app
from weather_search.models.current_weather import CurrentWeather
from weather_search.models.daily_weather import DailyWeather
from weather_search.models.location import Location
from weather_search.models.weather_report import WeatherReport


def make_report(city: str) -> WeatherReport:
    return WeatherReport(
        location=Location(name=city, country="Indonesia", latitude=-6.9, longitude=107.6),
        current_weather=CurrentWeather(
            temperature=27.0, precipitation=0.0, weather_code=3, condition="Mendung"
        ),
        daily_history=[
            DailyWeather(
                date=dt.date(2026, 12, 1) + dt.timedelta(days=i),
                temp_max=28.0,
                temp_min=20.0,
                precipitation=0.0,
                weather_code=3,
                condition="Mendung",
            )
            for i in range(7)
        ],
    )


class FakeService:
    """Memenuhi bentuk `WeatherService` tanpa memanggil Open-Meteo."""

    def __init__(self, error: Exception | None = None) -> None:
        self._error: Exception | None = error

    def get_weather_report(self, city: str) -> WeatherReport:
        if self._error is not None:
            raise self._error
        return make_report(city)


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_success_returns_200_and_seven_days(client: TestClient) -> None:
    app.dependency_overrides[get_weather_service] = lambda: FakeService()

    response = client.get("/api/weather", params={"city": "Bandung"})

    assert response.status_code == 200
    body = cast(dict[str, Any], response.json())
    location = cast(dict[str, Any], body["location"])
    assert location["name"] == "Bandung"
    assert len(cast(list[object], body["daily_history"])) == 7


def test_unknown_city_returns_404(client: TestClient) -> None:
    app.dependency_overrides[get_weather_service] = lambda: FakeService(
        LocationNotFoundError("Kota 'zzzzz' tidak ditemukan.")
    )

    response = client.get("/api/weather", params={"city": "zzzzz"})

    assert response.status_code == 404
    body = cast(dict[str, Any], response.json())
    assert "zzzzz" in cast(str, body["detail"])


def test_weather_api_failure_returns_502(client: TestClient) -> None:
    app.dependency_overrides[get_weather_service] = lambda: FakeService(
        WeatherAPIError("Open-Meteo tidak dapat dihubungi.")
    )

    response = client.get("/api/weather", params={"city": "Bandung"})

    assert response.status_code == 502
    body = cast(dict[str, Any], response.json())
    assert cast(str, body["detail"]) == "Gagal mengambil data cuaca"


def test_short_city_returns_422(client: TestClient) -> None:
    response = client.get("/api/weather", params={"city": "a"})

    assert response.status_code == 422
```

### `tests/test_comparison_controller.py`

**Taruh di:** `backend/tests/test_comparison_controller.py`

```python
"""Tes endpoint perbandingan: selalu `200`, kegagalan dilaporkan per baris."""

# Starlette mengetik TestClient lewat `httpx2` (belum terpasang), sehingga basedpyright
# melihat method TestClient sebagai unknown. Dua aturan ini dimatikan khusus tes HTTP.
# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false

from collections.abc import Iterator
from typing import Any, cast

import pytest
from fastapi.testclient import TestClient

from weather_search.controllers.comparison_controller import get_comparison_service
from weather_search.main import app
from weather_search.models.comparison_row import ComparisonRow


class FakeComparisonService:
    """Memenuhi bentuk `ComparisonService` tanpa menyentuh database atau jaringan."""

    def __init__(self, rows: list[ComparisonRow]) -> None:
        self._rows: list[ComparisonRow] = rows

    def get_comparison(self) -> list[ComparisonRow]:
        return self._rows


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_empty_watchlist_returns_empty_items(client: TestClient) -> None:
    response = client.get("/api/comparison")

    assert response.status_code == 200
    body = cast(dict[str, Any], response.json())
    assert body["items"] == []


def test_failed_row_still_returns_200(client: TestClient) -> None:
    row = ComparisonRow(
        city="Kota Ngawur", label=None, report=None, error="Kota tidak ditemukan."
    )
    app.dependency_overrides[get_comparison_service] = lambda: FakeComparisonService([row])

    response = client.get("/api/comparison")

    assert response.status_code == 200
    body = cast(dict[str, Any], response.json())
    items = cast(list[dict[str, Any]], body["items"])
    assert items[0]["city"] == "Kota Ngawur"
    assert items[0]["report"] is None
    assert items[0]["error"] == "Kota tidak ditemukan."
```

## Hasil verifikasi backend

| Berkas | Perintah | Hasil |
| --- | --- | --- |
| `test_watchlist_repository.py` | `uv run pytest -v` | 13 passed |
| `test_watchlist_service.py` | `uv run pytest -v` | 11 passed |
| `test_comparison_service.py` | `uv run pytest -v` | 4 passed |
| `test_weather_service.py` | `uv run pytest -q tests/test_weather_service.py` | 5 passed |
| `test_weather_controller.py` | `uv run pytest -q tests/test_weather_controller.py` | 4 passed |
| `test_comparison_controller.py` | `uv run pytest -q tests/test_comparison_controller.py` | 2 passed |
| seluruh backend (7 Des 2026) | `uv run pytest -q` | 39 passed |
| seluruh backend | `uv run ruff check .` | `All checks passed!` |
| seluruh backend | `uv run basedpyright` | `0 errors, 0 warnings, 0 notes` |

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
