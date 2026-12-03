"""Menyusun tabel perbandingan: satu baris per kota, gagal per baris."""

from typing import Protocol

from weather_search.exceptions import LocationNotFoundError, WeatherAPIError
from weather_search.models.comparison_row import ComparisonRow
from weather_search.models.weather_report import WeatherReport
from weather_search.repositories import list_all


class ReportProvider(Protocol):
    """Bagian `WeatherService` yang dipakai di sini; tes bisa memakai objek palsu."""

    def get_weather_report(self, city: str) -> WeatherReport: ...


class ComparisonService:
    """Tidak menggagalkan seluruh tabel hanya karena satu kota bermasalah."""

    def __init__(self, report_provider: ReportProvider) -> None:
        self._report_provider: ReportProvider = report_provider

    def get_comparison(self) -> list[ComparisonRow]:
        """Satu baris per item pantau, urut seperti daftar pantau."""
        rows: list[ComparisonRow] = []
        for item in list_all():
            try:
                report = self._report_provider.get_weather_report(item.city)
            except (LocationNotFoundError, WeatherAPIError) as exc:
                # Baris gagal tetap tampil dengan pesan, bukan suhu 0 atau data contoh.
                rows.append(
                    ComparisonRow(
                        city=item.city,
                        label=item.label,
                        report=None,
                        error=str(exc),
                    )
                )
            else:
                rows.append(
                    ComparisonRow(
                        city=item.city,
                        label=item.label,
                        report=report,
                        error=None,
                    )
                )
        return rows
