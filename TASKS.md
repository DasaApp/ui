# TASKS — Kesiapan device Dasa UI v2

Sumber temuan: [docs/a2ui-vs-dasa-ui.html](docs/a2ui-vs-dasa-ui.html) (bagian 3, bug B1–B3). Urutan: T0 dulu, lalu T1–T3.

- [x] T0 — Uji luapan horizontal otomatis (viewport 320–1920)
  - **Kategori:** Kesiapan device v2
  - **Story Points:** 3
  - **Allowed Paths:** tests/device/, rakit.yaml
  - **Given-When-Then (GWT):**
    - **Given:** `v2/style-guide.html` dan `docs/_template` tersaji dari server lokal, dan Chrome headless tersedia
    - **When:** skrip `uv run python tests/device/check_overflow.py` memuat halaman di lebar 320, 375, 768, 1024, 1440, 1920 px
    - **Then:** skrip mencetak `scrollWidth`, `clientWidth`, dan elemen penyebab per lebar, lalu keluar dengan kode non-nol bila ada luapan horizontal; `rakit.yaml` `verification.test_command` menunjuk ke skrip ini
  - **Cakupan:** Skrip memakai pustaka standar Python (tanpa dependensi baru). Sebelum T1–T3 selesai, skrip HARUS gagal di 1024 px (B1) dan 320 px (B2); itu bukti tesnya valid. Ganti `lint_command` dan `test_command` di `rakit.yaml` yang sebelumnya memakai ruff/pytest (repo ini murni CSS, tanpa `pyproject.toml`).

- [x] T1 — Perbaiki `.container` meluap di dalam grid/flex (B1)
  - **Kategori:** Kesiapan device v2
  - **Story Points:** 1
  - **Allowed Paths:** v2/components.css
  - **Given-When-Then (GWT):**
    - **Given:** `.container` ditempatkan sebagai item grid (mis. `.doc-main` di `.doc-layout`) pada viewport 1024 px
    - **When:** halaman dimuat
    - **Then:** lebar `.container` tidak melebihi kolom grid-nya dan tidak ada scroll horizontal (T0 lulus di 1024 px)
  - **Cakupan:** Tambahkan `width: 100%` pada `.container` (aturan di sekitar baris 62). Pastikan tampilan 375/768/1440/1920 px tidak berubah. Jangan mengubah file selain `v2/components.css`.

- [x] T2 — Dropdown tidak melewati tepi layar sempit (B2)
  - **Kategori:** Kesiapan device v2
  - **Story Points:** 2
  - **Allowed Paths:** v2/components.css, v2/style-guide.html
  - **Given-When-Then (GWT):**
    - **Given:** `<details class="dropdown">` dibuka pada viewport 320 px, pemicunya berada di sisi kanan
    - **When:** menu terbuka
    - **Then:** seluruh `.dropdown__menu` berada di dalam viewport tanpa menambah scroll horizontal (T0 lulus di 320 px)
  - **Cakupan:** Menu tidak boleh bergantung pada pemakai menambah `.dropdown--end`. Pertahankan perilaku desktop. Perbarui contoh di style-guide bila perlu.

- [x] T3 — Target sentuh 44 px untuk semua kontrol interaktif (B3)
  - **Kategori:** Kesiapan device v2
  - **Story Points:** 2
  - **Allowed Paths:** v2/components.css
  - **Given-When-Then (GWT):**
    - **Given:** perangkat dengan `pointer: coarse`
    - **When:** `.pagination__item`, `.tabs__link`, item `.dropdown__menu`, link `.sidebar__nav`, `.switch`, dan `summary` accordion dirender
    - **Then:** tinggi dan lebar tiap target ≥ `var(--touch-target)` (44 px); tampilan pada `pointer: fine` tidak berubah
  - **Cakupan:** Perluas blok `@media (pointer: coarse)` (sekitar baris 679). Verifikasi dengan emulasi sentuh di Chrome DevTools/headless dan catat hasil ukur di `rakit sync --note`.

- [x] T4 — Uji E2E Playwright: menu dropdown terbuka di 320 px (bukti visual)
  - **Kategori:** Kesiapan device v2
  - **Story Points:** 3
  - **Allowed Paths:** pyproject.toml, uv.lock, .gitignore, tests/e2e/
  - **Given-When-Then (GWT):**
    - **Given:** `v2/style-guide.html` tersaji dari server lokal dan Chromium Playwright terpasang lewat `uv`
    - **When:** uji E2E membuka halaman di 320×640 dan mengklik pemicu `<details class="dropdown">`
    - **Then:** seluruh `.dropdown__menu` berada di dalam viewport dan tepat di bawah pemicunya; uji menyimpan tangkapan layar PNG dan video MP4; MP4 dan artefak lain TIDAK masuk git
  - **Cakupan:** Tambah `playwright` sebagai dependensi dev lewat `uv add --dev playwright`, lalu `uv run playwright install chromium`. Video ke `tests/e2e/artifacts/` (di `.gitignore`, juga `.rakit/`, `.venv/`, `__pycache__/`). PNG disimpan di `tests/e2e/evidence/` dan dirujuk lewat `rakit verify --test-file`/`--note` (belum ada unggah ke RAKIT). Jalankan dengan `uv run pytest tests/e2e` atau `rakit verify --e2e`; sesuaikan `e2e_command` di `rakit.yaml` bila perlu (di luar Allowed Paths: catat dan minta persetujuan).

- [x] T5 — Perbaiki posisi menu dropdown di ≤479 px (regresi dari T2/W-003)
  - **Kategori:** Kesiapan device v2
  - **Story Points:** 1
  - **Allowed Paths:** v2/components.css
  - **Given-When-Then (GWT):**
    - **Given:** `<details class="dropdown">` dibuka pada viewport 320 px setelah halaman digulir ke bawah
    - **When:** menu terbuka
    - **Then:** menu berada tepat di bawah pemicu (jarak ≤ 24 px), di dalam viewport, tanpa scroll horizontal; `uv run pytest tests/e2e` (W-005) lulus
  - **Cakupan:** Di blok `@media (max-width: 479px)` `.dropdown__menu` memakai `position: fixed; top: auto`, yang memakai posisi statis dalam koordinat dokumen, sehingga menu muncul ±16.000 px di bawah layar bila halaman digulir. Ganti ke `.dropdown { position: static }` + `.dropdown__menu { position: absolute; top: auto; inset-inline: var(--space-4); }` (prototipe terukur: y=349,9 tepat di bawah pemicu 341,9+8; x 16–304). Jalankan juga `check_overflow.py` (6/6) dan emulasi `pointer: coarse` agar W-004 tidak regresi.

