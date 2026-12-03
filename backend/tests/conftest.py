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
