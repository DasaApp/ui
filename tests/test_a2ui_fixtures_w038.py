"""Unit test validasi 36 fixture JSON A2UI terhadap skema catalog.json & dasa-extensions.json (W-038 / T23)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURES_DIR = ROOT / "tests" / "a2ui" / "fixtures"
CATALOG_PATH = ROOT / "v2" / "a2ui" / "catalog.json"
EXTENSIONS_PATH = ROOT / "v2" / "a2ui" / "dasa-extensions.json"


def _schema_props_and_required(schema: dict) -> tuple[dict, list[str]]:
    props = dict(schema.get("properties", {}))
    req = list(schema.get("required", []))
    for sub in schema.get("allOf", []):
        props.update(sub.get("properties", {}))
        req.extend(sub.get("required", []))
    return props, req


def test_every_component_has_fixture() -> None:
    """Pastikan semua 18 komponen dasar dan 18 komponen ekstensi memiliki fixture JSON."""
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    ext = json.loads(EXTENSIONS_PATH.read_text(encoding="utf-8"))
    all_expected = set(catalog["components"].keys()) | set(ext["components"].keys())

    index = json.loads((FIXTURES_DIR / "index.json").read_text(encoding="utf-8"))
    assert len(index) == 36
    assert set(index) == all_expected
    for name in index:
        assert (FIXTURES_DIR / f"{name}.json").exists()


def test_fixtures_conform_to_catalog_schemas() -> None:
    """Validasi struktur root, required fields, enum, dan allowedParents pada setiap fixture."""
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    ext = json.loads(EXTENSIONS_PATH.read_text(encoding="utf-8"))
    schemas = {**catalog["components"], **ext["components"]}

    index = json.loads((FIXTURES_DIR / "index.json").read_text(encoding="utf-8"))
    for name in index:
        payload = json.loads((FIXTURES_DIR / f"{name}.json").read_text(encoding="utf-8"))
        assert payload["root"] in payload["components"]
        assert payload["components"][payload["root"]]["component"] == name

        for cid, comp in payload["components"].items():
            ctype = comp["component"]
            assert ctype in schemas, f"{name}.json ({cid}): komponen '{ctype}' tidak dikenal"
            schema = schemas[ctype]
            props, req = _schema_props_and_required(schema)
            for r in req:
                assert r in comp, f"{name}.json ({cid}): properti wajib '{r}' hilang"
            for k, v in comp.items():
                if k in props and isinstance(props[k], dict) and "enum" in props[k]:
                    assert v in props[k]["enum"], f"{name}.json ({cid}): '{k}={v}' di luar enum"

            # Validasi allowedParents untuk root -> Surface
            if cid == payload["root"] and "allowedParents" in schema:
                assert "Surface" in schema["allowedParents"], (
                    f"{name}.json ({cid}): '{ctype}' tidak diizinkan langsung di Surface"
                )
