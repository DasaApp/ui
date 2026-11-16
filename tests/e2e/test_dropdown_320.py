"""W-005: menu dropdown terbuka harus berada di dalam viewport 320px dan tepat di bawah pemicunya."""
import pytest

pytestmark = pytest.mark.e2e

VIEWPORT_W = 320
TOLERANSI = 1  # px


@pytest.mark.parametrize("posisi", ["bawaan", "pemicu_di_kanan"])
def test_menu_dropdown_di_dalam_viewport(base_url, make_page, evidence_dir, posisi):
    page = make_page(VIEWPORT_W, 640)
    page.goto(f"{base_url}/v2/style-guide.html")

    dropdown = page.locator("details.dropdown").first
    dropdown.scroll_into_view_if_needed()

    if posisi == "pemicu_di_kanan":
        # Skenario B2: pemicu menempel di sisi kanan, pemakai TIDAK menambah .dropdown--end
        dropdown.evaluate(
            "el => { el.parentElement.style.cssText += ';display:flex;justify-content:flex-end;width:100%'; }"
        )
        assert "dropdown--end" not in (dropdown.get_attribute("class") or "")

    summary = dropdown.locator("summary")
    summary.click()
    assert dropdown.evaluate("el => el.open") is True

    menu = dropdown.locator(".dropdown__menu")
    menu.wait_for(state="visible")
    page.wait_for_timeout(300)  # beri video satu jeda agar menu terlihat jelas

    m = menu.bounding_box()
    s = summary.bounding_box()
    vw = page.evaluate("document.documentElement.clientWidth")

    page.screenshot(path=str(evidence_dir / f"dropdown-320-{posisi}.png"))

    assert m["x"] >= -TOLERANSI, f"menu keluar di kiri: x={m['x']}"
    assert m["x"] + m["width"] <= VIEWPORT_W + TOLERANSI, f"menu keluar di kanan: {m['x'] + m['width']} > {VIEWPORT_W}"
    assert m["x"] + m["width"] <= vw + TOLERANSI + 15, "menu melewati area klien"  # 15px = lebar scrollbar bila ada
    # tepat di bawah pemicu: tidak menutupi pemicu dan jaraknya wajar
    assert m["y"] >= s["y"] + s["height"] - TOLERANSI, "menu menutupi pemicu"
    assert m["y"] - (s["y"] + s["height"]) <= 24, f"menu terlalu jauh dari pemicu: {m['y'] - (s['y'] + s['height'])}px"
    # tidak ada scroll horizontal halaman
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")
