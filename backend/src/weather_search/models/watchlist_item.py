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


class WatchlistCreate(BaseModel):
    """Body `POST /api/watchlist`. Hanya `city` yang wajib."""

    city: str = Field(
        min_length=1, max_length=100, description="Nama kota yang divalidasi geocoding"
    )
    label: str | None = Field(default=None, max_length=100, description="Nama pilihan, opsional")


class WatchlistUpdate(BaseModel):
    """Body `PATCH /api/watchlist/{item_id}`. Semua field opsional.

    `model_dump(exclude_unset=True)` dipakai controller supaya `{"label": null}`
    (sengaja mengosongkan label) bisa dibedakan dari field yang tidak dikirim.
    """

    city: str | None = Field(default=None, min_length=1, max_length=100)
    label: str | None = Field(default=None, max_length=100)
    position: int | None = Field(default=None, ge=0)
