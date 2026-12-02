from datetime import datetime

from pydantic import BaseModel, Field


class WatchlistItem(BaseModel):
    """Satu item daftar pantau (watchlist) — kota yang dipantau pengguna."""

    id: int = Field(ge=1, description="Identitas unik, primary key SQLite")
    city: str = Field(
        min_length=1, max_length=100, description="Nama kota sebagaimana dikembalikan geocoding"
    )
    label: str | None = Field(
        default=None, max_length=100, description="Nama pilihan pengguna, bisa null"
    )
    position: int = Field(ge=0, description="Urutan tampil, 0 = paling atas")
    created_at: datetime = Field(description="Waktu dibuat, ISO 8601 UTC")
