"""Entrypoint FastAPI untuk Vercel.

Vercel hanya mengizinkan penulisan di `/tmp`, dan isinya tidak dijamin bertahan
antar-instance. Karena itu database daftar pantau diarahkan ke `/tmp` sebelum
`weather_search.main` diimpor. Untuk demo presentasi ini cukup; untuk data yang
harus permanen, pakai database eksternal (Postgres/Turso) atau backend dengan
disk tetap.
"""

import os
import sys
from pathlib import Path

_ = os.environ.setdefault("WEATHER_SEARCH_DB", "/tmp/weather_search.db")

# Vercel tidak selalu memasang project sebagai package editable, jadi src/ perlu
# ditambahkan sendiri ke sys.path.
_ = sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from weather_search.main import app  # noqa: E402  (harus setelah env dan sys.path diset)

__all__ = ["app"]
