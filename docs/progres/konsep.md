# Konsep yang Sudah Dipelajari

Istilah dan perilaku yang berulang di banyak berkas. Ditulis sekali di sini supaya
tidak diulang di setiap catatan langkah.

## Pydantic

Library Python yang memeriksa bentuk data. Bukan framework, bukan pengambil data:
ia hanya menerima, memeriksa, dan mengeluarkan kembali.

```python
from pydantic import BaseModel


class Titik(BaseModel):
    latitude: float
    longitude: float
```

Mendeklarasikan field **adalah** programnya. Dari anotasi tipe, Pydantic membangun
constructor, validator, `model_dump()`, `model_dump_json()`, `__eq__`, dan `__repr__`.

## Istilah

| Istilah | Arti praktis |
| --- | --- |
| **model** | class yang mewarisi `BaseModel` |
| **field** | satu deklarasi di dalam model, mis. `latitude: float` |
| **validation** | pemeriksaan yang terjadi saat objek dibuat |
| **coercion** | konversi longgar: `"-6.92"` → `-6.92` |
| **lax mode** | mode bawaan Pydantic yang mengizinkan coercion |
| **strict mode** | `ConfigDict(strict=True)`; belum dipakai di proyek ini |
| **dump** | mengubah objek kembali jadi `dict` / JSON |
| **schema** | deskripsi bentuk data; dipakai FastAPI untuk `/docs` |

## Perilaku yang sudah dibuktikan

| Perilaku | Contoh | Hasil |
| --- | --- | --- |
| field kurang | tanpa `latitude` | `Field required` |
| teks berisi angka | `latitude="-6.92"` | diterima, jadi `float` |
| teks bukan angka | `latitude="bukan angka"` | `ValidationError` (`float_parsing`) |
| field asing | `elevation=768.0` | **diabaikan**, bukan error |
| banyak error sekaligus | dua field salah | `2 validation errors` |
| `int` dari pecahan | `weather_code=61.7` | ditolak (`int_from_float`) |
| `int` dari teks angka | `weather_code="61"` | diterima, jadi `61` |

Field asing diabaikan itu penting: respons geocoding Open-Meteo membawa `id`,
`elevation`, `timezone`, `admin1`, dst. Karena diabaikan, cukup
`Location(**results[0])` tanpa menyaring manual.

Efek sampingnya: salah ketik nama field **tidak** dilaporkan sebagai "field tidak
dikenal", melainkan jadi `Field required` untuk field yang benar.

## Kenapa tidak menulis `__init__` sendiri

`BaseModel` sudah menyediakan constructor yang dibangkitkan dari deklarasi field.
Menulis sendiri menghapus empat hal:

| Yang hilang | Bukti |
| --- | --- |
| validasi tipe saat runtime | class manual menerima `latitude="bukan angka"` apa adanya |
| pemanggilan berbasis nama field | `takes 1 positional argument but 5 were given` |
| perbandingan berdasarkan isi | `manual == manual` → `False`; Pydantic → `True` |
| konversi ke JSON | `model_dump_json()` tidak ada di class biasa |

`@dataclass` memberi `__init__` dan `__eq__` gratis, tapi **tidak** memvalidasi tipe
saat runtime.

Kapan `__init__` tetap wajar: hampir tidak pernah di Pydantic. Untuk nilai turunan
pakai `@computed_field`, untuk aturan per-field `@field_validator`, untuk aturan
antar-field `@model_validator(mode="after")`.

## Model vs dict

Model adalah **kosakata aplikasi**, bukan cermin API:

- `Location` kebetulan sama persis dengan JSON geocoding;
- `CurrentWeather` sengaja berbeda: `temperature_2m` → `temperature`, plus
  `condition` yang tidak ada di API.

Kalau kosakata penyedia data bocor ke atas, setiap lapisan jadi tahu detail sumber.

## Kapan perlu model

| Perlu | Tidak perlu |
| --- | --- |
| data menyeberangi batas (internet → app, app → JSON) | variabel lokal sementara |
| bentuknya dipakai lebih dari satu tempat | nilai sekali pakai |
| bentuknya dijanjikan ke pihak lain | argumen sederhana, mis. `city: str` |

## `dict` polos, `Mapping`, dan `dict[str, Any]`

`dict` tanpa isi kurung siku berarti `dict[Unknown, Unknown]`. Python menerimanya tanpa
protes, tetapi **basedpyright** melaporkannya sebagai error karena isinya tidak diketahui.
`ruff` tidak mengeluh — konfigurasinya hanya `E,F,I,UP,B` — jadi kalau ada error tipe,
yang berbicara adalah basedpyright/Pylance, bukan ruff.

