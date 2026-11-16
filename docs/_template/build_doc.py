#!/usr/bin/env python3
"""Bangun dokumen HTML mandiri dari docs/_src/*.body.html menggunakan template bersama.

Pemakaian (dari akar repo):
    python docs/_template/build_doc.py                 # bangun semua docs/_src/*.body.html
    python docs/_template/build_doc.py nama            # bangun docs/_src/nama.body.html saja

Hasil: docs/<nama>.html. CSS dan JS di-inline, tanpa CDN.

Baris pertama berkas *.body.html harus komentar metadata JSON:
    <!--meta {"title": "Judul", "subtitle": "Kalimat singkat", "eyebrow": "Kategori", "date": "2026-11-14", "status": "Draf"} -->

Daftar isi dibuat otomatis dari <h2> dan <h3> (id ditambahkan bila belum ada).
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # docs/
TEMPLATE_DIR = ROOT / "_template"
SRC_DIR = ROOT / "_src"

META_RE = re.compile(r"^\s*<!--meta\s*(\{.*?\})\s*-->", re.S)
HEAD_RE = re.compile(r"<(h[23])(\s[^>]*)?>(.*?)</\1>", re.S)
TAG_RE = re.compile(r"<[^>]+>")


def slugify(text: str, used: set) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", html.unescape(TAG_RE.sub("", text)).lower()).strip("-") or "bagian"
    slug, n = base, 2
    while slug in used:
        slug, n = f"{base}-{n}", n + 1
    used.add(slug)
    return slug


def add_ids_and_toc(body: str):
    used, toc = set(), []

    def repl(m):
        tag, attrs, inner = m.group(1), m.group(2) or "", m.group(3)
        idm = re.search(r'\sid="([^"]+)"', attrs)
        if idm:
            hid = idm.group(1)
            used.add(hid)
        else:
            hid = slugify(inner, used)
            attrs += f' id="{hid}"'
        label = html.unescape(TAG_RE.sub("", inner)).strip()
        toc.append((tag, hid, label))
        return f"<{tag}{attrs}>{inner}</{tag}>"

    body = HEAD_RE.sub(repl, body)
    links = "\n".join(
        f'      <a href="#{hid}"{" class=\"is-sub\"" if tag == "h3" else ""}>{html.escape(label)}</a>'
        for tag, hid, label in toc
    )
    return body, links


def build(name: str) -> Path:
    src = SRC_DIR / f"{name}.body.html"
    raw = src.read_text(encoding="utf-8")
    m = META_RE.match(raw)
    if not m:
        raise SystemExit(f"{src}: baris pertama harus komentar <!--meta {{...}} -->")
    meta = json.loads(m.group(1))
    body, toc = add_ids_and_toc(raw[m.end():].lstrip("\n"))

    parts = [p for p in (meta.get("date"), meta.get("status")) if p]
    out = (TEMPLATE_DIR / "template.html").read_text(encoding="utf-8")
    values = {
        "TITLE": html.escape(meta["title"]),
        "SUBTITLE": html.escape(meta.get("subtitle", "")),
        "EYEBROW": html.escape(meta.get("eyebrow", "Dokumen")),
        "META": html.escape(" · ".join(parts)),
        "TOC": toc,
        "BODY": body,
        "CSS": (TEMPLATE_DIR / "doc.css").read_text(encoding="utf-8"),
        "JS": (TEMPLATE_DIR / "doc.js").read_text(encoding="utf-8"),
    }
    for key, val in values.items():
        out = out.replace("{{" + key + "}}", val)
    dest = ROOT / f"{name}.html"
    dest.write_text(out, encoding="utf-8")
    return dest


def main(argv):
    names = argv or sorted(p.name[: -len(".body.html")] for p in SRC_DIR.glob("*.body.html"))
    if not names:
        raise SystemExit("Tidak ada berkas di docs/_src/*.body.html")
    for n in names:
        print("OK", build(n))


if __name__ == "__main__":
    main(sys.argv[1:])