## Fase 0 (Lanjutan) — Fondasi Device & Dokumentasi (0.4–0.8)

- [x] T6 [A2UI] — Dokumentasi rentang viewport (320–1920 px) & sinkronisasi README/SKILL (Fase 0.4 & 0.8)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 1
  - **Allowed Paths:** README.md, SKILL.md, docs/KOMPONEN.md
  - **Given-When-Then (GWT):**
    - **Given:** dokumentasi `README.md`, `SKILL.md`, dan `docs/KOMPONEN.md` dibaca oleh pengembang atau agen AI
    - **When:** memeriksa spesifikasi font, breakpoint, path style-guide, cakupan `dasa-ui.js`, dan rentang layar yang didukung
    - **Then:** dokumentasi menyebut font `DM Sans`, breakpoint 480/600/768/1024/1440/1920 px, path `v1/style-guide.html` & `v2/style-guide.html`, fitur `v2/dasa-ui.js`, rentang 320–1920 px (jam ≤220 px di luar cakupan), serta bersifat aditif/non-breaking tanpa mengubah CSS/JS dasar
  - **Cakupan:** Perbarui bagian yang usang di `README.md` dan `SKILL.md` sesuai temuan bagian 5 `docs/a2ui-vs-dasa-ui.html`, serta tambahkan subbagian batas dukungan viewport di `docs/KOMPONEN.md`. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T7 [A2UI] — Dukungan `viewport-fit=cover`, `dvh`, `prefers-color-scheme`, `forced-colors`, dan `@media print` (Fase 0.5)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 2
  - **Allowed Paths:** v2/tokens.css, v2/components.css, v2/style-guide.html, tests/
  - **Given-When-Then (GWT):**
    - **Given:** halaman yang memuat `v2/styles.css` dibuka pada perangkat dengan poni/safe-area, bar alamat mobile dinamis, preferensi tema gelap OS (`prefers-color-scheme: dark` tanpa atribut `data-theme`), mode kontras tinggi (`forced-colors: active`), atau mode cetak (`@media print`)
    - **When:** halaman dirender pada masing-masing kondisi tersebut
    - **Then:** meta viewport memuat `viewport-fit=cover`, modal/drawer mobile memakai `dvh` (fallback `vh`), mode gelap OS aktif bila `data-theme` tidak disetel, `forced-colors` & `@media print` rapi; komponen dasar Dasa UI tidak berubah dan `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Tambahkan `@media (prefers-color-scheme: dark)` pada `:root:not([data-theme="light"])` di `v2/tokens.css`, tambahkan `100dvh`/`max-height` berbasis `dvh`, blok `@media (forced-colors: active)` dan `@media print` di `v2/components.css`, serta uji otomatis yang relevan. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T8 [A2UI] — Container query (`@container`) untuk adaptasi komponen di dalam panel sempit (Fase 0.6)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/components.css, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** permukaan/wadah `.surface` atau `.card--container` selebar 320–420 px ditempatkan di dalam viewport desktop 1440 px (mis. panel obrolan agen atau sidebar)
    - **When:** komponen `.grid`, `.form-row`, `.cluster`, `.card`, dan `.table-wrap` dirender di dalam wadah tersebut
    - **Then:** tata letak merespons lebar wadah (`container-type: inline-size`) hingga kolom runtuh aman tanpa scroll horizontal, tanpa mengubah layout komponen dasar di luar `.surface` (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Tambahkan kelas wadah `.surface` (dengan `container-type: inline-size`) dan aturan `@container` untuk `.grid--2|3|4`, `.form-row`, dan komponen terkait di `v2/components.css`. Tambahkan demo panel sempit di `v2/style-guide.html` dan pengujian otomatis. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T9 [A2UI] — Profil perangkat `data-device="compact|regular|large|tv"` dan fokus D-pad TV (Fase 0.7)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/tokens.css, v2/components.css, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** atribut `data-device="compact"`, `data-device="regular"`, `data-device="large"`, atau `data-device="tv"` dipasang pada `<html>` atau elemen wadah `.surface`
    - **When:** halaman dirender pada viewport masing-masing (termasuk 1920 px dan 3840 px untuk `tv`)
    - **Then:** token skala, spasi, dan `--container-max` menyesuaikan profil `data-device` (pada `tv` ada overscan ±5% & fokus D-pad); tampilan bawaan tanpa atribut `data-device` tidak berubah (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Definisikan override token per `data-device` di `v2/tokens.css` dan aturan khusus TV/fokus D-pad di `v2/components.css`. Dokumentasikan di `docs/KOMPONEN.md` dan uji di `tests/`. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

## Fase 1 — Katalog Dasar A2UI (14 Komponen)

- [x] T10 [A2UI] — Komponen `Text` (varian tipografi A2UI) dan `Divider` (horizontal & vertikal)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 2
  - **Allowed Paths:** v2/components.css, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** komponen A2UI `Text` dengan properti `variant` (`h1`, `h2`, `h3`, `h4`, `h5`, `body`, `caption`) dan komponen `Divider` (horizontal maupun vertikal di dalam baris flex)
    - **When:** dirender menggunakan kelas `.text--h1` s.d. `.text--h5`, `.text--body`, `.text--caption`, serta `.divider` dan `.divider--vertical`
    - **Then:** varian `.text--*` dan `.divider` merender konsisten di 320–1920 px tanpa meluap; gaya tag HTML standar dan komponen dasar Dasa UI tetap utuh (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Tambahkan kelas varian `.text--*` dan `.divider` / `.divider--vertical` di `v2/components.css`, contoh di `v2/style-guide.html`, dokumentasi di `docs/KOMPONEN.md`, dan pengujian di `tests/`. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T11 [A2UI] — Komponen `Image` dan `Video` (rasio aspek, ukuran, dan `object-fit`)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 2
  - **Allowed Paths:** v2/components.css, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** komponen A2UI `Image` dan `Video` dirender dengan berbagai rasio aspek (`16:9`, `4:3`, `1:1`), mode pemotongan (`cover`, `contain`), dan sudut membulat
    - **When:** dimuat di dalam `.card`, `.grid`, atau `.surface` pada viewport 320, 768, 1024, dan 1920 px
    - **Then:** pembungkus `.media` / kelas rasio menjaga rasio aspek tanpa CLS dan tanpa luapan; komponen dasar dan aturan `img`/`.avatar` eksisting tidak berubah (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Tambahkan kelas `.media`, `.aspect-16-9`, `.aspect-4-3`, `.aspect-1-1`, `.fit-cover`, `.fit-contain`, dan ukuran gambar di `v2/components.css`, lengkapi demo di `v2/style-guide.html`, dokumentasi di `docs/KOMPONEN.md`, dan pengujian. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T12 [A2UI] — Komponen `Icon` (set sprite SVG dasar dan kelas ukuran)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 2
  - **Allowed Paths:** v2/components.css, v2/icons.svg, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** elemen `<svg class="icon">` merujuk simbol dari sprite SVG Dasa UI dengan modifier ukuran (`.icon--sm`, `.icon--md`, `.icon--lg`) di dalam tombol, input, alert, atau teks
    - **When:** halaman dirender dalam tema terang, gelap, maupun palet pastel
    - **Then:** ikon mewarisi `currentColor`, sejajar vertikal, dan berukuran konsisten (16/20/24 px); komponen dasar `.btn`, `.alert`, dan `.card__icon` tidak terganggu (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Buat sprite `v2/icons.svg` (ikon esensial untuk A2UI: search, check, close, info, warning, error, chevron, calendar, clock, user, arrow, dll.) dan kelas `.icon` di `v2/components.css`. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T13 [A2UI] — Komponen `AudioPlayer` (pemutar audio selaras token Dasa)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 2
  - **Allowed Paths:** v2/components.css, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** komponen A2UI `AudioPlayer` dirender dengan pembungkus `.audio-player` (judul/label trek, elemen `<audio controls>` atau kontrol kustom ringan)
    - **When:** ditampilkan pada viewport 320–1920 px dan perangkat sentuh (`pointer: coarse`)
    - **Then:** `.audio-player` selaras token Dasa, tidak meluap di 320 px, dan memiliki target sentuh ≥44 px; komponen dasar Dasa UI tidak terpengaruh (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Tambahkan gaya `.audio-player` beserta elemen judul/meta di `v2/components.css`, contoh di `v2/style-guide.html`, dokumentasi di `docs/KOMPONEN.md`, dan pengujian. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T14 [A2UI] — Tata letak `Row` (`.cluster`) dan `Column` (`.stack`): modifier `align`, `justify`, dan `weight`
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 2
  - **Allowed Paths:** v2/components.css, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** komponen `Row` dan `Column` A2UI mengatur perataan anak (`align`: start, center, end, stretch; `justify`: start, center, end, between, around) serta proporsi ruang (`weight`: 1, 2, 3, auto)
    - **When:** dipetakan ke kelas utilitas `.cluster` / `.stack` dan `.flex-1`, `.flex-2`, `.flex-3`
    - **Then:** modifier tata letak bekerja sesuai spesifikasi A2UI tanpa meluap di layar sempit; perilaku default `.cluster`/`.stack` dan komponen dasar tetap utuh (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Lengkapi modifier `.cluster--*`, `.stack--*`, `.items-*`, `.justify-*`, dan `.weight-*` / `.flex-*` di `v2/components.css`, dokumentasikan pemetaannya di `docs/KOMPONEN.md`, dan tambahkan uji. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T15 [A2UI] — Komponen `List` (daftar berbaris/berkartu untuk template `children` berulang)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 2
  - **Allowed Paths:** v2/components.css, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** komponen A2UI `List` merender sekumpulan item berulang (vertikal maupun horizontal/carousel, dengan varian berbatas garis `.list--divided` atau berkartu `.list--cards`, serta opsi batas tinggi `.list--scrollable`)
    - **When:** dimuat pada viewport 320–1920 px dan `pointer: coarse`
    - **Then:** setiap `.list__item` rapi, target sentuh ≥44 px, dan bisa digulir dalam wadah tanpa luapan halaman; komponen `.card`, `.table`, dan `.navbar` tidak berubah (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Tambahkan `.list`, `.list__item`, `.list--divided`, `.list--cards`, `.list--horizontal`, dan `.list--scrollable` di `v2/components.css`, contoh di `v2/style-guide.html`, dokumentasi di `docs/KOMPONEN.md`, dan pengujian. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T16 [A2UI] — Komponen `Tabs` lengkap (panel konten, peran ARIA `tablist/tab/tabpanel`, dan perilaku JS)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/components.css, v2/dasa-ui.js, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** struktur `.tabs-group` dengan `<div class="tabs" role="tablist">`, tombol `<button class="tabs__link" role="tab" aria-controls="...">`, dan panel `<div class="tabs__panel" role="tabpanel">`
    - **When:** pengguna mengklik tab atau menekan tombol panah Kiri/Kanan/Home/End pada keyboard
    - **Then:** `dasa-ui.js` memindahkan status aktif & panel dengan navigasi keyboard WAI-ARIA tanpa meluap di 320 px; link `.tabs` statis lama dan JS komponen dasar tetap berfungsi normal (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Perluas `.tabs` & `.tabs__panel` di `v2/components.css`, tambahkan `DasaUI.initTabs` (klik + navigasi keyboard WAI-ARIA) di `v2/dasa-ui.js`, perbarui `v2/style-guide.html`, `docs/KOMPONEN.md`, dan tambahkan uji E2E/unit. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T17 [A2UI] — Komponen `Modal` interaktif (`<dialog>`, buka/tutup, dan focus trap di `dasa-ui.js`)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/components.css, v2/dasa-ui.js, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** elemen `<dialog class="modal">` atau `.modal__overlay` dengan pemicu `data-modal-open="<id>"` dan tombol tutup `data-modal-close`
    - **When:** pemicu diklik, tombol Escape ditekan, atau backdrop diklik pada desktop maupun mobile (bottom-sheet <480 px)
    - **Then:** modal buka/tutup mulus dengan focus trap & API `DasaUI.openModal`/`closeModal`; markup `.modal__overlay` statis dan komponen dasar lain tetap utuh (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Tambahkan dukungan `<dialog class="modal">` (termasuk `::backdrop` dan posisi bottom-sheet di <480 px) di `v2/components.css`, implementasikan `DasaUI.openModal`/`closeModal`/`initModals` di `v2/dasa-ui.js`, perbarui `v2/style-guide.html`, `docs/KOMPONEN.md`, dan tambahkan pengujian. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T18 [A2UI] — Input form A2UI: keadaan galat/valid `TextField`, `DateTimeInput`, dan `Slider` (`input[type="range"]`)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/components.css, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** elemen `.field` dengan keadaan validasi (`.field--error`, `aria-invalid="true"`, `:user-invalid`, `.field__error`, `.field__hint`), input tanggal/waktu (`input[type="date|time|datetime-local"]`), serta komponen `Slider` (`input[type="range"].slider`)
    - **When:** dirender pada tema terang/gelap, viewport 320–1920 px, dan `pointer: coarse`
    - **Then:** keadaan galat memakai `--color-danger`, `DateTimeInput` seragam, dan `.slider` memenuhi target sentuh ≥44 px; `.field` normal tanpa status galat tidak berubah (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Tambahkan gaya validasi form, penyesuaian `DateTimeInput`, dan komponen `.slider` di `v2/components.css`, contoh di `v2/style-guide.html`, dokumentasi di `docs/KOMPONEN.md`, serta pengujian. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

- [x] T19 [A2UI] — Komponen `ChoicePicker` (varian chip, segmented, dan daftar kartu; satu & banyak pilihan)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/components.css, v2/style-guide.html, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** komponen A2UI `ChoicePicker` dirender sebagai grup radio (`mutuallyExclusive`) atau checkbox (`multipleSelection`) dalam tiga tampilan: `.choice-chips` (pil/chip), `.choice-segmented` (kontrol bersegmen), dan `.choice-cards` (kartu pilihan seperti di ilustrasi A2UI)
    - **When:** pengguna memilih opsi lewat klik, sentuhan (`pointer: coarse`, tinggi ≥44 px), atau keyboard (`:focus-visible`) pada viewport 320–1920 px
    - **Then:** opsi terpilih & fokus terlihat tegas tanpa luapan di 320 px; `.field__checkbox` dan komponen dasar lain tetap utuh (non-breaking); `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Tambahkan `.choice-chips`, `.choice-segmented`, dan `.choice-cards` berbasis `<label>` + `<input type="radio|checkbox">` murni CSS (`:checked` / `:has(:checked)`) di `v2/components.css`, contoh di `v2/style-guide.html`, dokumentasi di `docs/KOMPONEN.md`, dan pengujian. Seluruh aturan CSS dan perilaku JS bersifat **aditif (non-breaking)**: dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dasar Dasa UI v1/v2 yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`). Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` (6/6 viewport) dan `uv run pytest tests/e2e`.

