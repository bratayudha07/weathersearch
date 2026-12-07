#!/usr/bin/env python3
"""Membuat screenshot pembuktian OOP dan CRUD dengan carbon-now-cli.

Jalankan dari mana saja setelah `carbon-now` terpasang:

    python3 scripts/buat-screenshot-carbon.py

Hasilnya masuk ke docs/aset/pembuktian-oop-crud/. Sumber kode diambil langsung
dari berkas repo, bukan ditulis ulang, supaya screenshot tidak bisa "menyimpang"
dari implementasi sebenarnya.
"""

from __future__ import annotations

import ast
import json
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "aset" / "pembuktian-oop-crud"
TMP = Path(tempfile.mkdtemp(prefix="carbon-", dir="/tmp/opencode"))

SETTINGS: dict[str, object] = {
    "theme": "one-dark",
    "backgroundColor": "#0b1220",
    "paddingVertical": "56px",
    "paddingHorizontal": "56px",
    "fontFamily": "JetBrains Mono",
    "fontSize": "14px",
    "lineHeight": "150%",
    "lineNumbers": True,
    "firstLineNumber": 1,
    "exportSize": "2x",
    "windowTheme": "none",
    "windowControls": True,
    "dropShadow": True,
    "dropShadowOffsetY": "20px",
    "dropShadowBlurRadius": "68px",
    "watermark": False,
    "width": 1100,
}

SOURCE = {
    "location": "backend/src/weather_search/models/location.py",
    "current": "backend/src/weather_search/models/current_weather.py",
    "daily": "backend/src/weather_search/models/daily_weather.py",
    "report": "backend/src/weather_search/models/weather_report.py",
    "watchlist_item": "backend/src/weather_search/models/watchlist_item.py",
    "comparison_row": "backend/src/weather_search/models/comparison_row.py",
    "api_protocol": "backend/src/weather_search/clients/weather_api.py",
    "api_client": "backend/src/weather_search/clients/weather_api_client.py",
    "weather_service": "backend/src/weather_search/services/weather_service.py",
    "watchlist_service": "backend/src/weather_search/services/watchlist_service.py",
    "comparison_service": "backend/src/weather_search/services/comparison_service.py",
    "repository": "backend/src/weather_search/repositories/watchlist_repository.py",
    "watchlist_controller": "backend/src/weather_search/controllers/watchlist_controller.py",
    "weather_controller": "backend/src/weather_search/controllers/weather_controller.py",
    "comparison_controller": "backend/src/weather_search/controllers/comparison_controller.py",
}


def _part(relative: str, names: list[str] | None = None) -> str:
    """Ambil seluruh berkas, atau hanya class/function yang disebut namanya."""
    path = ROOT / relative
    text = path.read_text(encoding="utf-8")

    if names is None:
        code = text.rstrip() + "\n"
    else:
        tree = ast.parse(text)
        selected: list[ast.stmt] = []
        wanted = set(names)
        for node in tree.body:
            node_name: str | None = None
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                node_name = node.name
            elif isinstance(node, ast.Assign) and len(node.targets) == 1:
                target = node.targets[0]
                if isinstance(target, ast.Name):
                    node_name = target.id
            if node_name in wanted:
                selected.append(node)

        if not selected:
            raise SystemExit(f"Tidak ada potongan yang cocok di {relative}: {names}")
        code = "\n\n".join(ast.get_source_segment(text, node) or "" for node in selected)
        code = code.rstrip() + "\n"

    return f"# ===== {relative} =====\n{code}\n"


def _write_snippet(filename: str, parts: list[str]) -> Path:
    path = TMP / filename
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def _mermaid_from_markdown(relative: str) -> str:
    text = (ROOT / relative).read_text(encoding="utf-8")
    start = text.index("```mermaid") + len("```mermaid")
    end = text.index("```", start)
    return text[start:end].strip() + "\n"


def _run_carbon(
    source: Path, name: str, *, language: str = "python", extra: dict[str, object] | None = None
) -> None:
    settings = {**SETTINGS, "language": language, **(extra or {})}
    command = [
        "carbon-now",
        str(source),
        "--save-to",
        str(OUT),
        "--save-as",
        name,
        "--skip-display",
        "--settings",
        json.dumps(settings),
    ]
    print(f"  {name} <- {source.name}")
    last: subprocess.CalledProcessError | None = None
    for attempt in range(1, 4):
        try:
            _ = subprocess.run(command, check=True, cwd=ROOT)
            return
        except subprocess.CalledProcessError as exc:
            last = exc
            print(f"    percobaan {attempt} gagal, ulangi...")
            time.sleep(3)
    raise SystemExit(f"carbon-now gagal untuk {name}") from last


def main() -> int:
    if shutil.which("carbon-now") is None:
        print("carbon-now tidak ditemukan. Pasang dulu: npm install -g carbon-now-cli")
        return 1

    OUT.mkdir(parents=True, exist_ok=True)

    snippets: list[tuple[str, list[str], str, dict[str, object] | None]] = [
        (
            "00-class-diagram-oop",
            [],
            "text",
            {"name": "class-diagram-oop.mmd"},
        ),
        (
            "01-oop-model-cuaca",
            [
                _part(SOURCE["location"]),
                _part(SOURCE["current"]),
                _part(SOURCE["daily"]),
                _part(SOURCE["report"]),
            ],
            "python",
            None,
        ),
        (
            "02-oop-model-crud",
            [_part(SOURCE["watchlist_item"]), _part(SOURCE["comparison_row"])],
            "python",
            None,
        ),
        (
            "03-oop-client-cuaca",
            [_part(SOURCE["api_protocol"]), _part(SOURCE["api_client"])],
            "python",
            None,
        ),
        (
            "04-oop-service-cuaca",
            [_part(SOURCE["weather_service"])],
            "python",
            None,
        ),
        (
            "05-oop-service-watchlist",
            [_part(SOURCE["watchlist_service"])],
            "python",
            None,
        ),
        (
            "06-oop-service-comparison",
            [_part(SOURCE["comparison_service"])],
            "python",
            None,
        ),
        (
            "07-crud-schema-sqlite",
            [
                _part(
                    SOURCE["repository"],
                    ["MAX_ITEMS", "_connect", "_fetch_one", "_fetch_all", "_row_to_item", "init_schema"],
                )
            ],
            "python",
            None,
        ),
        (
            "08-crud-repository",
            [
                _part(
                    SOURCE["repository"],
                    ["add", "list_all", "update", "delete", "find_by_city", "find_by_id"],
                )
            ],
            "python",
            None,
        ),
        (
            "09-crud-controller",
            [_part(SOURCE["watchlist_controller"])],
            "python",
            None,
        ),
        (
            "10-oop-controller-cuaca",
            [_part(SOURCE["weather_controller"]), _part(SOURCE["comparison_controller"])],
            "python",
            None,
        ),
    ]

    print(f"Menulis screenshot ke {OUT}")
    for name, parts, language, extra in snippets:
        if name == "00-class-diagram-oop":
            source = TMP / "class-diagram-oop.mmd"
            source.write_text(
                _mermaid_from_markdown("docs/acuan/oop-dan-teknologi.md"), encoding="utf-8"
            )
        else:
            source = _write_snippet(f"{name}.py", parts)
        _run_carbon(source, name, language=language, extra=extra)

    print("Selesai.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
