"""Unit test ekstensi katalog A2UI Dasa UI pada v2/a2ui/dasa-extensions.json (W-037 / T22)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTENSIONS_PATH = ROOT / "v2" / "a2ui" / "dasa-extensions.json"
COMMON_TYPES_PATH = ROOT / "v2" / "a2ui" / "common_types.json"
MAPPING_PATH = ROOT / "v2" / "a2ui" / "mapping.json"

EXPECTED_CUSTOM_COMPONENTS = {
    "Navbar",
    "Sidebar",
    "AppShell",
    "Accordion",
    "Dropdown",
    "Avatar",
    "Badge",
    "Alert",
    "Toast",
    "EmptyState",
    "Skeleton",
    "Stat",
    "Table",
    "Pagination",
    "Breadcrumb",
    "Tooltip",
    "Fieldset",
    "Switch",
}

EXPECTED_PALETTES = ["mint", "sky", "peach", "lavender", "sakura", "butter", "aqua", "lilac"]


def _collect_refs(node: object) -> list[str]:
    refs: list[str] = []
    if isinstance(node, dict):
        if "$ref" in node and isinstance(node["$ref"], str):
            refs.append(node["$ref"])
        for value in node.values():
            refs.extend(_collect_refs(value))
    elif isinstance(node, list):
        for item in node:
            refs.extend(_collect_refs(item))
    return refs


def test_extensions_catalog_metadata_and_components() -> None:
    """Pastikan 18 komponen kustom dan 6 palet pastel terdaftar lengkap."""
    ext = json.loads(EXTENSIONS_PATH.read_text(encoding="utf-8"))
    assert ext["protocolVersion"] == "1.0"
    assert ext["extends"] == "https://dasa.design/a2ui/v1_0/catalog.json"
    assert ext["surfaceExtensions"]["palette"]["enum"] == EXPECTED_PALETTES
    assert set(ext["components"].keys()) == EXPECTED_CUSTOM_COMPONENTS

    assert ext["components"]["Navbar"]["allowedParents"] == ["Surface", "AppShell", "Column"]
    assert ext["components"]["Sidebar"]["allowedParents"] == ["Surface", "AppShell"]
    assert ext["components"]["AppShell"]["allowedParents"] == ["Surface"]
    assert ext["components"]["Toast"]["allowedParents"] == ["Surface"]


def test_extensions_refs_and_separation_from_css() -> None:
    """Pastikan $ref valid terhadap common_types.json dan skema tidak memuat kelas CSS Dasa."""
    ext = json.loads(EXTENSIONS_PATH.read_text(encoding="utf-8"))
    common_types = json.loads(COMMON_TYPES_PATH.read_text(encoding="utf-8"))

    for ref in _collect_refs(ext):
        assert ref.startswith("common_types.json#/$defs/"), f"Ref tidak terduga: {ref}"
        def_name = ref.split("#/$defs/", 1)[1]
        assert def_name in common_types["$defs"], f"$defs/{def_name} tidak ada di common_types.json"

    raw = EXTENSIONS_PATH.read_text(encoding="utf-8")
    for forbidden in ("navbar__brand", "sidebar__nav", "alert--dismissible", "toast-region", "table-wrap"):
        assert forbidden not in raw, f"Kelas CSS '{forbidden}' tidak boleh berada di dasa-extensions.json"


def test_extensions_mapped_and_classes_exist_in_v2_css() -> None:
    """Pastikan seluruh komponen ekstensi dipetakan di mapping.json dan kelas CSS-nya ada di v2/*.css."""
    mapping = json.loads(MAPPING_PATH.read_text(encoding="utf-8"))
    css_text = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "v2").glob("*.css"))

    assert mapping["extensionCatalogId"] == "https://dasa.design/a2ui/v1_0/dasa-extensions.json"
    assert EXPECTED_CUSTOM_COMPONENTS.issubset(set(mapping["components"].keys()))

    for cls in (
        "navbar",
        "sidebar",
        "app-shell",
        "accordion",
        "dropdown",
        "avatar",
        "badge",
        "alert",
        "toast-region",
        "empty-state",
        "skeleton",
        "stat",
        "table",
        "pagination",
        "breadcrumb",
        "tooltip",
        "fieldset",
        "switch",
    ):
        assert f".{cls}" in css_text, f"Kelas .{cls} tidak ditemukan di v2/*.css"