## Fase 2 — Kontrak Katalog A2UI & Galeri Uji

- [x] T20 [A2UI] — Skema `v2/a2ui/catalog.json` "Dasa Basic" sesuai standar A2UI v1.0
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/a2ui/, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** spesifikasi resmi A2UI v1.0 (`basic_catalog.json`) dengan 18 komponen dasar dan 14 fungsi standar
    - **When:** skema `v2/a2ui/catalog.json` divalidasi dengan JSON Schema dan diinspeksi untuk kontrak agen
    - **Then:** `catalog.json` memuat `catalogId`, `protocolVersion`, `instructions`, 18 `components`, 14 `functions`, dan `$defs` tanpa mencampur kelas CSS Dasa; seluruh uji regresi tetap lulus
  - **Cakupan:** Buat berkas `v2/a2ui/catalog.json` ("Dasa Basic") mengikuti struktur resmi A2UI v1.0 (`https://a2ui.org/specification/v1_0/catalogs/basic/catalog.json`) dengan `catalogId` Dasa, `protocolVersion: "1.0"`, `instructions` untuk agen, 18 komponen dasar (`Text`, `Image`, `Icon`, `Video`, `AudioPlayer`, `Row`, `Column`, `List`, `Card`, `Tabs`, `Modal`, `Divider`, `Button`, `TextField`, `CheckBox`, `ChoicePicker`, `Slider`, `DateTimeInput`), 14 fungsi (`required`, `regex`, `length`, `numeric`, `email`, `formatString`, `formatNumber`, `formatCurrency`, `formatDate`, `pluralize`, `openUrl`, `and`, `or`, `not`), `allowedParents` bila relevan, dan `$defs`. Skema ini murni kontrak agen (tidak memuat nama kelas CSS Dasa). Tambahkan unit test validasi skema JSON di `tests/`. Wajib non-breaking (`v1/` & `v2/` tidak berubah).

