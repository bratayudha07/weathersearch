#!/usr/bin/env python3
"""Menampilkan tahap pengerjaan backend berdasarkan berkas yang benar-benar ada.

Jalankan dari mana saja:

    python3 scripts/cek-tahap.py

Sumber kebenaran adalah filesystem. Tabel status di `docs/progres/README.md` hanya
ringkasan manusia; kalau keduanya berbeda, hasil skrip ini yang benar.

Skrip ini hanya tahu berkasnya ADA, bukan benar. Bukti kebenaran ada di tabel
verifikasi pada catatan masing-masing berkas di `docs/progres/lapisan/`.
"""

from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
SUMBER = AKAR / "backend" / "src" / "weather_search"

# Urutannya mengikuti ketergantungan antarberkas, bukan sekadar nomor.
TAHAP = [
    ("1", "models/location.py", SUMBER / "models" / "location.py"),
    ("2", "models/current_weather.py", SUMBER / "models" / "current_weather.py"),
    ("3", "models/daily_weather.py", SUMBER / "models" / "daily_weather.py"),
    ("4", "models/weather_report.py", SUMBER / "models" / "weather_report.py"),
    ("5", "models/__init__.py", SUMBER / "models" / "__init__.py"),
    ("6", "clients/weather_api_client.py", SUMBER / "clients" / "weather_api_client.py"),
    ("7", "exceptions.py", SUMBER / "exceptions.py"),
    ("8", "services/weather_service.py", SUMBER / "services" / "weather_service.py"),
    ("9", "controllers/weather_controller.py", SUMBER / "controllers" / "weather_controller.py"),
    ("10", "main.py", SUMBER / "main.py"),
]

# Tahap CRUD daftar pantau (versi 1.1). Dikerjakan setelah jalur utama hijau, jadi
# sengaja diletakkan di daftar terpisah agar "tahap sekarang" tidak melompat.
TAHAP_CRUD = [
    ("12", "models/watchlist_item.py", SUMBER / "models" / "watchlist_item.py"),
    (
        "13",
        "repositories/watchlist_repository.py",
        SUMBER / "repositories" / "watchlist_repository.py",
    ),
    ("14", "services/watchlist_service.py", SUMBER / "services" / "watchlist_service.py"),
    ("15", "services/comparison_service.py", SUMBER / "services" / "comparison_service.py"),
    (
        "16",
        "controllers/watchlist_controller.py",
        SUMBER / "controllers" / "watchlist_controller.py",
    ),
    (
        "17",
        "controllers/comparison_controller.py",
        SUMBER / "controllers" / "comparison_controller.py",
    ),
]


def status(nomor: str, path: Path) -> str:
    """Belum ada, ada tapi kosong, masih stub, atau sudah diisi."""
    if not path.exists():
        return "belum"
    if path.stat().st_size == 0:
        return "kosong"
    if nomor == "10" and len(path.read_text(encoding="utf-8").splitlines()) <= 3:
        return "stub"
    return "ada"


def main() -> int:
    if not SUMBER.is_dir():
        print(f"Folder sumber tidak ditemukan: {SUMBER}")
        print("Jalankan dari dalam repo weathertrack, atau periksa struktur backend.")
        return 1

    print(f"{'#':>3}  {'berkas':<36} status")
    print("-" * 52)
    for nomor, nama, path in TAHAP:
        print(f"{nomor:>3}  {nama:<36} {status(nomor, path)}")

    folder_tes = AKAR / "backend" / "tests"
    tes = sorted(folder_tes.glob("test_*.py")) if folder_tes.is_dir() else []
    print(f"{'11':>3}  {'tests/test_*.py':<36} {'ada' if tes else 'belum'}")

    print()
    print("Tahap CRUD (v1.1):")
    for nomor, nama, path in TAHAP_CRUD:
        print(f"{nomor:>3}  {nama:<36} {status(nomor, path)}")

    belum = [nama for nomor, nama, path in TAHAP if status(nomor, path) != "ada"]
    if not tes:
        belum.append("tests/")
    belum += [nama for nomor, nama, path in TAHAP_CRUD if status(nomor, path) != "ada"]

    print()
    print("TAHAP SEKARANG :", belum[0] if belum else "selesai semua")
    print("SISA           :", len(belum), "berkas")
    print()
    print("Catatan: /docs Uvicorn tidak bisa diperiksa dari filesystem.")
    print("Buka http://127.0.0.1:8000/docs setelah menjalankan uvicorn.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
