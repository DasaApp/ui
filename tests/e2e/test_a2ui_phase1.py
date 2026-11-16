"""Fase 1 A2UI (W-025 s.d. W-034): uji E2E komponen katalog dasar Dasa UI v2."""
import pytest

pytestmark = pytest.mark.e2e


def test_w025_text_variants_dan_divider(base_url, make_page):
    """Varian .text--* dan .divider/.divider--vertical merender sesuai skala dan tanpa luapan."""
    page = make_page(375, 800)
    page.goto(f"{base_url}/v2/style-guide.html")

    sec = page.locator("#a2ui-text-divider")
    sec.scroll_into_view_if_needed()

    h1_size = float(sec.locator(".text--h1").evaluate("el => getComputedStyle(el).fontSize").removesuffix("px"))
    caption_size = float(sec.locator(".text--caption").evaluate("el => getComputedStyle(el).fontSize").removesuffix("px"))
    assert h1_size > caption_size
    assert caption_size == 12.0

    hr_box = sec.locator("hr.divider").bounding_box()
    assert hr_box["width"] > 100
    assert hr_box["height"] >= 1

    vdiv_box = sec.locator(".divider--vertical").first.bounding_box()
    assert round(vdiv_box["width"]) == 1
    assert vdiv_box["height"] >= 20

    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")


def test_w026_image_video_aspect_ratio(base_url, make_page):
    """Pembungkus .media menjaga rasio 16:9, 1:1 dan kelas .fit-contain tanpa luapan."""
    page = make_page(1024, 800)
    page.goto(f"{base_url}/v2/style-guide.html")

    sec = page.locator("#a2ui-media")
    sec.scroll_into_view_if_needed()

    box_16_9 = sec.locator(".aspect-16-9").bounding_box()
    ratio_16_9 = box_16_9["width"] / box_16_9["height"]
    assert abs(ratio_16_9 - (16 / 9)) < 0.05, f"Rasio 16:9 meleset: {ratio_16_9}"

    box_1_1 = sec.locator(".aspect-1-1").bounding_box()
    assert abs(box_1_1["width"] - box_1_1["height"]) <= 1.5

    fit = sec.locator(".fit-contain").evaluate("el => getComputedStyle(el).objectFit")
    assert fit == "contain"

    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")


def test_w027_icon_sizes_dan_current_color(base_url, make_page):
    """Ikon .icon--sm/md/lg berukuran 16/20/24 px dan mewarisi currentColor."""
    page = make_page(375, 800)
    page.goto(f"{base_url}/v2/style-guide.html")

    sec = page.locator("#a2ui-icon")
    sec.scroll_into_view_if_needed()

    for cls, expected in [(".icon--sm", 16.0), (".icon--md", 20.0), (".icon--lg", 24.0)]:
        w = sec.locator(cls).first.evaluate("el => parseFloat(getComputedStyle(el).width)")
        h = sec.locator(cls).first.evaluate("el => parseFloat(getComputedStyle(el).height)")
        assert w == expected and h == expected, f"{cls}: {w}x{h} != {expected}"

    icon_stroke = sec.locator(".btn--primary .icon").evaluate("el => getComputedStyle(el).stroke")
    assert icon_stroke == "rgb(255, 255, 255)"
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")


def test_w028_audio_player(base_url, make_page):
    """Komponen .audio-player muat di 320px dan tinggi <audio> >=44px pada pointer: coarse."""
    page = make_page(320, 640)
    page.goto(f"{base_url}/v2/style-guide.html")

    sec = page.locator("#a2ui-audio")
    sec.scroll_into_view_if_needed()

    player_box = sec.locator(".audio-player").bounding_box()
    audio_box = sec.locator(".audio-player audio").bounding_box()
    assert player_box["x"] >= 0
    assert player_box["x"] + player_box["width"] <= 320
    assert audio_box["height"] >= 44, f"Tinggi kontrol audio sentuh < 44px: {audio_box['height']}"
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")


def test_w029_row_column_modifiers(base_url, make_page):
    """Modifier .justify-between, .items-center, dan .flex-1/.flex-2 mengatur tata letak sesuai proporsi."""
    page = make_page(768, 800)
    page.goto(f"{base_url}/v2/style-guide.html")

    sec = page.locator("#a2ui-row-column")
    sec.scroll_into_view_if_needed()

    row_between = sec.locator(".justify-between")
    row_box = row_between.bounding_box()
    left_badge = row_between.locator(".badge").nth(0).bounding_box()
    right_badge = row_between.locator(".badge").nth(1).bounding_box()
    assert right_badge["x"] > left_badge["x"] + row_box["width"] * 0.5

    w1 = sec.locator(".flex-1").bounding_box()["width"]
    w2 = sec.locator(".flex-2").bounding_box()["width"]
    assert 1.8 <= (w2 / w1) <= 2.1, f"Proporsi flex-2 vs flex-1 meleset: {w2}/{w1}"
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")


def test_w030_list_component(base_url, make_page):
    """Komponen .list--divided dan .list--cards merender rapi dengan target sentuh >=44px."""
    page = make_page(320, 640)
    page.goto(f"{base_url}/v2/style-guide.html")

    sec = page.locator("#a2ui-list")
    sec.scroll_into_view_if_needed()

    divided_items = sec.locator(".list--divided .list__item")
    assert divided_items.count() == 3
    item2_border = divided_items.nth(1).evaluate("el => getComputedStyle(el).borderTopWidth")
    assert item2_border == "1px"
    assert divided_items.first.bounding_box()["height"] >= 44

    card_items = sec.locator(".list--cards .list__item")
    assert card_items.count() == 2
    assert card_items.first.evaluate("el => getComputedStyle(el).borderTopWidth") == "1px"
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")