| Anotasi | Kapan dipakai | Contoh di proyek ini |
| --- | --- | --- |
| `Mapping[str, ParamValue]` | parameter yang hanya **dibaca**, tidak diubah | `_get(url, params)` di `clients/` |
| `dict[str, Any]` | nilai kembali JSON yang berlapis dan tidak dijamin bentuknya | `search_location()`, `get_current_weather()` |
| `Mapping[str, str \| int \| None]` | data yang akan ditulis ke SQLite, sebagian field boleh kosong | `update(item_id, patch)` di `repositories/` |

Kenapa `Mapping` untuk parameter, bukan `dict`:

- fungsi yang hanya membaca tidak perlu hak menulis;
- pemanggil tetap bisa mengirim `dict` biasa;
- `TypedDict` hanya kompatibel dengan `Mapping`, **tidak** dengan `dict`, karena `dict`
  bisa ditambahi key sembarangan.

Kenapa `Any` di nilai kembali bukan kemalasan: JSON tidak punya skema yang bisa dijamin
di sisi klien, dan yang menjinakkannya adalah model Pydantic di lapisan atas. Menulis
`dict[str, str]` justru memunculkan error baru saat mengakses `data["results"][0]["latitude"]`.

Anotasi ini tidak berpengaruh saat runtime. Gunanya hanya satu: salah tipe ketahuan di
editor sebelum program dijalankan.

### `Any` vs `object`

basedpyright punya aturan tambahan `reportExplicitAny`: menulis `Any` secara eksplisit
dianggap warning, karena `Any` mematikan pemeriksaan untuk semua yang menyentuhnya.
Di proyek ini aturan itu **dimatikan** (`reportExplicitAny = "none"`), karena ada satu
tempat yang memang tidak bisa diketik: nilai kembali JSON dari `httpx`. Yang tetap
aktif adalah `reportAny` — begitu nilai `Any` itu dipakai di kode bertipe, warning
muncul. Jadi batas JSON tetap dijaga, hanya tidak setiap penulisannya dihukum.

| Pakai | Kapan |
| --- | --- |
| `Any` | nilai JSON yang benar-benar belum diketahui bentuknya dan akan divalidasi Pydantic |
| `object` | nilai yang hanya **diteruskan** ke fungsi lain, mis. `json.dumps(payload)` |

Kalau ragu, coba `object` dulu. Kalau pemeriksa tipe lalu mengeluh karena butuh
operasi khusus, baru naik ke `Any` — dan batasi di satu tempat.

### `@contextmanager` dan `Generator`

Stub tipe `contextlib` menandai bentuk lama sebagai deprecated:

```python
from collections.abc import Generator

@contextmanager
def _connect() -> Generator[sqlite3.Connection, None, None]:
    ...
```

`Iterator[T]` masih jalan, tetapi `ruff` dan basedpyright sama-sama menyarankannya
pindah. Tiga parameter `Generator` adalah: nilai yang di-`yield`, nilai yang dikirim
ke generator, dan nilai `return` — dua terakhir `None` karena `@contextmanager` tidak
memakainya.


## Tipe di dalam tipe (composition)

`WeatherReport` berisi `Location`, `CurrentWeather`, dan `list[DailyWeather]`.

| Perilaku | Bukti |
| --- | --- |
| dict bersarang otomatis jadi model | `location={...}` → `type(...).__name__ == 'Location'` |
| validasi turun ke anak | item ke-3 cacat → error di `daily_history.2.weather_code` |
| jalur error menyebut posisi | `daily_history.2` = item ke-3 (indeks mulai 0) |
| daftar dict jadi daftar model | `list[DailyWeather]` menerima dict, hasilnya objek |

Pelajaran penting: `.model_copy(update=...)` **melewati validasi**. Uji coba sempat
menyelundupkan `weather_code="hujan"` lewat situ tanpa error. Kalau objek perlu
berubah, buat ulang lewat constructor (atau aktifkan `validate_assignment`), jangan
`model_copy`.

## `dt.date` vs `str`

| Input | Hasil |
| --- | --- |
| `"2026-11-05"` | diterima → `datetime.date` |
| `model_dump_json()` | `"2026-11-05"` — frontend tidak dirugikan |
| `"2026-02-30"` | ditolak — `day value is outside expected range` |
| `"2026-11-05T10:30:00"` | ditolak — `Datetimes provided to dates should have zero time` |
| `"2026-11-05T00:00:00"` | diterima |
| `dt.date(2026, 11, 9) - tanggal` | `.days` bisa dihitung |

Alasan memilih `dt.date`: tanggal mustahil tertolak, dan selisih hari bisa dihitung.
Dengan `str`, keduanya harus dikerjakan manual.

## Batas lapisan

Tidak diulang di sini — lihat tabel pada [`../../AGENTS.md`](../../AGENTS.md) bagian
"Batas arsitektur". Ringkasnya: `models/` boleh tahu Pydantic, tidak boleh tahu
jaringan.