- [x] T21 [A2UI] — Berkas pemetaan renderer `v2/a2ui/mapping.json` (A2UI ke kelas CSS Dasa UI v2)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/a2ui/, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** 18 komponen dasar pada `v2/a2ui/catalog.json` dan sistem kelas CSS Dasa UI v2 (`v2/components.css`, `v2/tokens.css`, `v2/palettes.css`)
    - **When:** renderer membaca `v2/a2ui/mapping.json` untuk menerjemahkan komponen, varian, dan properti A2UI ke markup/kelas Dasa UI v2
    - **Then:** setiap komponen dan varian di `catalog.json` memiliki pemetaan kelas CSS, tag HTML, atau hook JS Dasa UI v2 yang eksplisit dan teruji tanpa mengubah CSS dasar `v1/` maupun `v2/`
  - **Cakupan:** Buat `v2/a2ui/mapping.json` terpisah dari `catalog.json` untuk memetakan 18 komponen dasar A2UI (serta properti seperti `variant`, `align`, `justify`, `weight`, `orientation`, `fit`, `displayStyle`, `checkable`, `validation`) ke kelas CSS dan atribut Dasa UI v2 (mis. `.text--h1`..`.text--caption`, `.row`/`.column`, `.list`, `.card`, `.tabs-group`, `dialog.modal`, `.divider`, `.btn`, `.field`, `.choice-chips`/`.choice-segmented`/`.choice-cards`, `.slider`, `.media`, `.icon`, `.audio-player`, `data-palette`, `data-device`, `data-theme`). Tambahkan test konsistensi antara `catalog.json` dan `mapping.json` di `tests/` dan ringkasannya di `docs/KOMPONEN.md`. Wajib non-breaking.

