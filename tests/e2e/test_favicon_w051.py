"""Uji E2E favicon SVG pada seluruh halaman dan toggle tema di index.html (W-051 / T36)."""

import pytest

HTML_PAGES = [
    "/index.html",
    "/v2/style-guide.html",
    "/v2/a2ui-overview.html",
    "/v2/a2ui-guide.html",
    "/v2/a2ui/gallery.html",
    "/v2/examples/landing.html",
    "/v2/examples/login.html",
    "/v2/examples/dashboard.html",
    "/v2/examples/form-about.html",
]


@pytest.mark.e2e
def test_favicon_present_on_all_pages_and_index_theme_toggle(base_url, browser):
    """Pastikan seluruh halaman memuat favicon SVG (200 OK) dan toggle tema index.html bekerja 1x klik."""
    ctx = browser.new_context(viewport={"width": 320, "height": 640}, color_scheme="dark")
    page = ctx.new_page()
    try:
        for path in HTML_PAGES:
            page.goto(f"{base_url}{path}", wait_until="networkidle")
            href = page.locator('link[rel="icon"][type="image/svg+xml"]').get_attribute("href")
            assert href and "favicon.svg" in href, f"Favicon tidak ditemukan di {path}"

        res = page.request.get(f"{base_url}/v2/favicon.svg")
        assert res.status == 200
        assert "<svg" in res.text()

        # Uji toggle tema 1x klik di index.html saat OS dark mode
        page.goto(f"{base_url}/index.html", wait_until="networkidle")
        assert page.locator("html").get_attribute("data-theme") is None
        page.click("#index-theme-toggle")
        assert page.locator("html").get_attribute("data-theme") == "light"

        overflow = page.evaluate(
            "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
        )
        assert overflow <= 0, f"Luapan horizontal {overflow}px di index.html (320px)"
    finally:
        ctx.close()
