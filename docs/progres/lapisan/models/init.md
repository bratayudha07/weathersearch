# `__init__.py` ⬜

**Status:** belum diisi — isi catatan ini **rencana + bahan belajar**
**Berkas:** `backend/src/weather_search/models/__init__.py`

> Berkas ini opsional. Semua cek yang sudah lolos tetap lolos walaupun isinya
> dibiarkan kosong. Nilainya untuk kenyamanan membaca dan REPL, bukan untuk aplikasi.

## Rencana isi

```python
from weather_search.models.current_weather import CurrentWeather
from weather_search.models.daily_weather import DailyWeather
from weather_search.models.location import Location
from weather_search.models.weather_report import WeatherReport

__all__ = ["CurrentWeather", "DailyWeather", "Location", "WeatherReport"]
```

## Apa gunanya

| Manfaat | Contoh |
| --- | --- |
| **inspeksi** | `dir(weather_search.models)` menampilkan empat nama; IDE memberi autocomplete |
| **REPL** | `from weather_search.models import *` lalu `WeatherReport.model_json_schema()` |
| **`__all__`** | daftar resmi "apa yang publik" untuk tooling dan dokumentasi |

Sebelum diisi, paketnya "buta": hasil uji menunjukkan
`hasattr(weather_search.models, "Location")` bernilai `False` dan `dir()` hanya
berisi `['location']`.

## Kenapa kode tetap tidak boleh impor lewat sini

Uji simulasi: mengimpor satu submodul ikut mengeksekusi semua submodul lain yang
didaftarkan di `__init__.py`.

```text
from lapisan.a import A   -> termuat: ['lapisan', 'lapisan.a', 'lapisan.b']
```

Akibatnya: impor tidak jujur, biaya muat naik, dan risiko siklus. Karena itu
`AGENTS.md` mewajibkan impor dari modul asal di seluruh kode aplikasi.

## Aturan isi

1. Hanya daftar impor dan `__all__`. Tanpa logika, tanpa inisialisasi.
2. Urutan impor mengikuti abjad (diminta `ruff` aturan `I`).
3. Setiap kali model baru ditambah, berkas ini ikut diperbarui — kalau itu terasa
   mengganggu, boleh dikosongkan lagi.

## Checklist verifikasi

- [ ] `uv run python -c "import weather_search.models as m; print(m.__all__)"` → empat nama
- [ ] `uv run python -c "import weather_search.models as m; print(m.Location)"` → class, bukan `AttributeError`
- [ ] `uv run ruff check .` → `All checks passed!`
- [ ] `grep -rn "from weather_search.models import" src/` → kosong (kode impor dari modul asal)
