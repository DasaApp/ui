"""Uji E2E Web Component <dasa-a2ui-surface> & Demo Streaming di v2/a2ui-guide.html (W-042 / T27)."""

import pytest


@pytest.mark.e2e
def test_dasa_a2ui_surface_element_and_streaming_demo(base_url, make_page):
    """Pastikan <dasa-a2ui-surface> merender ke light DOM, validasi & streaming bekerja, dan nol luapan 320px."""
    page = make_page(width=320, height=640)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))

    page.goto(f"{base_url}/v2/a2ui-guide.html", wait_until="networkidle")
    page.wait_for_selector('#examples-mount[data-guide-ready="3"]')
    page.wait_for_selector("#live-stream-surface .a2ui-surface")

    # Awalnya email = "salah-format" sehingga .field--error harus aktif
    assert page.locator("#live-stream-surface .field.field--error").count() == 1

    # Klik tombol "Ubah Data Model" -> email menjadi valid dan error hilang
    page.click("#btn-stream-update")
    page.wait_for_timeout(150)
    assert page.locator("#live-stream-surface .field.field--error").count() == 0

    # Klik tombol aksi di dalam <dasa-a2ui-surface> -> action-log terisi
    page.click("#live-stream-surface button")
    page.wait_for_timeout(150)
    log_text = page.locator("#action-log").text_content() or ""
    assert "kirimStream" in log_text
    assert "tim@dasa.design" in log_text

    assert errors == []
    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    assert overflow <= 0, f"Luapan horizontal {overflow}px pada v2/a2ui-guide.html (320px)"