- [x] T22 [A2UI] — Ekstensi katalog komponen kustom Dasa UI (`Navbar`, `Sidebar`, `AppShell`, `Alert`, `Stat`, `Table`, palet pastel, dll.)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/a2ui/, docs/KOMPONEN.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** komponen khas Dasa UI v2 yang belum ada di A2UI Basic (`Navbar`, `Sidebar`, `AppShell`, `Accordion`, `Dropdown`, `Avatar`, `Badge`, `Alert`, `Toast`, `EmptyState`, `Skeleton`, `Stat`, `Table`, `Pagination`, `Breadcrumb`, `Tooltip`, `Fieldset`, `Switch`, dan palet pastel)
    - **When:** ekstensi katalog Dasa didaftarkan mengikuti format skema A2UI v1.0 dan dipetakan di `v2/a2ui/mapping.json`
    - **Then:** seluruh 18 komponen kustom dan palet pastel terdaftar lengkap beserta `allowedParents` dan pemetaan kelas CSS Dasa tanpa merusak kontrak dasar atau style `v1/`/`v2/`
  - **Cakupan:** Daftarkan 18 komponen kustom Dasa UI (`Navbar`, `Sidebar`, `AppShell`, `Accordion`, `Dropdown`, `Avatar`, `Badge`, `Alert`, `Toast`, `EmptyState`, `Skeleton`, `Stat`, `Table`, `Pagination`, `Breadcrumb`, `Tooltip`, `Fieldset`, `Switch`) beserta konfigurasi palet pastel (`sakura`, `matcha`, `ocean`, `peach`, `lavender`, `slate`) dalam ekstensi katalog A2UI (`v2/a2ui/dasa-extensions.json` dan/atau terintegrasi di katalog Dasa), lengkap dengan JSON Schema properti, `allowedParents`, pemetaan di `v2/a2ui/mapping.json`, dokumentasi di `docs/KOMPONEN.md`, dan unit test validasi skema. Wajib non-breaking.

- [x] T23 [A2UI] — Galeri uji & fixture JSON A2UI lintas viewport dengan render & screenshot otomatis
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 5
  - **Allowed Paths:** v2/a2ui/, tests/, docs/KOMPONEN.md
  - **Given-When-Then (GWT):**
    - **Given:** kontrak `v2/a2ui/catalog.json`, ekstensi Dasa, dan `v2/a2ui/mapping.json` serta renderer galeri uji A2UI
    - **When:** suite fixture JSON A2UI per komponen dirender dan diuji via Playwright pada viewport `320`, `768`, `1024`, dan `1920` px
    - **Then:** seluruh fixture lolos validasi skema, ter-render tanpa luapan horizontal (`scrollWidth <= innerWidth`), menghasilkan screenshot otomatis per viewport, dan `check_overflow.py` serta `pytest tests/e2e` lulus
  - **Cakupan:** Buat direktori fixture JSON A2UI (`tests/a2ui/fixtures/`, minimal 1 fixture per komponen dasar dan komponen kustom Dasa), halaman galeri uji/renderer ringan untuk merender fixture memakai `v2/styles.css` + `v2/dasa-ui.js` + `v2/a2ui/mapping.json`, serta skrip/test Playwright di `tests/e2e/` yang memvalidasi skema fixture, memeriksa nol luapan horizontal pada viewport `320`, `768`, `1024`, dan `1920` px, dan menyimpan screenshot otomatis sebagai bukti QA. Wajib non-breaking terhadap `v1/` dan `v2/`.

- [x] T24 [A2UI] — Panduan penggunaan & contoh UI/UX A2UI dalam format HTML interaktif (`v2/a2ui-guide.html`) dan Markdown (`docs/`)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/a2ui-guide.html, docs/, tests/
  - **Given-When-Then (GWT):**
    - **Given:** kontrak `v2/a2ui/catalog.json`, `v2/a2ui/mapping.json`, dan ekstensi kustom Dasa UI v2 telah tersedia
    - **When:** pengguna membuka `v2/a2ui-guide.html` di browser (320–1920 px) atau membaca `docs/USER_GUIDE.md`, `docs/FAQ.md`, dan `docs/HELP.md`
    - **Then:** panduan dan contoh kasus UI/UX (JSON A2UI berdampingan dengan preview visual Dasa UI v2, pengalih palet/tema/device) tampil rapi tanpa luapan di 320 px; `check_overflow.py` & `pytest tests/e2e` lulus
  - **Cakupan:** Buat halaman panduan visual interaktif `v2/a2ui-guide.html` yang menampilkan penjelasan cara kerja A2UI + Dasa UI v2, contoh payload JSON A2UI berdampingan dengan render UI/UX nyata (form, dashboard stat/table, modal/tabs, `ChoicePicker`, alert/toast, switch palet pastel & tema), serta perbarui `docs/USER_GUIDE.md`, `docs/FAQ.md`, dan `docs/HELP.md` untuk alur `Implementasi A2UI`. Tambahkan uji Playwright & cek luapan di `tests/`. Wajib non-breaking terhadap `v1/` dan `v2/`.

## Fase 3 — Runtime Protokol A2UI v1.0 & Integrasi

- [x] T25 [A2UI] — Runtime Protokol A2UI v1.0 (`createSurface`, `updateComponents`, `updateDataModel`, `deleteSurface`, `@path`, dan `a2ui:action`)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 5
  - **Allowed Paths:** v2/a2ui/, tests/, docs/
  - **Given-When-Then (GWT):**
    - **Given:** stream atau array pesan protokol A2UI v1.0 (`createSurface`, `updateComponents`, `updateDataModel`, `deleteSurface`) dengan binding JSON Pointer (`@path`)
    - **When:** runtime A2UI Dasa memproses pesan secara bertahap dan pengguna memicu `Button` atau kontrol aksi
    - **Then:** DOM Dasa UI v2 ter-update inkremental sesuai perubahan data model tanpa render ulang penuh yang merusak state, dan event `a2ui:action` terpancar dengan konteks lengkap; tes lulus
  - **Cakupan:** Buat `v2/a2ui/runtime.js` (atau perluas `v2/a2ui/renderer.js` secara non-breaking) untuk menangani siklus hidup pesan A2UI v1.0 (`createSurface`, `updateComponents`, `updateDataModel`, `deleteSurface`), resolusi JSON Pointer `{"@path": "/..."}` dua arah untuk input (`TextField`, `CheckBox`, `ChoicePicker`, `Slider`, `DateTimeInput`, `Switch`), dan pemancaran `CustomEvent("a2ui:action")` terstruktur. Tambahkan unit test & E2E test di `tests/`. Wajib non-breaking.

