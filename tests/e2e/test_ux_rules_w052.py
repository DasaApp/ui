"""Uji E2E aturan UX Dasa UI v2 di v2/style-guide.html (W-052 / T37)."""

import pytest


@pytest.mark.e2e
def test_static_card_has_no_hover_effect(base_url, make_page):
    """Pastikan .card statis tidak mengubah box-shadow atau transform saat di-hover."""
    page = make_page(width=1280, height=800)
    page.goto(f"{base_url}/v2/style-guide.html", wait_until="networkidle")

    card = page.locator(".card").first
    card.scroll_into_view_if_needed()
    before = card.evaluate(
        "el => { const s = getComputedStyle(el); return { shadow: s.boxShadow, transform: s.transform }; }"
    )
    card.hover()
    page.wait_for_timeout(300)
    after = card.evaluate(
        "el => { const s = getComputedStyle(el); return { shadow: s.boxShadow, transform: s.transform }; }"
    )
    assert before == after, f"Card statis berubah saat hover: {before} -> {after}"


@pytest.mark.e2e
def test_desc_grid_and_inline_form_and_operational_tabs_desktop(base_url, make_page):
    """Verifikasi Grid 2x2, Form sekunder 1 baris di desktop, dan Tab operasional + jumlah item."""
    page = make_page(width=1280, height=900)
    page.goto(f"{base_url}/v2/style-guide.html", wait_until="networkidle")

    # 1. Grid 2x2 (.desc-grid) memiliki 2 kolom pada desktop
    cols = page.locator(".desc-grid").first.evaluate(
        "el => getComputedStyle(el).gridTemplateColumns.split(' ').length"
    )
    assert cols == 2, f"Expected 2 columns in .desc-grid on desktop, got {cols}"

    # 2. Form sekunder (.form--inline) berada dalam 1 baris horizontal di desktop
    tops = page.locator(".form--inline > .field, .form--inline > .form__actions").evaluate_all(
        "els => els.map(el => Math.round(el.getBoundingClientRect().bottom))"
    )
    assert len(tops) >= 3
    assert max(tops) - min(tops) <= 4, f"Form sekunder tidak sejajar 1 baris di desktop: bottoms={tops}"

    # 3. Tab operasional memiliki .tabs__count dan mengganti panel tabel saat diklik
    counts = page.locator("#demo-tabs-group .tabs__count").all_inner_texts()
    assert counts == ["3", "2", "2"], f"Jumlah item tab tidak sesuai: {counts}"

    page.locator("#tab-specs").click()
    assert page.locator("#panel-specs").is_visible()
    assert not page.locator("#panel-overview").is_visible()

    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    assert overflow <= 0, f"Luapan horizontal {overflow}px di 1280px"


@pytest.mark.e2e
def test_style_guide_no_overflow_mobile_320(base_url, make_page):
    """Pastikan v2/style-guide.html tetap bebas luapan horizontal di layar 320px."""
    page = make_page(width=320, height=640)
    page.goto(f"{base_url}/v2/style-guide.html", wait_until="networkidle")

    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    assert overflow <= 0, f"Luapan horizontal {overflow}px di 320px"


@pytest.mark.e2e
@pytest.mark.parametrize("width,height", [(320, 640), (1280, 900)])
def test_update_page_responsive_and_interactive(base_url, make_page, width, height):
    """Pastikan v2/update.html bebas overflow, tab & generator perintah berfungsi, dan link skrip HTTP 200."""
    page = make_page(width=width, height=height)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))

    page.goto(f"{base_url}/v2/update.html", wait_until="networkidle")
    assert errors == [], f"Ada pageerror di v2/update.html: {errors}"

    # Cek link download .ps1 dan .sh mengembalikan HTTP 200
    assert page.request.get(f"{base_url}/scripts/update-dasa-ui.ps1").status == 200
    assert page.request.get(f"{base_url}/scripts/update-dasa-ui.sh").status == 200

    # Cek generator perintah
    page.fill("#target-path", "./app/static/v2")
    page.select_option("#target-os", "sh")
    assert "./update-dasa-ui.sh --target ./app/static/v2" in page.locator("#generated-cmd").inner_text()

    # Cek tab Bash & Berkas Diunduh
    page.locator("#tab-files").click()
    assert page.locator("#panel-files").is_visible()

    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    assert overflow <= 0, f"Luapan horizontal {overflow}px di v2/update.html pada {width}px"
