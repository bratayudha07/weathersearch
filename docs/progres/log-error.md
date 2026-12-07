# Log Error

Kesalahan nyata yang terjadi saat membangun. Hanya bertambah; jangan dihapus,
karena pola error cenderung berulang.

| Tanggal | Gejala | Sebab | Perbaikan |
| --- | --- | --- | --- |
| 19 Nov 2026 | `1 validation error for Location` → `nama` → `Field required`, padahal yang dikirim `name=` | field ditulis `nama: str` | samakan dengan kontrak: `name` |
| 19 Nov 2026 | `ModuleNotFoundError: No module named 'weather_search'` | perintah dijalankan dari repo root (tidak ada `pyproject.toml` di sana) | `cd backend` dulu |
| 21 Nov 2026 | `WeatherReport` memakai `daily_weather`, padahal kontrak menyebut `daily_history`; semua validasi tetap lolos | nama field tidak dicocokkan dengan `AGENTS.md` aturan 5 / `requirements.md` §8.6 | ganti jadi `daily_history` sebelum lapisan atas memakainya |
| 21 Nov 2026 | docstring menulis "Ringkasa" dan "Laporn"; `ruff` tetap bersih | salah ketik bukan error sintaks | dibetulkan manual |
| 2 Des 2026 | basedpyright: `Expected type arguments for generic class "dict"` | `params: dict` / `patch: dict` / `payload: dict` polos | beri isi: `Mapping[str, ParamValue]`, `Mapping[str, str \| int \| None]`, `dict[str, object]` |
| 2 Des 2026 | basedpyright: `Argument of type "str" cannot be assigned to parameter "created_at" of type "datetime"` | `_row_to_item` menulis `cast(str, row["created_at"])`, padahal model meminta `datetime` | `datetime.fromisoformat(cast(str, ...))` — SQLite menyimpan teks, model memakai `datetime` |
| 2 Des 2026 | basedpyright: `The function "contextmanager" is deprecated` | `@contextmanager` dianotasi `Iterator[sqlite3.Connection]` | `Generator[sqlite3.Connection, None, None]` |
| 2 Des 2026 | basedpyright: `Type Any is not allowed` di mock lokal | `dict[str, Any]` padahal nilainya hanya diteruskan ke `json.dumps` | `dict[str, object]` |
| 3 Des 2026 | `ruff`: `B008 Do not perform function call Depends in argument defaults` | `service: X = Depends(get_x)` | `service: Annotated[X, Depends(get_x)]` |
| 7 Des 2026 | basedpyright: `Argument of type "float" cannot be assigned to parameter "code" of type "int"` di `weather_code_to_text` | `cast("list[float]", daily["weather_code"])`; `cast` hanya menipu pemeriksa tipe, bukan mengubah nilai | `cast("list[int]", daily["weather_code"])`, karena kode WMO dan `DailyWeather.weather_code` bertipe `int` |
| 7 Des 2026 | basedpyright: `"search_location" is an incompatible type ... Parameter name mismatch: "location" versus "city"` | `WeatherApi` Protocol memakai `location`, client memakai `city`; nama parameter ikut dibandingkan saat mencocokkan Protocol | samakan nama parameter Protocol dengan client: `search_location(self, city: str)` |
| 7 Des 2026 | `LocationNotFoundError` menampilkan `Kota '{city}' tidak ditemukan.` secara literal | string tidak diberi awalan `f` | `f"Kota '{city}' tidak ditemukan."` |
| 7 Des 2026 | basedpyright: puluhan `warning: Type of "get" is unknown (reportUnknownMemberType)` di tes `TestClient` | Starlette mengetik `TestClient` lewat `httpx2`; paket itu belum terpasang, jadi method-nya tidak dikenal | matikan dua aturan khusus berkas tes HTTP: `# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false`; instal `httpx2` dicatat sebagai keputusan tertunda |

## Pelajaran: error "Field required" yang menyesatkan

Pydantic mengabaikan field asing. Akibatnya salah ketik nama tidak muncul sebagai
"nama field tidak dikenal", tetapi sebagai `Field required` untuk field yang benar.
Baca pesan sampai baris alasan, jangan berhenti di judul.

Cara memastikan tanpa menebak:

```bash
uv run python -c "from weather_search.models.location import Location; print(list(Location.model_fields))"
```

## Pelajaran: `ModuleNotFoundError`

`uv run` hanya membaca proyek di direktori saat ini, tidak menelusuri folder induk.
Urutan pemeriksaan:

| # | Cek | Perintah | Kalau salah |
| --- | --- | --- | --- |
| 1 | folder | `pwd` | `cd backend` |
| 2 | venv terisi | `ls .venv` | `uv sync` |

Petunjuk tambahan: error menyebut `weather_search` (paket) berarti soal lokasi;
kalau menyebut `cannot import name 'Location'` berarti soal isi berkas.

## Pelajaran: `ruff` bersih bukan berarti benar

`ruff` memeriksa gaya dan sebagian kesalahan sintaks. Ia tidak tahu:

- nama field yang **seharusnya** dipakai (kontrak hanya ada di dokumen);
- salah ketik di docstring atau komentar;
- logika yang jalan tetapi salah.

Karena itu urutan pemeriksaan yang benar: baca kontrak → jalankan cek perilaku →
baru `ruff`. Urutan terbalik membuat "All checks passed!" terasa seperti jaminan
yang tidak pernah ia berikan.

## Pelajaran: `ruff` dan `basedpyright` memeriksa hal berbeda

`ruff` membaca **gaya dan sintaks**. `basedpyright` membaca **bentuk data**: apakah
anotasi cocok dengan isinya, apakah `dict` diberi isi, apakah nilai `None` mungkin
masuk ke tempat yang tidak menerimanya.

| Contoh masalah | `ruff` | `basedpyright` |
| --- | --- | --- |
| `params: dict` | lolos | error `reportMissingTypeArgument` |
| `cast(str, ...)` untuk field `datetime` | lolos | error `reportArgumentType` |
| `Iterator[T]` pada `@contextmanager` | lolos (kecuali aturan UP) | warning `reportDeprecated` |
| salah ketik nama field | lolos | error `reportAttributeAccessIssue` |

Artinya: `ruff` bersih + `basedpyright` 0 error masih belum membuktikan program
benar. Yang membuktikan tetap tes perilaku ke API asli atau ke SQLite sementara.

Pasang sekali, lalu jalankan setiap selesai satu berkas:

```bash
cd backend
uv add --dev basedpyright     # sudah dilakukan 2 Des 2026, tercatat di uv.lock
uv run basedpyright
```
