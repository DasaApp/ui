"""W-024 (T9 A2UI): profil perangkat data-device=compact|regular|large|tv dan fokus D-pad TV."""
import pytest

pytestmark = pytest.mark.e2e


def test_profil_perangkat_dan_fokus_dpad_tv(base_url, make_page, evidence_dir):
    """Tanpa data-device tetap 16px (non-breaking); compact 15px; tv 22px, btn >=56px, outline 4px."""
    page = make_page(1920, 1080)
    page.goto(f"{base_url}/v2/style-guide.html")

    default_font = page.evaluate("getComputedStyle(document.body).fontSize")
    assert default_font == "16px", f"Font bawaan berubah (regresi non-breaking): {default_font}"

    page.evaluate('document.documentElement.setAttribute("data-device", "compact")')
    compact_font = page.evaluate("getComputedStyle(document.body).fontSize")
    assert compact_font == "15px", f"Profil compact tidak mengubah fontSize ke 15px: {compact_font}"

    page.evaluate('document.documentElement.setAttribute("data-device", "tv")')
    tv_font = page.evaluate("getComputedStyle(document.body).fontSize")
    assert tv_font == "22px", f"Profil tv tidak mengubah fontSize ke 22px: {tv_font}"

    btn = page.locator(".btn").first
    btn.scroll_into_view_if_needed()
    btn_box = btn.bounding_box()
    assert btn_box["height"] >= 56, f"Tinggi tombol TV kurang dari 56px: {btn_box['height']}"

    # Picu modalitas fokus keyboard (:focus-visible) dengan Tab ke tombol pertama
    last_toc_link = page.locator("#doc-toc a").last
    last_toc_link.focus()
    page.keyboard.press("Tab")
    assert btn.evaluate("el => el.matches(':focus-visible')"), "Tombol tidak masuk state :focus-visible"
    outline_w = btn.evaluate("el => getComputedStyle(el).outlineWidth")
    assert outline_w == "4px", f"Outline fokus D-pad TV tidak 4px: {outline_w}"

    page.screenshot(path=str(evidence_dir / "w024-tv-profile.png"))
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")
