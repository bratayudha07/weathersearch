# `watchlist_repository.py`

Lapisan penyimpanan daftar pantau. Satu-satunya berkas yang boleh menulis SQL.
Rancangan kolom dan aturan perilakunya ada di
[`../../../acuan/requirements-crud.md`](../../../acuan/requirements-crud.md) §3 dan §6;
catatan ini hanya mencatat **apa yang sudah dikerjakan dan buktinya**.

**Status:** ✅ terverifikasi 2 Desember 2026.

## Isi

| Bagian | Tugas |
| --- | --- |
| `DB_DIR`, `DB_PATH` | lokasi bawaan `~/.local/share/weather-search/weather_search.db` |
| `_get_db_path()` | membaca `WEATHER_SEARCH_DB`, membuat folder bila perlu |
| `_connect()` | `sqlite3.Connection` + `row_factory = sqlite3.Row`, selalu ditutup |
| `_fetch_one()`, `_fetch_all()` | satu-satunya tempat `cast` untuk stub tipe `sqlite3` |
| `_row_to_item()` | baris SQLite -> `WatchlistItem` |
| `init_schema()` | `CREATE TABLE` + indeks unik `ux_watchlist_item_city` (`COLLATE NOCASE`), idempoten |
| `add(city, label, position)` | tolak kota ganda dan item ke-6 (`MAX_ITEMS = 5`) |
| `list_all()` | urut `position, id` |
| `update(item_id, patch)` | hanya field yang dikirim; tolak kota ganda |
| `delete(item_id)` | idempoten: id tidak ada bukan error |
| `find_by_city(city)` | pencarian tanpa membedakan huruf besar/kecil |
| `find_by_id(item_id)` | dipakai service untuk 404 sebelum `update`/`delete` |

## Isi final

**Taruh di:** `backend/src/weather_search/repositories/watchlist_repository.py`

```python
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
```

## Keputusan yang perlu diingat

1. **Fungsi modul, bukan class.** `requirements-crud.md` menyebut
   `WatchlistRepository`, tetapi versi ini memakai fungsi tingkat modul karena tidak
   ada state yang perlu disimpan. Koneksi dibuka per operasi; SQLite cukup cepat untuk
   lima baris. Kalau nanti pindah ke class, nama method-nya sudah sama.
2. **`ValueError` untuk pelanggaran aturan**, bukan exception baru. Service yang
   menerjemahkannya menjadi 409/404. Alasannya: repository tidak tahu HTTP.
3. **`created_at` disimpan sebagai teks** `datetime('now')`, lalu dibaca kembali dengan
   `datetime.fromisoformat(...)`. Model tetap menerima `datetime`, bukan `str`.
4. **`update` menerima `Mapping[str, str | int | None]`**, bukan `dict` polos. Bentuk
   itu yang benar-benar masuk: `city` str, `label` str/null, `position` int.

## Bukti verifikasi

```bash
cd backend
uv run ruff check . && uv run ruff format --check .
uv run basedpyright
WEATHER_SEARCH_DB=/tmp/test_ts.db uv run python - <<'PY'
from weather_search.repositories import init_schema, add, list_all, update, delete, find_by_city

init_schema()
a = add("Bandung", None, 0)
print("created_at:", repr(a.created_at))
b = add("Cirebon", "kota asal", 1)
print("list:", [(i.id, i.city, i.label) for i in list_all()])
print("update:", update(b.id, {"label": "rumah", "position": 3}).label)
print("find:", find_by_city("Bandung").city)
delete(a.id)
print("after delete:", [i.city for i in list_all()])
PY
```

Hasil 2 Desember 2026:

| Cek | Hasil |
| --- | --- |
| `ruff check` + `format --check` | bersih, 16 berkas sudah terformat |
| `basedpyright` | `0 errors, 0 warnings, 0 notes` |
| `add` | `created_at` keluar sebagai `datetime`, bukan `str` |
| `list_all` | urut `position, id` |
| `update` | label berubah, `created_at` tidak ikut berubah |
| `find_by_city` | mengembalikan item yang benar |
| `delete` | item hilang, item lain tetap |
| `uv run pytest -v` | 13 tes repository lulus (3 Des 2026) |

Smoke test sebelumnya juga membuktikan penolakan duplikat, penolakan item ke-6, dan
`delete` untuk id yang tidak ada (tidak melempar error).

## Pelajaran

- Stub tipe `sqlite3` mengembalikan `Any`. Membiarkannya menyebar membuat basedpyright
  melaporkan `reportAny` di setiap pemakaian. Solusinya satu helper `cast`, bukan
  `# type: ignore` di banyak tempat.
- `cast(dict, ...)` ke `TypedDict` ditolak sebagai `reportInvalidCast`; petakan kolom
  per field lebih jelas dan lolos.
- `@contextmanager` dengan `Iterator[T]` sudah deprecated -> `Generator[T, None, None]`.
- `datetime('now')` menghasilkan teks dengan spasi (`2026-12-02 09:10:37`), dan
  `datetime.fromisoformat` menerimanya sejak Python 3.11.
