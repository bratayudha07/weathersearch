# `weather_controller.py` ⬜

**Status:** rencana — berkas belum ditulis (disiapkan 2 Desember 2026)
**Berkas:** `backend/src/weather_search/controllers/weather_controller.py`
**Panduan langkah:** [`../../../panduan/backend.md`](../../../panduan/backend.md) §8
**Kontrak:** [`../../../acuan/requirements.md`](../../../acuan/requirements.md) §7

Prasyarat: `services/weather_service.py` sudah ada. Aturan lapisan ada di
[`README.md`](README.md).

## Yang akan dibangun

Satu `APIRouter` berisi satu endpoint. Controller tidak menghitung apa pun; ia
memvalidasi input, memanggil service, lalu menerjemahkan exception menjadi status HTTP.

```python
router = APIRouter(prefix="/api")


@lru_cache
def get_weather_service() -> WeatherService: ...


@router.get("/weather", response_model=WeatherReport)
def search_weather(
    city: str = Query(..., min_length=2),
    service: WeatherService = Depends(get_weather_service),
) -> WeatherReport: ...
```

## Tiga bagian dan alasannya

| Bagian | Kenapa begitu |
| --- | --- |
| `APIRouter(prefix="/api")` | `main.py` cukup `include_router(router)`; URL tidak ditulis dua kali |
| `@lru_cache` pada factory | `WeatherAPIClient` memelihara koneksi; tanpa cache, client baru dibuat tiap request |
| `response_model=WeatherReport` | `/docs` menampilkan bentuk balasan, dan respons ikut divalidasi |

`Depends(get_weather_service)` adalah dependency injection FastAPI: endpoint meminta
service, bukan membuatnya. Itu juga yang membuat tes bisa mengganti service dengan
objek palsu kelak.

## Peta status

| Status | Kapan | Dari mana |
| --- | --- | --- |
| `200` | laporan terbentuk | — |
| `404` | kota tidak dikenal | `LocationNotFoundError` |
| `422` | `city` kosong atau < 2 karakter | otomatis oleh `Query(min_length=2)` |
| `502` | Open-Meteo gagal atau data tidak lengkap | `WeatherAPIError` |

Terjemahan exception:

```python
    try:
        return service.get_weather_report(city)
    except LocationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Kota '{city}' tidak ditemukan.") from exc
    except WeatherAPIError as exc:
        raise HTTPException(status_code=502, detail="Gagal mengambil data cuaca.") from exc
```

`from exc` menyimpan penyebab asli. Tanpa itu, log server kehilangan jejak apakah
masalahnya jaringan, status 4xx, atau data yang tidak lengkap.

## Jebakan

| Jebakan | Akibat |
| --- | --- |
| memanggil `WeatherAPIClient` langsung di endpoint | service terlewati; aturan bisnis dan penanganan error hilang |
| `return report.model_dump()` | `response_model` tidak berguna; schema `/docs` hilang |
| `except Exception: return {"error": ...}` | kegagalan dibalas `200`; frontend tidak bisa membedakan sukses dan gagal |
| tidak memakai `Query(min_length=2)` | `?city=` kosong lolos sampai ke geocoding |
| `HTTPException` dilempar dari service | lapisan bocor; service jadi tahu HTTP |

## Urutan verifikasi

Endpoint baru bisa di-`curl` **setelah** `main.py` memanggil `include_router`
(Langkah 6). Sebelum itu, menguji URL ini hanya menghasilkan `404 Not Found` dari
FastAPI, bukan dari kode kita — jangan salah membaca hasilnya.

Setelah `main.py` dirakit:

```bash
uv run uvicorn weather_search.main:app --reload
```

```bash
# 200 — laporan lengkap
curl -s "http://127.0.0.1:8000/api/weather?city=Bandung" | head -c 300

# 404 — kota tidak ada
curl -s -o /dev/null -w "%{http_code}\n" "http://127.0.0.1:8000/api/weather?city=zzzzz"

# 422 — city terlalu pendek
curl -s -o /dev/null -w "%{http_code}\n" "http://127.0.0.1:8000/api/weather?city=a"

# 502 — bukan lewat API asli; uji dengan mematikan internet sementara
```

Selain `curl`, buka <http://127.0.0.1:8000/docs>: endpoint `GET /api/weather` harus
muncul dengan parameter `city` dan contoh respons `WeatherReport`.

## Checklist

- [ ] `router` punya `prefix="/api"` dan `tags`
- [ ] factory service memakai `@lru_cache`
- [ ] `city` memakai `Query(..., min_length=2)`
- [ ] `response_model=WeatherReport`
- [ ] `LocationNotFoundError` -> 404, `WeatherAPIError` -> 502, keduanya `from exc`
- [ ] tidak ada `httpx`, URL Open-Meteo, atau SQL di berkas ini
- [ ] `curl` tiga skenario memberi 200 / 404 / 422
- [ ] `ruff` bersih, `basedpyright` 0 error
- [ ] status lapisan dan `docs/progres/README.md` diperbarui
