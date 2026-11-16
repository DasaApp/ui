"""Uji E2E tautan A2UI pada portal index.html dan v2/style-guide.html (W-047 / T32)."""

import pytest


@pytest.mark.e2e
def test_index_and_style_guide_include_a2ui_links_without_overflow(base_url, make_page):
    """Pastikan index.html dan v2/style-guide.html memuat tautan A2UI serta nol luapan di 320px."""
    page = make_page(width=320, height=640)

    page.goto(f"{base_url}/index.html", wait_until="networkidle")
    assert page.locator('a[href="v2/a2ui-overview.html"]').is_visible()
    assert page.locator('a[href="v2/a2ui-guide.html"]').is_visible()
    assert page.locator('a[href="v2/a2ui/gallery.html"]').is_visible()
    overflow_idx = page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    assert overflow_idx <= 0, f"Luapan horizontal {overflow_idx}px pada index.html (320px)"

    page.goto(f"{base_url}/v2/style-guide.html", wait_until="networkidle")
    assert page.locator('a[href="./a2ui-overview.html"]').is_visible()
    assert page.locator('a[href="./a2ui-guide.html"]').is_visible()
    assert page.locator('a[href="./a2ui/gallery.html"]').is_visible()
    overflow_sg = page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    assert overflow_sg <= 0, f"Luapan horizontal {overflow_sg}px pada v2/style-guide.html (320px)"
