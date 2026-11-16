"""W-022 (T7 A2UI): viewport-fit=cover, dvh, prefers-color-scheme, forced-colors, dan @media print."""
import pytest

pytestmark = pytest.mark.e2e


def test_viewport_fit_cover_dan_dvh_mobile(base_url, make_page):
    """Meta viewport memuat viewport-fit=cover dan modal mobile memakai max-height dvh."""
    page = make_page(375, 667)
    page.goto(f"{base_url}/v2/style-guide.html")

    content = page.locator('meta[name="viewport"]').get_attribute("content") or ""
    assert "viewport-fit=cover" in content

    modal_max_h = page.locator(".modal").first.evaluate("el => getComputedStyle(el).maxHeight")
    # Pada viewport 375x667, 90dvh/90vh sekitar 600.3px (bukan 'none' dan <= 667px)
    assert modal_max_h != "none"
    assert float(modal_max_h.removesuffix("px")) <= 667


def test_prefers_color_scheme_dark_dan_override_light(base_url, make_page, evidence_dir):
    """Tema gelap aktif otomatis sesuai prefers-color-scheme jika data-theme tidak disetel."""
    page = make_page(1280, 800)
    page.emulate_media(color_scheme="dark")
    page.goto(f"{base_url}/v2/style-guide.html")

    dark_bg = page.evaluate("getComputedStyle(document.body).backgroundColor")
    assert dark_bg == "rgb(5, 8, 28)", f"Background gelap otomatis tidak aktif: {dark_bg}"
    page.screenshot(path=str(evidence_dir / "w022-auto-dark.png"))

    # Override eksplisit data-theme="light" harus tetap mengembalikan warna terang
    page.evaluate('document.documentElement.setAttribute("data-theme", "light")')
    page.wait_for_timeout(350)  # tunggu transisi background-color (--duration-base: 250ms) selesai
    light_bg = page.evaluate("getComputedStyle(document.body).backgroundColor")
    assert light_bg == "rgb(255, 250, 247)", f"Override data-theme=light gagal: {light_bg}"


def test_media_print_sembunyikan_nav_dan_reset_table(base_url, make_page):
    """Mode cetak menyembunyikan .navbar dan mereset min-width .table menjadi 0px."""
    page = make_page(1280, 800)
    page.goto(f"{base_url}/v2/style-guide.html")
    page.emulate_media(media="print")
    page.wait_for_timeout(100)

    nav_display = page.locator(".navbar").first.evaluate("el => getComputedStyle(el).display")
    table_min_w = page.locator(".table").first.evaluate("el => getComputedStyle(el).minWidth")
    body_bg = page.evaluate("getComputedStyle(document.body).backgroundColor")

    assert nav_display == "none"
    assert table_min_w == "0px"
    assert body_bg == "rgb(255, 255, 255)"
