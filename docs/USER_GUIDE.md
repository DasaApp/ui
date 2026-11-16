# Panduan Pengguna — Dasa Design System v2 & Implementasi A2UI

Dokumen ini menjelaskan cara menggunakan kontrak katalog **A2UI v1.0** bersama **Dasa Design System v2**, baik untuk agen AI penyusun antarmuka maupun pengembang frontend/renderer.

> **Versi Interaktif HTML:** Baca pengenalan lengkap di [v2/a2ui-overview.html](../v2/a2ui-overview.html) (asal-usul A2UI, beda dengan Design System, &amp; implementasi Django/framework lain), buka [v2/a2ui-guide.html](../v2/a2ui-guide.html) untuk melihat contoh payload JSON A2UI berdampingan dengan hasil render visual serta pengalih palet pastel, tema, dan perangkat secara langsung, atau lihat semua 36 komponen sekaligus di [v2/a2ui/gallery.html](../v2/a2ui/gallery.html).

---

## 1. Kategori: Implementasi A2UI

### Arsitektur Kontrak Terpisah
Dasa memisahkan **skema agen** dari **detail kelas CSS renderer**:
1. **Skema Agen (`v2/a2ui/catalog.json`):** Berisi 18 komponen dasar A2UI v1.0 (*Dasa Basic*) dan 14 fungsi standar (`required`, `email`, `formatCurrency`, dll.) tanpa nama kelas CSS Dasa.
2. **Ekstensi Kustom (`v2/a2ui/dasa-extensions.json`):** Mendaftarkan 18 komponen khas Dasa (`Navbar`, `Sidebar`, `AppShell`, `Accordion`, `Dropdown`, `Avatar`, `Badge`, `Alert`, `Toast`, `EmptyState`, `Skeleton`, `Stat`, `Table`, `Pagination`, `Breadcrumb`, `Tooltip`, `Fieldset`, `Switch`) beserta `surfaceExtensions` (`palette`, `theme`, `device`).
3. **Pemetaan Renderer (`v2/a2ui/mapping.json`):** Menerjemahkan setiap komponen, varian, dan properti A2UI ke kelas CSS dan hook JS Dasa UI v2 (mis. `Row` &rarr; `.cluster`, `Column` &rarr; `.stack`, `Tabs` &rarr; `.tabs-group` + `DasaUI.initTabs`, `Modal` &rarr; `dialog.modal` + `DasaUI.initModals`).

### Langkah Menggunakan Renderer Referensi di Halaman HTML
1. Muat stylesheet dan skrip inti Dasa UI v2:
   - `v2/styles.css`
   - `v2/dasa-ui.js`
   - `v2/a2ui/renderer.js`
2. Ambil berkas `v2/a2ui/mapping.json`, lalu panggil:
   ```js
   window.DasaA2UIRenderer.renderSurface(targetElement, a2uiPayload, mapping);
   ```
3. Atur tampilan surface melalui properti opsional pada payload (`palette`: `mint|sky|peach|lavender|sakura|butter|aqua|lilac`, `theme`: `light|dark`, `device`: `compact|regular|large|tv`) atau langsung pada atribut `<html data-palette="..." data-theme="..." data-device="...">`.

### Menjalankan Uji & Galeri
- Validasi skema & fixture JSON: `uv run pytest tests/test_a2ui_catalog_w035.py tests/test_a2ui_mapping_w036.py tests/test_a2ui_extensions_w037.py tests/test_a2ui_fixtures_w038.py --no-cov`
- Uji luapan viewport dasar: `uv run python tests/device/check_overflow.py`
- Uji E2E Playwright (termasuk galeri 36 komponen & panduan HTML): `uv run pytest -m e2e --no-cov`

---

## 2. Integrasi Runtime A2UI v1.0 & Django / HTMX (Fase 3)

### Menggunakan Web Component `<dasa-a2ui-surface>` (Tanpa Build)
Elemen kustom `<dasa-a2ui-surface>` merender ke **light DOM** sehingga seluruh token dan komponen Dasa UI v2 langsung aktif tanpa bundler:

```html
<dasa-a2ui-surface
  id="panel-agen"
  surface-id="onboarding"
  palette="sakura"
  mapping-url="/static/dasa/v2/a2ui/mapping.json">
</dasa-a2ui-surface>

<script src="/static/dasa/v2/dasa-ui.js"></script>
<script src="/static/dasa/v2/a2ui/runtime.js"></script>
<script src="/static/dasa/v2/a2ui/functions.js"></script>
<script src="/static/dasa/v2/a2ui/renderer.js"></script>
<script src="/static/dasa/v2/a2ui/surface-element.js"></script>
```

### Pola Integrasi Django + Cotton + HTMX
1. **Komponen Cotton (`templates/cotton/a2ui_surface.html`):** Bungkus `<dasa-a2ui-surface>` dengan atribut `palette`, `theme`, `device`, dan `mapping-url`.
2. **Menangkap `a2ui:action`:** Dengarkan event `a2ui:action` pada `<dasa-a2ui-surface>`, lalu kirim `e.detail` (termasuk `context` dan `dataModel`) ke endpoint Django via `fetch` atau `htmx.ajax('POST', ...)`.
3. **Respons Inkremental:** Django view dapat mengembalikan array pesan JSON A2UI (`updateDataModel`, `updateComponents`, atau `deleteSurface`) lalu meneruskannya ke `surfaceEl.processMessages(messages)`.

