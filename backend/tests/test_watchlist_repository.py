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
