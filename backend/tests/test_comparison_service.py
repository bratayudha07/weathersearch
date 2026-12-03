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
