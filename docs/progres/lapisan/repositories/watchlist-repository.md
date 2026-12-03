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
