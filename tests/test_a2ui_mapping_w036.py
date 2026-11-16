"""Unit test konsistensi v2/a2ui/mapping.json terhadap catalog.json dan v2/components.css (W-036 / T21)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "v2" / "a2ui" / "catalog.json"
MAPPING_PATH = ROOT / "v2" / "a2ui" / "mapping.json"
COMPONENTS_CSS_PATH = ROOT / "v2" / "components.css"


def test_mapping_covers_all_basic_components() -> None:
    """Setiap komponen pada catalog.json wajib memiliki pemetaan di mapping.json."""
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    mapping = json.loads(MAPPING_PATH.read_text(encoding="utf-8"))

    assert mapping["catalogId"] == catalog["catalogId"]
    assert set(catalog["components"].keys()).issubset(set(mapping["components"].keys()))


def test_mapping_surface_attributes_and_variants() -> None:
    """Pastikan atribut surface (theme, palette, device) dan varian utama A2UI terpetakan."""
    mapping = json.loads(MAPPING_PATH.read_text(encoding="utf-8"))
    attrs = mapping["surfaceAttributes"]
    assert attrs["theme"]["values"] == ["light", "dark"]
    assert attrs["palette"]["values"] == ["mint", "sky", "peach", "lavender", "sakura", "butter", "aqua", "lilac"]
    assert attrs["device"]["values"] == ["compact", "regular", "large", "tv"]

    comps = mapping["components"]
    assert {"body", "caption"}.issubset(comps["Text"]["variants"].keys())
    assert {"default", "primary", "borderless"} == set(comps["Button"]["variants"].keys())
    assert {"shortText", "longText", "number", "obscured"} == set(comps["TextField"]["variants"].keys())
    assert {"mutuallyExclusive", "multipleSelection"} == set(comps["ChoicePicker"]["variants"].keys())
    assert {"chips", "checkbox"}.issubset(comps["ChoicePicker"]["displayStyles"].keys())
    assert {"horizontal", "vertical"} == set(comps["Divider"]["props"]["axis"].keys())


def test_mapped_css_classes_exist_in_v2_css() -> None:
    """Pastikan kelas CSS dasar yang dipetakan benar-benar didefinisikan di stylesheet v2."""
    mapping = json.loads(MAPPING_PATH.read_text(encoding="utf-8"))
    css_text = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "v2").glob("*.css"))

    expected_classes = [
        "text--body",
        "text--caption",
        "media",
        "icon",
        "audio-player",
        "cluster",
        "stack",
        "list",
        "card",
        "tabs-group",
        "modal",
        "divider",
        "btn",
        "field",
        "field__checkbox",
        "choice-chips",
        "choice-segmented",
        "choice-cards",
        "slider",
    ]
    for cls in expected_classes:
        assert f".{cls}" in css_text, f"Kelas .{cls} tidak ditemukan di v2/*.css"

    assert mapping["components"]["Tabs"]["jsHook"] == "DasaUI.initTabs"
    assert mapping["components"]["Modal"]["jsHook"] == "DasaUI.initModals"
