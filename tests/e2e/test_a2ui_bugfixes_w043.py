"""Uji E2E regresi 4 perbaikan bug UI/UX (W-043 / T28)."""

import pytest


@pytest.mark.e2e
def test_button_text_color_and_navbar_container_in_guide(base_url, make_page):
    """Pastikan teks Button primary di A2UI tidak memakai .text--body gelap dan navbar berada di .container."""
    page = make_page(width=1280, height=800)
    page.goto(f"{base_url}/v2/a2ui-guide.html", wait_until="networkidle")
    page.wait_for_selector("#live-stream-surface button.btn--primary")

    assert page.locator("header.navbar > .container").count() == 1
    assert page.locator("#live-stream-surface button.btn--primary .text--body").count() == 0

    colors = page.evaluate("""() => {
      const btn = document.querySelector("#live-stream-surface button.btn--primary");
      const span = btn.querySelector("span");
      const csBtn = getComputedStyle(btn);
      const csSpan = getComputedStyle(span);
      return { btnColor: csBtn.color, spanColor: csSpan.color, bg: csBtn.backgroundColor };
    }""")
    assert colors["spanColor"] == colors["btnColor"]
    assert colors["spanColor"] != "rgb(0, 0, 0)"


@pytest.mark.e2e
def test_style_guide_theme_toggle_single_click_from_os_dark(base_url, browser):
    """Pastikan klik tunggal tombol tema di style-guide.html langsung beralih ke light saat OS dark mode."""
    ctx = browser.new_context(viewport={"width": 1280, "height": 800}, color_scheme="dark")
    page = ctx.new_page()
    try:
        page.goto(f"{base_url}/v2/style-guide.html", wait_until="networkidle")
        assert page.locator("html").get_attribute("data-theme") is None
        assert "Dark mode" in (page.locator("#theme-toggle-btn").text_content() or "")

        page.click("#theme-toggle-btn")
        assert page.locator("html").get_attribute("data-theme") == "light"
        assert "Light mode" in (page.locator("#theme-toggle-btn").text_content() or "")

        page.click("#theme-toggle-btn")
        assert page.locator("html").get_attribute("data-theme") == "dark"
    finally:
        ctx.close()
