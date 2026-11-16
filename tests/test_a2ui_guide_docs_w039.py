"""Unit test kelengkapan dokumentasi panduan A2UI HTML dan Markdown (W-039 / T24)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_a2ui_guide_html_and_markdown_docs_exist() -> None:
    """Pastikan v2/a2ui-guide.html serta docs/USER_GUIDE.md, FAQ.md, HELP.md lengkap."""
    guide_html = ROOT / "v2" / "a2ui-guide.html"
    assert guide_html.exists()
    html_text = guide_html.read_text(encoding="utf-8")
    assert "DasaA2UIRenderer.renderSurface" in html_text
    assert "./a2ui/gallery.html" in html_text

    for doc_name in ("USER_GUIDE.md", "FAQ.md", "HELP.md"):
        p = ROOT / "docs" / doc_name
        assert p.exists(), f"docs/{doc_name} tidak ditemukan"
        text = p.read_text(encoding="utf-8")
        assert "Implementasi A2UI" in text