- [x] T26 [A2UI] — Evaluator 14 Fungsi Standar A2UI v1.0 & Validasi Form Client-Side (`v2/a2ui/functions.js`)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/a2ui/, tests/, docs/
  - **Given-When-Then (GWT):**
    - **Given:** 14 fungsi standar di `v2/a2ui/catalog.json` (`required`, `regex`, `length`, `numeric`, `email`, `formatString`, `formatNumber`, `formatCurrency`, `formatDate`, `pluralize`, `openUrl`, `and`, `or`, `not`) dan aturan `checks` pada komponen input
    - **When:** runtime mengevaluasi `@call` / `functionCall` dan memvalidasi input formulir A2UI
    - **Then:** fungsi menghasilkan nilai/format yang tepat (termasuk locale `id-ID` untuk mata uang/tanggal bila diminta) dan menandai kontrol gagal dengan `.field--error` + `.field__error` tanpa JS error
  - **Cakupan:** Buat `v2/a2ui/functions.js` yang mengimplementasikan ke-14 fungsi standar A2UI v1.0 secara aman (tanpa `eval`), hubungkan dengan `renderer.js`/`runtime.js` untuk evaluasi ekspresi `{"@call": ...}` serta aturan `checks` pada `TextField`/`CheckBox`/`ChoicePicker` (menampilkan `.field--error` dan `.field__error`), dan lengkapi unit test + uji E2E di `tests/`. Wajib non-breaking.

- [x] T27 [A2UI] — Web Component `<dasa-a2ui-surface>`, Demo Streaming Interaktif, & Panduan Integrasi Django/HTMX
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/a2ui/, v2/a2ui-guide.html, docs/, tests/
  - **Given-When-Then (GWT):**
    - **Given:** runtime `v2/a2ui/runtime.js` dan `v2/a2ui/functions.js` telah tersedia tanpa build/bundler eksternal
    - **When:** pengembang menyematkan `<dasa-a2ui-surface>` di halaman HTML/Django/HTMX atau mencoba simulasi streaming & validasi di `v2/a2ui-guide.html`
    - **Then:** `<dasa-a2ui-surface>` merender ke light DOM dengan CSS Dasa UI v2 aktif, demo interaktif di `v2/a2ui-guide.html` berjalan tanpa luapan 320 px, dan panduan integrasi Django/HTMX terdokumentasi di `docs/`
  - **Cakupan:** Tambahkan definisi Custom Element `<dasa-a2ui-surface>` (light DOM, mendukung atribut `palette`, `theme`, `device`, serta metode `.processMessages(msgs)`), tambahkan contoh interaktif streaming & validasi form di `v2/a2ui-guide.html`, perbarui `docs/USER_GUIDE.md` & `docs/KOMPONEN.md` dengan pola integrasi Django + Cotton/HTMX, dan jalankan uji E2E + `check_overflow.py`. Wajib non-breaking.

## Perbaikan UI/UX & Halaman Edukasi Komprehensif A2UI

- [x] T28 [A2UI] — Perbaikan bug UI/UX: warna teks `Button` di `renderer.js`, `gallery.html` saat served dari `v2/`, toolbar `a2ui-guide.html`, dan klik tunggal tombol tema `style-guide.html`
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 2
  - **Allowed Paths:** v2/a2ui/, v2/a2ui-guide.html, v2/style-guide.html, tests/
  - **Given-When-Then (GWT):**
    - **Given:** bug laporan pengguna: teks tombol A2UI berwarna hitam, `gallery.html` kosong saat server dijalankan dari `v2/`, toolbar `a2ui-guide.html` terlalu mepet tepi, dan tombol tema `style-guide.html` perlu 2x klik di OS dark mode
    - **When:** keempat perbaikan diterapkan dan diuji di Playwright pada viewport `320` px dan `1280` px (termasuk simulasi `color_scheme="dark"`)
    - **Then:** teks `.btn--primary` kontras putih, `gallery.html` merender 36 kartu meski served dari `v2/`, toolbar rapi dalam wadah `.container`, dan 1x klik tombol tema langsung mengubah tema; tes lulus
  - **Cakupan:** (1) Di `v2/a2ui/renderer.js`, pastikan anak `Text` di dalam `Button` tidak memakai warna `.text--body` yang menimpa warna tombol. (2) Sediakan `v2/a2ui/fixtures/` atau bundle lokal agar `v2/a2ui/gallery.html` tetap memuat 36 komponen baik saat HTTP server dijalankan dari root repo maupun dari folder `v2/`. (3) Rapikan `.navbar` di `v2/a2ui-guide.html` dengan wadah `.container` dan padding seimbang. (4) Perbaiki script tombol tema di `v2/style-guide.html` agar mendeteksi `prefers-color-scheme: dark` saat `data-theme` belum diset sehingga 1x klik langsung beralih ke `light`/`dark`. Tambahkan uji regresi di `tests/e2e/`. Wajib non-breaking.

- [x] T29 [A2UI] — Halaman HTML lengkap "Mengenal A2UI": asal-usul, beda dengan Design System, kelebihan/kekurangan, implementasi Django & framework lain, contoh kode komponen, dan dukungan perangkat
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** v2/a2ui-overview.html, v2/a2ui-guide.html, v2/a2ui/gallery.html, docs/, tests/
  - **Given-When-Then (GWT):**
    - **Given:** kebutuhan halaman HTML komprehensif yang menjawab apa itu A2UI, asal-usulnya, perbedaannya dengan Design System/Style, pro-kontra, contoh implementasi Django & framework lain, contoh kode komponen, dan perangkat yang didukung
    - **When:** pengguna membuka `v2/a2ui-overview.html` (dan tautan navigasi dari `v2/a2ui-guide.html` / `v2/a2ui/gallery.html`) pada viewport `320–1920` px
    - **Then:** seluruh bagian informasi, contoh kode (Django/Cotton/HTMX, React, Vue, Lit, Flutter), tabel perbandingan & perangkat tampil lengkap tanpa luapan horizontal di 320 px; tes E2E & `check_overflow.py` lulus
  - **Cakupan:** Buat halaman HTML `v2/a2ui-overview.html` (memakai `v2/styles.css` & `v2/dasa-ui.js`) berisi: (1) Apa itu A2UI & asal-usulnya (Google A2UI v1.0), (2) Perbedaan A2UI vs Design System/Style (Dasa UI), (3) Kelebihan & kekurangan A2UI, (4) Contoh implementasi di Django (Cotton + HTMX + `<dasa-a2ui-surface>`) dan framework lain (Lit `@a2ui/lit`, React/Next.js, Vue, Flutter), (5) Contoh kode komponen A2UI (`TextField`, `ChoicePicker`, `Tabs`, `Modal`, `Table`, `Alert`), (6) Matriks perangkat & ukuran layar yang didukung (`compact`, `regular`, `large`, `tv`, dark mode, forced-colors, print). Tambahkan tautan navigasi di toolbar `v2/a2ui-guide.html` & `v2/a2ui/gallery.html` serta uji Playwright di `tests/e2e/`. Wajib non-breaking.

