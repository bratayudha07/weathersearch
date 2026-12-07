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
