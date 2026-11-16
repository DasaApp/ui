#!/usr/bin/env python3
"""Uji luapan horizontal Dasa UI pada beberapa lebar viewport (RAKIT W-001).

Pemakaian (dari akar repo):
    uv run python tests/device/check_overflow.py
    uv run python tests/device/check_overflow.py --widths 320,1024 --page v2/style-guide.html

Cara kerja: menyajikan repo lewat server lokal, memuat tiap halaman di <iframe> selebar
viewport target pada Chrome headless, lalu membandingkan scrollWidth dengan clientWidth.
Keluar dengan kode 1 bila ada luapan horizontal, 2 bila Chrome tidak ditemukan.
Hanya memakai pustaka standar Python.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEFAULT_WIDTHS = "320,375,768,1024,1440,1920"
DEFAULT_PAGES = ["v2/style-guide.html"]
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def find_chrome() -> str | None:
    env = os.environ.get("CHROME")
    if env and Path(env).exists():
        return env
    for name in ("chrome", "google-chrome", "chromium", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    return next((c for c in CHROME_CANDIDATES if Path(c).exists()), None)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # tanpa log permintaan
        pass


def serve() -> tuple[http.server.ThreadingHTTPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(REPO))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, server.server_address[1]


def measure(chrome: str, port: int, pages: list[str], widths: str) -> list[dict]:
    url = f"http://127.0.0.1:{port}/tests/device/harness.html?pages={','.join(pages)}&widths={widths}"
    budget = 15000 + 3000 * len(pages) * len(widths.split(","))
    proc = subprocess.run(
        [chrome, "--headless=new", "--disable-gpu", f"--virtual-time-budget={budget}", "--dump-dom", url],
        capture_output=True, text=True, encoding="utf-8", timeout=300,
    )
    match = re.search(r"RESULT(\[.*?\])</pre>", proc.stdout, re.S)
    if not match:
        raise RuntimeError("Hasil pengukuran tidak ditemukan; periksa Chrome dan halaman uji.")
    return json.loads(match.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--widths", default=DEFAULT_WIDTHS, help="lebar viewport, dipisah koma")
    ap.add_argument("--page", action="append", help="halaman relatif terhadap akar repo (boleh diulang)")
    args = ap.parse_args()
    pages = args.page or DEFAULT_PAGES

    chrome = find_chrome()
    if not chrome:
        print("Chrome/Edge tidak ditemukan. Atur variabel lingkungan CHROME ke path peramban.", file=sys.stderr)
        return 2

    server, port = serve()
    try:
        results = measure(chrome, port, pages, args.widths)
    finally:
        server.shutdown()

    failed = [r for r in results if r["overflow"]]
    print(f"{'halaman':<28}{'lebar':>6}{'scrollW':>9}{'clientW':>9}  hasil")
    for r in results:
        print(f"{r['page']:<28}{r['width']:>6}{r['scrollWidth']:>9}{r['clientWidth']:>9}  {'LUAP' if r['overflow'] else 'ok'}")
        for c in r["culprits"] if r["overflow"] else []:
            print(f"{'':<54}- {c}")
    print(f"\n{len(results) - len(failed)}/{len(results)} lulus, {len(failed)} luapan horizontal.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