- [x] T30 [A2UI] — Revisi minor galeri A2UI: margin `Image`/`Video`, `Icon` sprite `icon-*`, tinggi `Sidebar`/`AppShell`, padding `Accordion`, dan `<details>` `Dropdown`
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 2
  - **Allowed Paths:** v2/a2ui/, tests/
  - **Given-When-Then (GWT):**
    - **Given:** temuan visual di `v2/a2ui/gallery.html`: `Image`/`Video` meluber ke kanan (`figure` default margin), `Icon` kosong (kurang prefiks `icon-`), `Navbar`/`Sidebar`/`AppShell` setinggi `100vh`, `Accordion` tanpa `.accordion__body`, dan `Dropdown` bukan `<details><summary>`
    - **When:** `v2/a2ui/renderer.js`, `v2/a2ui/mapping.json`, dan `v2/a2ui/gallery.html` diperbaiki serta diuji di Playwright
    - **Then:** `Image`/`Video` pas di dalam kartu, `Icon` tampil dari `icons.svg`, tinggi kartu `Sidebar`/`AppShell` ringkas, isi `Accordion` rapi dalam `.accordion__body`, dan `Dropdown` bisa diklik buka-tutup; tes lulus
  - **Cakupan:** (1) Reset `margin: 0` pada `figure.media` di `renderer.js`/`gallery.html`. (2) Tambahkan prefiks `icon-` otomatis bila belum ada saat merujuk `icons.svg` di `renderer.js`. (3) Set `height: auto; min-height: 0;` pada `.a2ui-gallery-card .sidebar` & `.app-shell` di `gallery.html`. (4) Bungkus konten `Accordion` dalam `.accordion__body` di `renderer.js`. (5) Render `Dropdown` sebagai `<details class="dropdown"><summary class="btn btn--secondary">...<div class="dropdown__menu">` di `renderer.js` dan perbarui `mapping.json`. Tambahkan uji E2E di `tests/e2e/test_a2ui_gallery_w038.py` atau test baru. Wajib non-breaking.

- [x] T31 [A2UI] — Sinkronisasi 8 nama palet resmi `v2/palettes.css` (`mint`, `sky`, `peach`, `lavender`, `sakura`, `butter`, `aqua`, `lilac`) pada pengalih tema/palet galeri, panduan, dan skema A2UI
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 1
  - **Allowed Paths:** v2/a2ui/, v2/a2ui-guide.html, docs/, tests/
  - **Given-When-Then (GWT):**
    - **Given:** `v2/palettes.css` mendefinisikan 8 palet resmi (`mint`, `sky`, `peach`, `lavender`, `sakura`, `butter`, `aqua`, `lilac`), sedangkan `gallery.html`, `a2ui-guide.html`, `mapping.json`, dan `dasa-extensions.json` sempat memakai `matcha`/`ocean`/`slate`
    - **When:** opsi palet diselaraskan ke 8 palet resmi (+ Dasa Default) dan diuji perubahan palet & tema di Playwright
    - **Then:** memilih palet (mis. `mint`, `sky`, `sakura`) dan tema (`light`/`dark`) langsung mengubah token warna komponen (`Button`, `Tabs`, `ChoicePicker`, `Card`) secara nyata; seluruh tes lulus
  - **Cakupan:** Perbarui daftar palet pada `v2/a2ui/gallery.html`, `v2/a2ui-guide.html`, `v2/a2ui/mapping.json`, `v2/a2ui/dasa-extensions.json`, serta test terkait (`test_a2ui_mapping_w036.py`, `test_a2ui_extensions_w037.py`, `test_a2ui_guide_w039.py`, `test_a2ui_gallery_w038.py`) agar memakai 8 palet resmi `v2/palettes.css` + opsi `default` (menghapus atribut `data-palette`). Wajib non-breaking.

- [x] T32 [A2UI] — Tautan & kartu Panduan A2UI di halaman utama (`index.html`), header `v2/style-guide.html`, dan `docs/USER_GUIDE.md`
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 1
  - **Allowed Paths:** index.html, v2/style-guide.html, docs/, tests/
  - **Given-When-Then (GWT):**
    - **Given:** pengguna membuka halaman portal `index.html` atau `v2/style-guide.html` (user guide v2)
    - **When:** pengguna mencari akses menuju dokumentasi, demo, dan galeri A2UI
    - **Then:** `index.html` menampilkan kartu A2UI (tautan ke `v2/a2ui-overview.html`, `v2/a2ui-guide.html`, `v2/a2ui/gallery.html`) dan `v2/style-guide.html` menyertakan tautan A2UI tanpa luapan di 320 px; tes lulus
  - **Cakupan:** Tambahkan kartu/tautan **A2UI v1.0** di `index.html` (menuju `v2/a2ui-overview.html`, `v2/a2ui-guide.html`, `v2/a2ui/gallery.html`), tambahkan tautan **A2UI** di eyebrow/header `v2/style-guide.html`, lengkapi tautan ke `v2/a2ui-overview.html` di `docs/USER_GUIDE.md`, dan verifikasi nol luapan di 320 px + E2E. Wajib non-breaking.

- [x] T33 [A2UI] — Placeholder `Image` & `Video` di galeri A2UI mengikuti warna palet aktif (`data-palette`)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 1
  - **Allowed Paths:** v2/a2ui/, tests/
  - **Given-When-Then (GWT):**
    - **Given:** fixture `Image.json`, `Video.json`, dan `v2/a2ui/fixtures-bundle.json` memakai SVG `#f5d0dc` hardcoded sehingga tidak berubah saat palet diubah ke `mint` atau `sky`
    - **When:** placeholder SVG dibuat transparan dan `figure.media` di `gallery.html` memakai `var(--color-brand-primary)` & `var(--color-surface-muted)`
    - **Then:** mengganti palet (`sakura` -> `mint` -> `sky`) langsung mengubah warna latar `Image` dan `Video` di `v2/a2ui/gallery.html`; tes lulus
  - **Cakupan:** Ubah SVG placeholder di `tests/a2ui/fixtures/Image.json`, `tests/a2ui/fixtures/Video.json`, dan `v2/a2ui/fixtures-bundle.json` menjadi netral/transparan, tambahkan latar `color-mix` berbasis `--color-brand-primary` pada `.a2ui-gallery-card figure.media` di `v2/a2ui/gallery.html`, serta tambahkan asersi di `tests/e2e/test_a2ui_gallery_w038.py`. Wajib non-breaking.

