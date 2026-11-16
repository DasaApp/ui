"""W-023 (T8 A2UI): container query (@container) pada .surface di layar desktop 1440px."""
import pytest

pytestmark = pytest.mark.e2e


def test_container_query_panel_sempit_di_desktop(base_url, make_page, evidence_dir):
    """Pada viewport 1440px, .grid--3 di dalam .surface <=360px runtuh jadi 1 kolom."""
    page = make_page(1440, 900)
    page.goto(f"{base_url}/v2/style-guide.html")

    surface = page.locator("#demo-surface-narrow")
    surface.scroll_into_view_if_needed()
    surface_box = surface.bounding_box()
    assert surface_box["width"] <= 362

    narrow_cards = surface.locator(".card")
    assert narrow_cards.count() == 3
    c1 = narrow_cards.nth(0).bounding_box()
    c2 = narrow_cards.nth(1).bounding_box()
    assert abs(c1["x"] - c2["x"]) <= 2, f"Kartu dalam .surface tidak bersusun vertikal: {c1} vs {c2}"
    assert c2["y"] > c1["y"] + c1["height"] - 1

    # Grid reguler di luar .surface pada halaman yang sama harus tetap 3 kolom sejajar (non-breaking)
    regular_grid = page.locator("main .grid.grid--3").first
    reg_cards = regular_grid.locator(".card")
    assert reg_cards.count() == 3
    r1 = reg_cards.nth(0).bounding_box()
    r2 = reg_cards.nth(1).bounding_box()
    assert abs(r1["y"] - r2["y"]) <= 2, f"Grid reguler terpengaruh container query: {r1} vs {r2}"
    assert r2["x"] > r1["x"] + r1["width"] - 1

    page.screenshot(path=str(evidence_dir / "w023-container-query.png"))
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")
