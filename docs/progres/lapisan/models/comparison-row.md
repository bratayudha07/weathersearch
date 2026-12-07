# `comparison_row.py`

Satu baris tabel perbandingan: kota, label, dan **salah satu** dari `report` atau
`error`. Model ini adalah alasan `GET /api/comparison` selalu bisa membalas 200:
kegagalan satu kota tidak menjatuhkan seluruh tabel.

**Status:** ✅ terverifikasi 2 Desember 2026.

## Field

| Field | Tipe | Arti |
| --- | --- | --- |
| `city` | `str` | nama kota yang diminta |
| `label` | `str \| None` | label dari daftar pantau, kalau ada |
| `report` | `WeatherReport \| None` | hasil lengkap; `None` kalau gagal |
| `error` | `str \| None` | pesan kegagalan; `None` kalau berhasil |

Aturan yang dijaga service, bukan model: tepat satu dari `report`/`error` berisi.
Model tidak memaksanya karena Pydantic tidak nyaman untuk aturan "xor" dan pesan
errornya akan lebih membingungkan daripada bermanfaat.

## Isi final

**Taruh di:** `backend/src/weather_search/models/comparison_row.py`

```python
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
```

## Kenapa `report` boleh `None`

`AGENTS.md` aturan 7: baris yang gagal diisi `report: null` + `error`, bukan angka
`0`. Angka `0` akan tampak seperti suhu nol derajat — data palsu yang lebih berbahaya
daripada kekosongan yang jujur.

## Bukti verifikasi

```bash
cd backend
uv run python - <<'PY'
from weather_search.models import ComparisonRow

print(ComparisonRow(city="Bandung", label=None, report=None,
                    error="timeout").model_dump_json())
PY
uv run basedpyright
```

Hasil: `{"city":"Bandung","label":null,"report":null,"error":"timeout"}`, dan
`basedpyright` 0 error. Baris sukses juga diuji dengan `WeatherReport` asli berisi
7 `daily_history` — `report.current_weather.temperature` terbaca normal.

## Pelajaran

Model ini **mengandung** model lain (`WeatherReport`), bukan menyalin field-nya.
Akibatnya perubahan bentuk laporan cukup dilakukan di satu tempat, dan tabel
perbandingan otomatis ikut. Ini contoh composition yang sudah dibahas di
[`../../konsep.md`](../../konsep.md).
