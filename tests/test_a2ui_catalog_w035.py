"""Unit test kontrak skema A2UI v1.0 pada v2/a2ui/catalog.json (W-035 / T20)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "v2" / "a2ui" / "catalog.json"
COMMON_TYPES_PATH = ROOT / "v2" / "a2ui" / "common_types.json"

EXPECTED_COMPONENTS = {
    "Text",
    "Image",
    "Icon",
    "Video",
    "AudioPlayer",
    "Row",
    "Column",
    "List",
    "Card",
    "Tabs",
    "Modal",
    "Divider",
    "Button",
    "TextField",
    "CheckBox",
    "ChoicePicker",
    "Slider",
    "DateTimeInput",
}

EXPECTED_FUNCTIONS = {
    "required",
    "regex",
    "length",
    "numeric",
    "email",
    "formatString",
    "formatNumber",
    "formatCurrency",
    "formatDate",
    "pluralize",
    "openUrl",
    "and",
    "or",
    "not",
}

FORBIDDEN_DASA_CSS_TOKENS = (
    "text--h1",
    "text--body",
    "btn--",
    "tabs-group",
    "choice-chips",
    "choice-segmented",
    "choice-cards",
    "audio-player",
    "data-palette",
    "data-device",
)


def _collect_refs(node: object) -> list[str]:
    """Kumpulkan seluruh nilai $ref secara rekursif dari node JSON."""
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


def _resolve_pointer(doc: dict, pointer: str) -> object:
    """Resolve JSON Pointer (#/a/b) pada dokumen JSON."""
    if not pointer.startswith("#/"):
        raise KeyError(f"Pointer tidak valid: {pointer}")
    current: object = doc
    for part in pointer[2:].split("/"):
        if not isinstance(current, dict) or part not in current:
            raise KeyError(f"Bagian pointer '{part}' tidak ditemukan untuk '{pointer}'")
        current = current[part]
    return current


def test_catalog_metadata_and_counts() -> None:
    """Pastikan metadata utama, 18 komponen dasar, dan 14 fungsi standar lengkap."""
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))

    assert catalog["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert catalog["protocolVersion"] == "1.0"
    assert catalog["catalogId"] == "https://dasa.design/a2ui/v1_0/catalog.json"
    assert catalog["title"] == "Dasa Basic"
    assert isinstance(catalog.get("instructions"), str) and len(catalog["instructions"]) > 20

    assert set(catalog["components"].keys()) == EXPECTED_COMPONENTS
    assert set(catalog["functions"].keys()) == EXPECTED_FUNCTIONS
    assert isinstance(catalog.get("$defs"), dict) and len(catalog["$defs"]) >= 1


def test_catalog_refs_resolve_locally() -> None:
    """Pastikan semua $ref internal dan common_types.json#/$defs/... dapat di-resolve."""
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    common_types = json.loads(COMMON_TYPES_PATH.read_text(encoding="utf-8"))

    refs = _collect_refs(catalog)
    assert len(refs) > 0

    for ref in refs:
        if ref.startswith("#/"):
            _resolve_pointer(catalog, ref)
        elif ref.startswith("common_types.json#/"):
            _resolve_pointer(common_types, "#" + ref.split("#", 1)[1])
        else:
            raise AssertionError(f"Referensi eksternal tidak terduga: {ref}")


def test_catalog_separates_schema_from_dasa_css_classes() -> None:
    """Pastikan catalog.json murni kontrak agen tanpa kelas CSS Dasa."""
    raw = CATALOG_PATH.read_text(encoding="utf-8")
    for token in FORBIDDEN_DASA_CSS_TOKENS:
        assert token not in raw, f"Kelas CSS Dasa '{token}' tidak boleh berada di catalog.json"
