"""Pemetaan kode cuaca WMO dari Open-Meteo menjadi teks Indonesia.

Hanya ada di satu modul supaya kode 61 selalu menjadi teks yang sama, baik untuk
cuaca saat ini maupun riwayat harian.
"""

from collections.abc import Mapping

# Nama kode mengikuti tabel WMO yang dipakai Open-Meteo.
WEATHER_CODE_TEXT: Mapping[int, str] = {
    0: "Cerah",
    1: "Cerah berawan",
    2: "Berawan sebagian",
    3: "Mendung",
    45: "Berkabut",
    48: "Kabut beku",
    51: "Gerimis ringan",
    53: "Gerimis sedang",
    55: "Gerimis lebat",
    56: "Gerimis beku ringan",
    57: "Gerimis beku lebat",
    61: "Hujan ringan",
    63: "Hujan sedang",
    65: "Hujan lebat",
    66: "Hujan beku ringan",
    67: "Hujan beku lebat",
    71: "Salju ringan",
    73: "Salju sedang",
    75: "Salju lebat",
    77: "Butir salju",
    80: "Hujan lokal ringan",
    81: "Hujan lokal sedang",
    82: "Hujan lokal lebat",
    85: "Hujan salju ringan",
    86: "Hujan salju lebat",
    95: "Badai petir",
    96: "Badai petir dengan hujan es ringan",
    99: "Badai petir dengan hujan es lebat",
}


def weather_code_to_text(code: int) -> str:
    """Terjemahkan kode WMO; kode yang tidak dikenal tetap punya teks."""
    return WEATHER_CODE_TEXT.get(code, "Tidak diketahui")
