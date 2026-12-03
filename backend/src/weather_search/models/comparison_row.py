from pydantic import BaseModel, Field

from weather_search.models.weather_report import WeatherReport


class ComparisonRow(BaseModel):
    """Satu baris di tabel perbandingan — gabungan item pantau + laporan cuaca (atau error)."""

    city: str = Field(description="Nama kota dari watchlist_item.city")
    label: str | None = Field(default=None, description="Nama pilihan pengguna, bisa null")
    report: WeatherReport | None = Field(
        default=None, description="Laporan cuaca lengkap kalau berhasil"
    )
    error: str | None = Field(
        default=None, description="Pesan error kalau gagal ambil data, null kalau sukses"
    )


class ComparisonResponse(BaseModel):
    """Body `GET /api/comparison`: satu baris per kota di daftar pantau."""

    items: list[ComparisonRow] = Field(default_factory=list, description="Baris tabel perbandingan")
