"""Uji E2E halaman edukasi lengkap Mengenal A2UI v2/a2ui-overview.html (W-044 / T29)."""

import pytest


@pytest.mark.e2e
@pytest.mark.parametrize("width,height", [(320, 640), (1280, 800)])
def test_a2ui_overview_renders_sections_tabs_without_overflow(base_url, make_page, width, height):
    """Pastikan v2/a2ui-overview.html menampilkan seluruh bagian, tab framework bekerja, dan nol luapan."""
    page = make_page(width=width, height=height)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))

    page.goto(f"{base_url}/v2/a2ui-overview.html", wait_until="networkidle")
    assert page.locator("#instalasi").is_visible()
    assert page.locator("#asal-usul").is_visible()
    assert page.locator("#perbedaan").is_visible()
    assert page.locator("#pro-kontra").is_visible()
    assert page.locator("#implementasi").is_visible()
    assert page.locator("#contoh-komponen").is_visible()
    assert page.locator("#studi-kasus").is_visible()
    assert page.locator("#perangkat").is_visible()

    # Uji klik tab framework React
    react_tab = page.locator('button[aria-controls="fw-react"]')
    page.evaluate("""() => {
      document.documentElement.style.scrollBehavior = 'auto';
      const el = document.querySelector('button[aria-controls="fw-react"]');
      const top = el.getBoundingClientRect().top + window.scrollY - 120;
      window.scrollTo(0, top);
    }""")
    react_tab.click()
    assert page.locator("#fw-react").is_visible()
    assert page.locator("#fw-django").is_hidden()

    assert errors == []
    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    assert overflow <= 0, f"Luapan horizontal {overflow}px pada v2/a2ui-overview.html ({width}px)"
