"""Fixture E2E Dasa UI: server statis lokal + Chromium Playwright dengan rekaman video.

Keluaran:
  Bila RAKIT_EVIDENCE_DIR diset (rakit verify/uji per tiket, mis. artifacts/W-025/):
    video dan PNG ditulis ke folder itu.
  Bila tidak:
    tests/e2e/evidence/   tangkapan layar PNG (boleh di-commit; dirujuk sebagai bukti di RAKIT)
    tests/e2e/artifacts/  video (Playwright merekam WebM) - di .gitignore, hanya lokal
Setiap uji yang memakai make_page otomatis mendapat PNG akhir (<nama_uji>.png) dan video yang
ditahan ~1,5 dtk di keadaan akhir agar bisa ditonton.
"""
from __future__ import annotations

import functools
import http.server
import os
import threading
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[2]
_TICKET_DIR = os.environ.get("RAKIT_EVIDENCE_DIR", "").strip()
EVIDENCE = Path(_TICKET_DIR) if _TICKET_DIR else Path(__file__).resolve().parent / "evidence"
ARTIFACTS = Path(_TICKET_DIR) if _TICKET_DIR else Path(__file__).resolve().parent / "artifacts"
HOLD_MS = 1500  # tahan keadaan akhir agar video tidak hanya ~1 detik


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def base_url():
    handler = functools.partial(_Quiet, directory=str(REPO))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def evidence_dir() -> Path:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    return EVIDENCE


@pytest.fixture
def make_page(browser, request):
    """Buat halaman 320x640 bertema sentuh dengan rekaman video; video diberi nama sesuai uji."""
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    contexts = []

    def _make(width: int = 320, height: int = 640):
        ctx = browser.new_context(
            viewport={"width": width, "height": height},
            has_touch=True,
            is_mobile=True,
            record_video_dir=str(ARTIFACTS),
            record_video_size={"width": width, "height": height},
        )
        contexts.append(ctx)
        return ctx.new_page()

    yield _make
    name = request.node.name.replace("[", "_").replace("]", "")
    for ctx in contexts:
        for pg in ctx.pages:
            video = pg.video
            try:
                pg.wait_for_timeout(HOLD_MS)
                pg.screenshot(path=str(EVIDENCE / f"{name}.png"))
            except Exception:  # halaman mungkin sudah tertutup oleh uji
                pass
            ctx.close()  # video baru final setelah konteks ditutup
            if video:
                target = ARTIFACTS / f"{name}.webm"
                target.unlink(missing_ok=True)
                Path(video.path()).replace(target)
            break
