"""Uji E2E portal index.html dan 4 contoh halaman Dasa UI v2 (W-049 / T34)."""

import pytest

PAGES = [
    "/index.html",
    "/v2/examples/landing.html",
    "/v2/examples/login.html",
    "/v2/examples/dashboard.html",
    "/v2/examples/form-about.html",
]


@pytest.mark.e2e
@pytest.mark.parametrize("path", PAGES, ids=["index", "landing", "login", "dashboard", "form_about"])
@pytest.mark.parametrize("width,height", [(320, 640), (1280, 800)])
def test_portal_and_example_pages_responsive_no_overflow(base_url, make_page, path, width, height):
    """Pastikan portal dan seluruh contoh halaman tampil tanpa error JS maupun luapan horizontal."""
    page = make_page(width=width, height=height)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))

    page.goto(f"{base_url}{path}", wait_until="networkidle")
    assert errors == [], f"Ada pageerror di {path}: {errors}"

    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    assert overflow <= 0, f"Luapan horizontal {overflow}px di {path} pada {width}px"
