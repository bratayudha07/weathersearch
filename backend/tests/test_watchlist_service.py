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