- [x] T34 [A2UI] — Portal `index.html` (panduan pasang cepat, sumber kode GitHub, lisensi) & 4 contoh halaman (`Landing`, `Login`, `Dashboard`, `Form About`)
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 3
  - **Allowed Paths:** index.html, v2/examples/, tests/
  - **Given-When-Then (GWT):**
    - **Given:** `index.html` belum menampilkan cara penggunaan, tautan sumber kode open-source, dan contoh halaman nyata
    - **When:** `index.html` diperbarui dan 4 halaman contoh di `v2/examples/` (`landing.html`, `login.html`, `dashboard.html`, `form-about.html`) dibuka di Playwright (`320` px & `1280` px)
    - **Then:** seluruh halaman contoh tampil responsif dengan nol luapan horizontal (`scrollWidth <= innerWidth`), tautan dari `index.html` aktif, dan `check_overflow.py` lulus
  - **Cakupan:** Buat `v2/examples/landing.html`, `v2/examples/login.html`, `v2/examples/dashboard.html`, dan `v2/examples/form-about.html` memakai `../styles.css` + `../dasa-ui.js`. Perbarui `index.html` dengan bagian **Cara Penggunaan Cepat**, kartu **Contoh Halaman Siap Pakai**, serta info **Lisensi MIT & Sumber Kode** (`https://github.com/DasaApp/ui`). Tambahkan uji E2E di `tests/e2e/test_examples_w049.py`. Wajib non-breaking.

- [x] T35 [A2UI] — Bagian Instalasi, Penggunaan, & Studi Kasus A2UI di `v2/a2ui-overview.html` serta berkas `LICENSE` (MIT) & info open-source di `README.md`
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 2
  - **Allowed Paths:** v2/a2ui-overview.html, LICENSE, README.md, tests/
  - **Given-When-Then (GWT):**
    - **Given:** pengguna membutuhkan panduan instalasi & penggunaan A2UI, studi kasus nyata, serta kejelasan lisensi open-source repository publik
    - **When:** berkas `LICENSE` (MIT) ditambahkan, `README.md` diperbarui, dan `v2/a2ui-overview.html` menampilkan seksi instalasi + 3 studi kasus A2UI
    - **Then:** `v2/a2ui-overview.html` memuat seksi instalasi & studi kasus tanpa luapan di 320 px, `LICENSE` MIT tersedia di root repo, dan seluruh uji E2E lulus
  - **Cakupan:** Tambahkan file `LICENSE` (MIT, PT Dasa Aprilindo Sentosa / DasaApp), perbarui `README.md` dengan info lisensi MIT & contoh halaman, serta tambahkan seksi **Instalasi & Cara Penggunaan** dan **Studi Kasus Penggunaan A2UI** (Onboarding Dinamis, Dashboard Berbasis Prompt, Wizard Persetujuan) di `v2/a2ui-overview.html`. Verifikasi dengan `tests/e2e/test_a2ui_overview_w044.py`. Wajib non-breaking.

- [x] T36 [A2UI] — Favicon SVG Dasa UI (`v2/favicon.svg` & `favicon.svg`) di seluruh halaman + tombol toggle tema (`Light`/`Dark`) di `index.html`
  - **Kategori:** Implementasi A2UI
  - **Story Points:** 1
  - **Allowed Paths:** favicon.svg, index.html, v2/, tests/
  - **Given-When-Then (GWT):**
    - **Given:** halaman HTML Dasa Design System (`index.html`, `v2/style-guide.html`, halaman A2UI, dan `v2/examples/`) belum memiliki `<link rel="icon">` dan `index.html` belum memiliki tombol pengalih tema
    - **When:** `v2/favicon.svg` dibuat serta ditautkan di seluruh halaman HTML dan tombol toggle tema di `index.html` diklik
    - **Then:** seluruh halaman memuat `<link rel="icon" type="image/svg+xml">` dengan HTTP 200 dan 1x klik toggle tema di `index.html` langsung beralih `light`/`dark` tanpa luapan di 320 px; tes lulus
  - **Cakupan:** Buat ikon vektor `v2/favicon.svg` (dan `favicon.svg` di root) sesuai warna merek Dasa (`#0b1e3b`, `#0068e8`, `#ff5500`), lalu tambahkan `<link rel="icon" type="image/svg+xml" href="...">` di `index.html`, `v2/style-guide.html`, `v2/a2ui-overview.html`, `v2/a2ui-guide.html`, `v2/a2ui/gallery.html`, serta `v2/examples/*.html`. Tambahkan juga tombol pengalih tema (`Light`/`Dark`, sinkron dengan `prefers-color-scheme`) di `index.html`. Tambahkan uji E2E di `tests/e2e/test_favicon_w051.py`. Wajib non-breaking.

- [x] T37 [UX v2] — Pembaruan UX Dasa UI v2 & `v2/style-guide.html` (matikan hover card statis, Grid 2x2 deskripsi, Tab operasional + badge jumlah, Form sekunder 1 baris desktop)
  - **Kategori:** Peningkatan UX v2
  - **Story Points:** 3
  - **Allowed Paths:** v2/, docs/, tests/
  - **Given-When-Then (GWT):**
    - **Given:** `.card` memiliki efek hover `shadow-lg` + `translateY(-2px)`, belum ada pola baku Grid 2x2 deskripsi ringkas, tab operasional dengan penghitung jumlah item, maupun form sekunder horizontal 1 baris di desktop, dan `v2/style-guide.html` belum menerapkan aturan UX tersebut
    - **When:** `.card:hover` dimatikan di `v2/components.css`, kelas pola baru (`.desc-grid`, `.tabs__count`, `.form--inline`) ditambahkan secara aditif, dan `v2/style-guide.html` diperbarui menampilkan pola tersebut
    - **Then:** kursor di atas `.card` tidak memicu shadow/transform/border hover, blok deskripsi tampil Grid 2x2 di desktop, panel Tab menampilkan tabel operasional beserta angka jumlah item di tiap tab, form sekunder tampil 1 baris di desktop tanpa luapan di 320 px, serta seluruh uji `check_overflow.py` dan `pytest tests/e2e` lulus
  - **Cakupan:** Matikan `.card:hover` di `v2/components.css` (efek hover hanya untuk tombol, tab, link, dan kontrol pilihan interaktif), tambahkan komponen/utilitas `.desc-grid` (Grid 2x2 ringkas), `.tabs__count` (angka jumlah item pada tab), dan `.form--inline` (form sekunder horizontal 1 baris di desktop, menumpuk rapi di mobile), perbarui `v2/style-guide.html` dengan contoh komponen dan tata letak sesuai aturan UX baru, perbarui dokumentasi `docs/`, serta tambahkan uji E2E di `tests/e2e/`.
