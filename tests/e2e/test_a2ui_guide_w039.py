"""Uji E2E Playwright halaman panduan HTML interaktif v2/a2ui-guide.html (W-039 / T24)."""

import pytest


@pytest.mark.e2e
def test_a2ui_guide_renders_examples_and_switches_palette_without_overflow(base_url, make_page, evidence_dir):
    """Pastikan v2/a2ui-guide.html merender 3 contoh UI/UX, pengalih palet/tema bekerja, dan nol luapan di 320px."""
    page = make_page(width=320, height=640)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))

    page.goto(f"{base_url}/v2/a2ui-guide.html", wait_until="networkidle")
    page.wait_for_selector('#examples-mount[data-guide-ready="3"]')

    assert page.locator("#examples-mount > article.card").count() == 3
    assert errors == [], f"Ada pageerror di a2ui-guide.html: {errors}"

    page.select_option("#guide-palette", "mint")
    page.select_option("#guide-theme", "dark")
    page.wait_for_timeout(200)
    assert page.locator("html").get_attribute("data-palette") == "mint"
    assert page.locator("html").get_attribute("data-theme") == "dark"

    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    assert overflow <= 0, f"Luapan horizontal {overflow}px terdeteksi di v2/a2ui-guide.html pada 320px"

    page.screenshot(path=str(evidence_dir / "a2ui-guide-320.png"), full_page=False)
