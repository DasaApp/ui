"""Uji E2E Playwright galeri A2UI lintas viewport 320, 768, 1024, dan 1920 px (W-038 / T23)."""

import pytest

VIEWPORTS = [
    (320, 640),
    (768, 1024),
    (1024, 768),
    (1920, 1080),
]


@pytest.mark.e2e
@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_a2ui_gallery_renders_all_fixtures_without_overflow(base_url, make_page, evidence_dir, width, height):
    """Render semua 36 fixture A2UI di galeri tanpa error JS atau luapan horizontal dan simpan screenshot."""
    page = make_page(width=width, height=height)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))

    page.goto(f"{base_url}/v2/a2ui/gallery.html", wait_until="networkidle")
    page.wait_for_selector('#gallery-root[data-gallery-ready="36"]')

    card_count = page.locator("#gallery-root .a2ui-gallery-card").count()
    assert card_count == 36
    assert errors == [], f"Ada pageerror di viewport {width}: {errors}"

    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    assert overflow <= 0, f"Luapan horizontal {overflow}px terdeteksi pada viewport {width}x{height}"

    page.screenshot(path=str(evidence_dir / f"a2ui-gallery-{width}.png"), full_page=False)


@pytest.mark.e2e
def test_a2ui_gallery_component_layout_and_interactions(base_url, make_page):
    """Verifikasi perbaikan W-045: Image/Video dalam kartu, Icon sprite, tinggi Sidebar, Accordion, & Dropdown."""
    page = make_page(width=1280, height=900)
    page.goto(f"{base_url}/v2/a2ui/gallery.html", wait_until="networkidle")
    page.wait_for_selector('#gallery-root[data-gallery-ready="36"]')

    metrics = page.evaluate("""() => {
      const imgCard = document.querySelector('[data-fixture="Image"]');
      const imgFig = imgCard.querySelector('figure.media');
      const vidCard = document.querySelector('[data-fixture="Video"]');
      const vidFig = vidCard.querySelector('figure.media');
      const iconUse = document.querySelector('[data-fixture="Icon"] svg use');
      const sbCard = document.querySelector('[data-fixture="Sidebar"]');
      const accBody = document.querySelector('[data-fixture="Accordion"] .accordion__body');
      return {
        imgRightOk: imgFig.getBoundingClientRect().right <= imgCard.getBoundingClientRect().right + 1,
        vidRightOk: vidFig.getBoundingClientRect().right <= vidCard.getBoundingClientRect().right + 1,
        iconHref: iconUse ? iconUse.getAttribute("href") : "",
        sidebarHeight: sbCard.getBoundingClientRect().height,
        hasAccBody: Boolean(accBody),
      };
    }""")
    assert metrics["imgRightOk"] is True
    assert metrics["vidRightOk"] is True
    assert metrics["iconHref"].endswith("#icon-check")
    assert metrics["sidebarHeight"] < 420
    assert metrics["hasAccBody"] is True

    dd_details = page.locator('[data-fixture="Dropdown"] details.dropdown')
    assert dd_details.get_attribute("open") is None
    page.locator('[data-fixture="Dropdown"] details.dropdown > summary').click()
    assert dd_details.get_attribute("open") is not None
    page.locator('[data-fixture="Dropdown"] details.dropdown > summary').click()
    assert dd_details.get_attribute("open") is None

    # Uji perubahan palet & tema mengubah warna computed komponen (Button primary, Image/Video media & Card)
    sakura_btn_bg = page.evaluate("() => getComputedStyle(document.querySelector('[data-fixture=\"Button\"] .btn--primary')).backgroundColor")
    sakura_img_bg = page.evaluate("() => getComputedStyle(document.querySelector('[data-fixture=\"Image\"] figure.media')).backgroundColor")
    sakura_vid_bg = page.evaluate("() => getComputedStyle(document.querySelector('[data-fixture=\"Video\"] figure.media')).backgroundColor")
    page.select_option("#ctrl-palette", "mint")
    page.wait_for_timeout(220)
    mint_btn_bg = page.evaluate("() => getComputedStyle(document.querySelector('[data-fixture=\"Button\"] .btn--primary')).backgroundColor")
    mint_img_bg = page.evaluate("() => getComputedStyle(document.querySelector('[data-fixture=\"Image\"] figure.media')).backgroundColor")
    mint_vid_bg = page.evaluate("() => getComputedStyle(document.querySelector('[data-fixture=\"Video\"] figure.media')).backgroundColor")
    assert mint_btn_bg != sakura_btn_bg
    assert mint_img_bg != sakura_img_bg
    assert mint_vid_bg != sakura_vid_bg

    light_card_bg = page.evaluate("() => getComputedStyle(document.querySelector('[data-fixture=\"Card\"] .card')).backgroundColor")
    page.select_option("#ctrl-theme", "dark")
    page.wait_for_timeout(220)
    dark_card_bg = page.evaluate("() => getComputedStyle(document.querySelector('[data-fixture=\"Card\"] .card')).backgroundColor")
    assert dark_card_bg != light_card_bg