def test_w031_tabs_interaktif_dan_keyboard(base_url, make_page):
    """Tabs ARIA mendukung klik serta navigasi keyboard ArrowRight/End/Home dan aman di 320px."""
    page = make_page(320, 640)
    page.goto(f"{base_url}/v2/style-guide.html")

    group = page.locator("#demo-tabs-group")
    group.scroll_into_view_if_needed()

    t1 = group.locator("#tab-overview")
    t2 = group.locator("#tab-specs")
    t3 = group.locator("#tab-history")
    p1 = group.locator("#panel-overview")
    p2 = group.locator("#panel-specs")
    p3 = group.locator("#panel-history")

    assert t1.get_attribute("aria-selected") == "true"
    assert p1.is_visible()
    assert not p2.is_visible()

    t2.click()
    assert t2.get_attribute("aria-selected") == "true"
    assert t1.get_attribute("aria-selected") == "false"
    assert p2.is_visible()
    assert not p1.is_visible()

    t2.focus()
    page.keyboard.press("ArrowRight")
    assert t3.get_attribute("aria-selected") == "true"
    assert p3.is_visible()

    page.keyboard.press("Home")
    assert t1.get_attribute("aria-selected") == "true"
    assert p1.is_visible()

    page.keyboard.press("End")
    assert t3.get_attribute("aria-selected") == "true"
    assert p3.is_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")


def test_w032_modal_dialog_interaktif(base_url, make_page):
    """Modal <dialog> mendukung buka/tutup, focus trap Tab, Escape, dan pemulihan fokus."""
    page = make_page(375, 667)
    page.goto(f"{base_url}/v2/style-guide.html")

    trigger = page.locator("#btn-open-demo-dialog")
    dialog = page.locator("#demo-dialog")
    trigger.scroll_into_view_if_needed()
    trigger.click()

    assert dialog.evaluate("el => el.open") is True
    assert dialog.evaluate("el => el.contains(document.activeElement)") is True

    # Pastikan Tab tetap berputar di dalam modal (focus trap)
    for _ in range(5):
        page.keyboard.press("Tab")
        assert dialog.evaluate("el => el.contains(document.activeElement)") is True

    page.keyboard.press("Escape")
    assert dialog.evaluate("el => el.open") is False
    assert page.evaluate("document.activeElement && document.activeElement.id") == "btn-open-demo-dialog"

    # Buka ulang lewat API JS dan tutup lewat tombol [data-modal-close]
    page.evaluate('DasaUI.openModal("demo-dialog")')
    assert dialog.evaluate("el => el.open") is True
    dialog.locator("#demo-dialog-confirm").click()
    assert dialog.evaluate("el => el.open") is False
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")


def test_w033_form_validation_datetime_slider(base_url, make_page):
    """Validasi .field--error/aria-invalid, DateTimeInput, dan Slider>=44px di pointer: coarse."""
    page = make_page(320, 640)
    page.goto(f"{base_url}/v2/style-guide.html")

    sec = page.locator("#a2ui-form-inputs")
    sec.scroll_into_view_if_needed()

    err_border = sec.locator("#a2ui-err-input").evaluate("el => getComputedStyle(el).borderTopColor")
    err_msg_color = sec.locator(".field__error").evaluate("el => getComputedStyle(el).color")
    assert err_border == "rgb(205, 32, 31)"
    assert err_msg_color == "rgb(205, 32, 31)"

    date_h = sec.locator("#a2ui-date-input").bounding_box()["height"]
    assert date_h >= 44

    slider_box = sec.locator("#a2ui-slider-input").bounding_box()
    assert slider_box["height"] >= 44, f"Tinggi slider sentuh < 44px: {slider_box['height']}"
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")


def test_w034_choice_picker_variants(base_url, make_page, evidence_dir):
    """ChoicePicker (.choice-chips, .choice-segmented, .choice-cards) mendukung pilihan, fokus, dan >=44px."""
    page = make_page(320, 640)
    page.goto(f"{base_url}/v2/style-guide.html")

    sec = page.locator("#a2ui-choice-picker")
    sec.scroll_into_view_if_needed()

    chip2 = sec.locator(".choice-chips > label").nth(1)
    assert chip2.bounding_box()["height"] >= 44
    chip2.click()
    page.wait_for_timeout(220)
    assert chip2.locator("input").is_checked() is True
    assert chip2.evaluate("el => getComputedStyle(el).borderTopColor") == "rgb(8, 106, 216)"

    seg2 = sec.locator(".choice-segmented > label").nth(1)
    assert seg2.bounding_box()["height"] >= 44
    seg2.click()
    assert seg2.locator("input").is_checked() is True
    assert sec.locator(".choice-segmented > label").nth(0).locator("input").is_checked() is False

    card2 = sec.locator(".choice-cards > label").nth(1)
    assert card2.bounding_box()["height"] >= 44
    card2.click()
    page.wait_for_timeout(220)
    assert card2.locator("input").is_checked() is True
    assert card2.evaluate("el => getComputedStyle(el).borderTopColor") == "rgb(8, 106, 216)"

    # Uji :focus-visible pada chip melalui Tab keyboard
    sec.locator(".choice-chips > label").nth(0).locator("input").focus()
    page.keyboard.press("Tab")
    assert chip2.evaluate("el => getComputedStyle(el).outlineWidth") == "3px"

    page.screenshot(path=str(evidence_dir / "w034-choice-picker.png"))
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")
