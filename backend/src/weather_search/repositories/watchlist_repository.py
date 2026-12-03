import os
import sqlite3
from collections.abc import Generator, Mapping
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import cast

from weather_search.models.watchlist_item import WatchlistItem

DB_DIR = Path(
    os.environ.get(
        "WEATHER_SEARCH_DB_DIR",
        Path.home() / ".local" / "share" / "weather-search",
    )
)
DB_PATH = DB_DIR / "weather_search.db"
MAX_ITEMS = 5


def _get_db_path() -> str:
    """Mendapatkan path database, bisa di-override lewat env WEATHER_SEARCH_DB."""
    override = os.environ.get("WEATHER_SEARCH_DB")
    if override:
        return override
    DB_DIR.mkdir(parents=True, exist_ok=True)
    return str(DB_PATH)


@contextmanager
def _connect() -> Generator[sqlite3.Connection, None, None]:
    """Context manager koneksi SQLite dengan row_factory = sqlite3.Row."""
    path = _get_db_path()
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def _fetch_one(
    conn: sqlite3.Connection,
    sql: str,
    params: tuple[object, ...] = (),
) -> sqlite3.Row | None:
    """Satu baris hasil query, atau None.

    Stub tipe `sqlite3` mengembalikan `Any`; cast di sini adalah satu-satunya
    tempat "kita tahu bentuknya" dinyatakan ke pemeriksa tipe.
    """
    return cast(sqlite3.Row | None, conn.execute(sql, params).fetchone())


def _fetch_all(
    conn: sqlite3.Connection,
    sql: str,
    params: tuple[object, ...] = (),
) -> list[sqlite3.Row]:
    """Semua baris hasil query."""
    return cast(list[sqlite3.Row], conn.execute(sql, params).fetchall())


def _row_to_item(row: sqlite3.Row) -> WatchlistItem:
    """Mengubah satu baris SQLite menjadi model. Nilai kolom dipetakan per field.

    `row["kolom"]` bertipe `Any`; cast per field membuat pemeriksa tipe tahu
    bentuknya, sementara Pydantic tetap memvalidasi nilainya saat runtime.
    """
    return WatchlistItem(
        id=cast(int, row["id"]),
        city=cast(str, row["city"]),
        label=cast(str | None, row["label"]),
        position=cast(int, row["position"]),
        created_at=datetime.fromisoformat(cast(str, row["created_at"])),
    )


def init_schema() -> None:
    """Membuat tabel watchlist_item kalau belum ada."""
    with _connect() as conn:
        _ = conn.execute(
            """
            CREATE TABLE IF NOT EXISTS watchlist_item (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city TEXT NOT NULL,
                label TEXT,
                position INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        # NOCASE: "bandung" dan "Bandung" dianggap kota yang sama.
        _ = conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS ux_watchlist_item_city
            ON watchlist_item (city COLLATE NOCASE)
            """
        )
        # Indeks lama (case-sensitive) dibuang supaya tidak ada dua aturan unik.
        _ = conn.execute("DROP INDEX IF EXISTS idx_watchlist_city")
        conn.commit()


def add(city: str, label: str | None, position: int) -> WatchlistItem:
    """Menambah item baru. Melempar ValueError kalau kota sudah ada atau melebihi batas."""
    with _connect() as conn:
        existing = _fetch_one(
            conn, "SELECT 1 FROM watchlist_item WHERE city = ? COLLATE NOCASE", (city,)
        )
        if existing is not None:
            raise ValueError(f"Kota '{city}' sudah ada di daftar pantau")

        count_row = _fetch_one(conn, "SELECT COUNT(*) FROM watchlist_item")
        count = cast(int, count_row[0]) if count_row is not None else 0
        if count >= MAX_ITEMS:
            raise ValueError(f"Maksimal {MAX_ITEMS} kota")

        cursor = conn.execute(
            """
            INSERT INTO watchlist_item (city, label, position, created_at)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (city, label, position),
        )
        item_id = cursor.lastrowid
        if item_id is None:
            raise RuntimeError("SQLite tidak mengembalikan id setelah INSERT")

        conn.commit()
        row = _fetch_one(conn, "SELECT * FROM watchlist_item WHERE id = ?", (item_id,))
        if row is None:
            raise RuntimeError(f"Item dengan id {item_id} hilang setelah INSERT")
        return _row_to_item(row)


def list_all() -> list[WatchlistItem]:
    """Mengambil semua item, diurutkan oleh position lalu id."""
    with _connect() as conn:
        rows = _fetch_all(conn, "SELECT * FROM watchlist_item ORDER BY position, id")
        return [_row_to_item(r) for r in rows]


def update(item_id: int, patch: Mapping[str, str | int | None]) -> WatchlistItem:
    """Memperbarui field yang dikirim di patch. Field yang tidak dikirim tidak berubah."""
    if not patch:
        raise ValueError("Tidak ada field yang diupdate")

    allowed = {"city", "label", "position"}
    fields = [f for f in patch.keys() if f in allowed]
    if not fields:
        raise ValueError("Field yang diizinkan: city, label, position")

    with _connect() as conn:
        row = _fetch_one(conn, "SELECT * FROM watchlist_item WHERE id = ?", (item_id,))
        if row is None:
            raise ValueError(f"Item dengan id {item_id} tidak ditemukan")

        # Kalau update city, cek duplikat
        if "city" in patch:
            dup = _fetch_one(
                conn,
                "SELECT 1 FROM watchlist_item WHERE city = ? COLLATE NOCASE AND id != ?",
                (patch["city"], item_id),
            )
            if dup is not None:
                raise ValueError(f"Kota '{patch['city']}' sudah ada di daftar pantau")

        set_clause = ", ".join(f"{f} = ?" for f in fields)
        values = [patch[f] for f in fields] + [item_id]
        _ = conn.execute(
            f"UPDATE watchlist_item SET {set_clause} WHERE id = ?",
            values,
        )
        conn.commit()

        row = _fetch_one(conn, "SELECT * FROM watchlist_item WHERE id = ?", (item_id,))
        if row is None:
            raise RuntimeError(f"Item dengan id {item_id} hilang setelah UPDATE")
        return _row_to_item(row)


def delete(item_id: int) -> None:
    """Menghapus item berdasarkan id. Tidak error kalau id tidak ada (idempotent)."""
    with _connect() as conn:
        _ = conn.execute("DELETE FROM watchlist_item WHERE id = ?", (item_id,))
        conn.commit()


def find_by_city(city: str) -> WatchlistItem | None:
    """Mencari item berdasarkan nama kota; huruf besar/kecil tidak dibedakan."""
    with _connect() as conn:
        row = _fetch_one(
            conn, "SELECT * FROM watchlist_item WHERE city = ? COLLATE NOCASE", (city,)
        )
        return _row_to_item(row) if row is not None else None


def find_by_id(item_id: int) -> WatchlistItem | None:
    """Mencari item berdasarkan id."""
    with _connect() as conn:
        row = _fetch_one(conn, "SELECT * FROM watchlist_item WHERE id = ?", (item_id,))
        return _row_to_item(row) if row is not None else None
