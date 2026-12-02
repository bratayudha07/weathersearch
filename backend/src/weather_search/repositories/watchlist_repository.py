import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from weather_search.models.watchlist_item import WatchlistItem

DB_DIR = Path(
    os.environ.get("WEATHER_SEARCH_DB_DIR", Path.home() / ".local" / "share" / "weather-search")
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
def _connect():
    """Context manager koneksi SQLite dengan row_factory = sqlite3.Row."""
    path = _get_db_path()
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_schema() -> None:
    """Membuat tabel watchlist_item kalau belum ada."""
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS watchlist_item (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city TEXT NOT NULL,
                label TEXT,
                position INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_watchlist_city
            ON watchlist_item(city)
        """)
        conn.commit()


def _row_to_item(row: sqlite3.Row) -> WatchlistItem:
    """Mengubah sqlite3.Row menjadi WatchlistItem."""
    return WatchlistItem(
        id=row["id"],
        city=row["city"],
        label=row["label"],
        position=row["position"],
        created_at=row["created_at"],
    )


def add(city: str, label: str | None, position: int) -> WatchlistItem:
    """Menambah item baru. Melempar ValueError kalau kota sudah ada atau melebihi batas."""
    with _connect() as conn:
        # Cek duplikat
        existing = conn.execute("SELECT 1 FROM watchlist_item WHERE city = ?", (city,)).fetchone()
        if existing:
            raise ValueError(f"Kota '{city}' sudah ada di daftar pantau")

        # Cek batas
        count = conn.execute("SELECT COUNT(*) FROM watchlist_item").fetchone()[0]
        if count >= MAX_ITEMS:
            raise ValueError(f"Maksimal {MAX_ITEMS} kota")

        cursor = conn.execute(
            """
            INSERT INTO watchlist_item (city, label, position, created_at)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (city, label, position),
        )
        conn.commit()
        item_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM watchlist_item WHERE id = ?", (item_id,)).fetchone()
        return _row_to_item(row)


def list_all() -> list[WatchlistItem]:
    """Mengambil semua item, diurutkan oleh position lalu id."""
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM watchlist_item ORDER BY position, id").fetchall()
        return [_row_to_item(r) for r in rows]


def update(item_id: int, patch: dict) -> WatchlistItem:
    """Memperbarui field yang dikirim di patch. Field yang tidak dikirim tidak berubah."""
    if not patch:
        raise ValueError("Tidak ada field yang diupdate")

    allowed = {"city", "label", "position"}
    fields = [f for f in patch.keys() if f in allowed]
    if not fields:
        raise ValueError("Field yang diizinkan: city, label, position")

    with _connect() as conn:
        # Cek item ada
        row = conn.execute("SELECT * FROM watchlist_item WHERE id = ?", (item_id,)).fetchone()
        if not row:
            raise ValueError(f"Item dengan id {item_id} tidak ditemukan")

        # Kalau update city, cek duplikat
        if "city" in patch:
            dup = conn.execute(
                "SELECT 1 FROM watchlist_item WHERE city = ? AND id != ?",
                (patch["city"], item_id),
            ).fetchone()
            if dup:
                raise ValueError(f"Kota '{patch['city']}' sudah ada di daftar pantau")

        set_clause = ", ".join(f"{f} = ?" for f in fields)
        values = [patch[f] for f in fields] + [item_id]
        conn.execute(
            f"UPDATE watchlist_item SET {set_clause} WHERE id = ?",
            values,
        )
        conn.commit()

        row = conn.execute("SELECT * FROM watchlist_item WHERE id = ?", (item_id,)).fetchone()
        return _row_to_item(row)


def delete(item_id: int) -> None:
    """Menghapus item berdasarkan id. Tidak error kalau id tidak ada (idempotent)."""
    with _connect() as conn:
        conn.execute("DELETE FROM watchlist_item WHERE id = ?", (item_id,))
        conn.commit()


def find_by_city(city: str) -> WatchlistItem | None:
    """Mencari item berdasarkan nama kota (case-sensitive)."""
    with _connect() as conn:
        row = conn.execute("SELECT * FROM watchlist_item WHERE city = ?", (city,)).fetchone()
        return _row_to_item(row) if row else None
