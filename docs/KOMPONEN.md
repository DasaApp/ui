# Komponen Tambahan v2

Dokumen ini menjelaskan komponen, utilitas, dan aturan aksesibilitas yang ditambahkan di `v2/`.
Contoh langsung ada di `v2/style-guide.html` (lengkap dengan tombol **Salin**).

## Kapan dipakai / tidak dipakai

| Komponen | Pakai untuk | Jangan dipakai untuk |
|---|---|---|
| `navbar--collapsible` | Navigasi situs yang harus muat di mobile | Navigasi bertingkat/mega-menu |
| `app-shell` + `sidebar` | Navigasi aplikasi/dashboard dengan banyak menu | Landing page sederhana (pakai `navbar`) |
| `accordion` | FAQ, detail yang jarang dibaca | Konten utama yang harus selalu terlihat |
| `switch` | Pengaturan yang langsung berlaku (on/off) | Pilihan yang butuh tombol Simpan (pakai checkbox) |
| `dropdown` | Daftar aksi pendek (3-7 item) | Navigasi utama, atau isian form (pakai `select`) |
| `avatar` / `avatar-group` | Identitas pengguna/anggota tim | Ikon dekoratif |
| `empty-state` | Daftar/tabel yang belum berisi data | Pesan galat (pakai `alert--danger`) |
| `skeleton` | Placeholder saat memuat data | Loading singkat (< 300 ms) |
| `DasaUI.toast` | Konfirmasi singkat setelah aksi | Pesan penting yang wajib dibaca (pakai `alert`) |

## Navbar responsif

Tambahkan `.navbar--collapsible`, sebuah checkbox `.navbar__toggle-input`, dan label `.navbar__toggle`
(`aria-label="Menu"`). Di bawah 768px menu disembunyikan dan dibuka lewat hamburger, tanpa JavaScript.
Dengan `dasa-ui.js`, tombol Escape dan klik pada link menutup menu. `id` checkbox harus unik per halaman.

## Sidebar & App Shell (Drawer Mobile)

Bungkus aplikasi dengan `.app-shell` yang berisi:
1. `<input type="checkbox" id="app-sb" class="sidebar-toggle-input">`
2. `<header class="app-topbar">` dengan `<label for="app-sb" class="sidebar-toggle" aria-label="Menu"></label>`
3. `<label for="app-sb" class="sidebar-backdrop"></label>`
4. `<aside class="sidebar">` berisi `.sidebar__brand`, `.sidebar__title`, `.sidebar__nav`, dan opsional `.sidebar__footer`
5. `<main class="app-main">` untuk isi halaman

Di desktop (>= 1024px) `.sidebar` tampil sebagai panel kiri permanen (lebar `--sidebar-width`, bawaan `16rem`) dan `.app-topbar` otomatis disembunyikan. Di mobile/tablet (< 1024px) `.sidebar` menjadi drawer geser dari kiri yang dibuka lewat tombol di `.app-topbar`. Tambahkan `.app-shell--contained` bila ingin membatasi drawer di dalam satu kotak preview.

## Accordion

Gunakan `<div class="accordion">` berisi `<details>`. Atribut `name` yang sama pada tiap `<details>`
membuat hanya satu panel terbuka (didukung browser modern; browser lama tetap menampilkan semua bisa dibuka).

## Switch, Dropdown, Avatar

- `switch`: `<label class="switch"><input type="checkbox" role="switch"> Label</label>`.
- `dropdown`: `<details class="dropdown">`; tambah `.dropdown--end` agar menu rata kanan. Menu ditutup saat
  klik di luar atau Escape bila `dasa-ui.js` dimuat.
- `avatar`: ukuran `--sm`, bawaan (40px), `--lg`; boleh berisi `<img alt="">`.

## Toast

```js
DasaUI.toast("Data tersimpan", { type: "success", title: "Berhasil", duration: 5000 });
```

`type`: `info`, `success`, `warning`, `danger`. `duration: 0` = tidak tertutup otomatis.
`position`: `top-left`, `top-center`, `top-right`, `bottom-left`, `bottom-center`, `bottom-right` (bawaan), atau `center`.
Ubah posisi bawaan sekali dengan `DasaUI.toast.position = "top-center"`. Toast dengan posisi berbeda ditumpuk
di wadah masing-masing. Di bawah 480px semua posisi dipusatkan secara horizontal agar tidak terpotong.
 Teks disisipkan
dengan `textContent`, jadi aman dari XSS. Wadah `.toast-region` dibuat otomatis (`role="status"`).

## Utilitas

`.stack`, `.cluster`, `.cluster--between`, `.cluster--end`, `.text-center`, `.text-muted`,
`.visually-hidden`, `.hide-mobile` (sembunyi < 768px), `.show-mobile` (sembunyi >= 768px).
Atur jarak dengan `.stack--sm|lg` atau variabel `--stack-gap` / `--cluster-gap`.

## Aksesibilitas

- Semua elemen interaktif memakai `:focus-visible` (cincin biru 3px).
- `prefers-reduced-motion` mematikan animasi dan transisi.
- Oranye `#FF5F00` hanya sekitar 3:1 di atas putih. Untuk **teks** oranye di latar terang pakai
  `var(--color-brand-secondary-text)` (`#C24100`, sekitar 5.2:1). `.eyebrow` dan `.badge--secondary` sudah memakainya.
  Tombol oranye dengan teks putih tebal memenuhi AA hanya untuk teks besar (>= 18px); gunakan `btn--lg` bila perlu.

## Penamaan (alias)

| Baru (disarankan) | Lama (tetap berfungsi) | Arti |
|---|---|---|
| `.btn--cta` | `.btn--primary` | Tombol oranye (aksi utama/CTA) |
| `.btn--brand` | `.btn--secondary` | Tombol biru |
| `.card--narrow` | `.card--form` | Kartu 40rem |
| `.card--wide` | `.card--form.card--wide` | Kartu 56rem |

## Pesan masalah umum

| Gejala | Penyebab | Solusi |
|---|---|---|
| Hamburger tidak muncul | Lebar >= 768px, atau kelas `navbar--collapsible` tidak ada | Perkecil jendela / tambahkan kelas |
| Menu hamburger tidak terbuka | `for` label tidak cocok dengan `id` checkbox | Samakan `id` dan `for` |
| `DasaUI is not defined` | `dasa-ui.js` belum dimuat | Tambahkan `<script src="dasa-ui.js" defer>` |
| Toast muncul di posisi tak terduga | `position` salah ketik (tidak ada di daftar) | Pakai salah satu dari 7 nilai di atas |
| Toast tidak hilang sendiri | `duration: 0` | Beri durasi > 0 |


## Style guide: daftar isi

Di `v2/style-guide.html` daftar isi tampil sebagai **sidebar kiri** pada layar >= 1024px (bagian aktif disorot saat menggulir)
dan sebagai bar horizontal yang menempel di atas pada mobile/tablet.

## Rentang Viewport yang Didukung

- **Rentang resmi v2:** **320 px – 1920 px** (ponsel kecil, ponsel standar, tablet portrait/landscape, laptop, dan desktop Full HD).
- **Breakpoint mobile-first:** `480px` (`max-width: 479px` untuk penyesuaian mobile sempit seperti *bottom-sheet* modal & menu dropdown penuh-lebar), `600px` (grid 2 kolom), `768px` (tablet portrait, navbar & padding), `1024px` (sidebar permanen, grid 3–4 kolom), `1440px` (`--container-max: 1320px`), dan `1920px` (`--container-max: 1600px`).
- **Meta viewport yang disarankan:** `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">` agar nilai `env(safe-area-inset-*)` aktif pada perangkat berponi.
- **Di luar cakupan:** Perangkat jam/smartwatch (`<= 220 px`) berada di luar cakupan stylesheet web Dasa UI v2 (memerlukan renderer native tersendiri).

## Container Query (`.surface` & `.card--container`)

- Gunakan `.surface` atau `.card--container` (`container-type: inline-size`) saat merender komponen Dasa UI / surface A2UI di dalam wadah sempit (misalnya panel obrolan 320–420 px, sidebar, atau widget kartu di layar desktop).
- Ketika lebar wadah `< 600px`, `.grid--2|3|4`, `.form-row`, `.page-header`, dan `.cluster--between` otomatis meruntuh menjadi 1 kolom tanpa bergantung pada lebar jendela browser; pada lebar wadah `600px–1023px`, `.grid--3|4` menyesuaikan menjadi 2 kolom.
- Komponen di luar `.surface` / `.card--container` tetap memakai perilaku breakpoint viewport bawaan (*non-breaking*).

## Profil Perangkat (`data-device`)

Tambahkan atribut `data-device="compact|regular|large|tv"` pada `<html>` atau pada wadah `.surface` untuk menyesuaikan skala tipografi, spasi, `--touch-target`, dan batas container secara opsional (tanpa atribut, seluruh gaya bawaan tetap sama):

| Profil | Tujuan | Penyesuaian utama |
|---|---|---|
| `compact` | Panel sempit / kepadatan tinggi | `--text-base: 0.9375rem`, spasi diringkas, `--container-max: 960px` |
| `regular` | Web standar (default setara) | `--text-base: 1rem`, `--touch-target: 44px`, `--container-max: 1140px` |
| `large` | Layar desktop lebar | `--text-base: 1.0625rem`, `--touch-target: 48px`, `--container-max: 1440px` |
| `tv` | Smart TV / jarak tonton jauh | `--text-base: 1.375rem` (22px), `--touch-target: 56px`, margin aman overscan (±5% `5vw`), dan cincin fokus D-pad oranye 4 px + bayangan luar |

## Komponen Dasar A2UI (Fase 1)

Seluruh komponen di bawah bersifat aditif (tidak mengubah perilaku komponen dasar Dasa UI v1/v2).

### Text & Divider (`W-025`)

- **Varian `Text`:** `.text--h1`, `.text--h2`, `.text--h3`, `.text--h4`, `.text--h5`, `.text--body`, `.text--caption` — dapat dipasang pada elemen apa pun (`<span>`, `<p>`, `<div>`) untuk memetakan properti `variant` A2UI tanpa mengubah styling default tag HTML.
- **`Divider`:** `<hr class="divider">` untuk pemisah horizontal penuh-lebar, dan `<span class="divider divider--vertical" role="separator" aria-orientation="vertical">` untuk pemisah vertikal di dalam baris flex (`.cluster`).

### Image & Video (`W-026`)

- Bungkus `<img>` atau `<video>` dengan `.media` bersama pengubah rasio aspek (`.aspect-16-9`, `.aspect-4-3`, `.aspect-1-1`), opsional lebar maksimum (`.media--sm`, `.media--md`, `.media--lg`), serta kelas penyesuaian (`.fit-cover`, `.fit-contain`).

### Icon (`W-027`)

- Sprite SVG tersedia di `v2/icons.svg` (`icon-search`, `icon-check`, `icon-close`, `icon-info`, `icon-warning`, `icon-error`, `icon-chevron-down`, `icon-chevron-right`, `icon-calendar`, `icon-clock`, `icon-user`, `icon-arrow-right`, `icon-play`, `icon-volume`).
- Gunakan `<svg class="icon icon--sm|md|lg"><use href="icons.svg#icon-..." /></svg>`. Ukuran: `--sm` (16 px), `--md` (20 px, bawaan), `--lg` (24 px), otomatis mewarisi `currentColor`.

### AudioPlayer (`W-028`)

- Bungkus judul/meta (`.audio-player__header`, `.audio-player__title`, `.audio-player__meta`) dan `<audio controls>` di dalam `<div class="audio-player">`. Mengisi lebar wadah tanpa meluap di 320 px dan tinggi kontrol minimal `44 px` pada `pointer: coarse`.

### Row & Column Modifiers (`W-029`)

- **Align (`.cluster` / `.stack`):** `.items-start`, `.items-center`, `.items-end`, `.items-stretch`.
- **Justify:** `.justify-start`, `.justify-center`, `.justify-end`, `.justify-between`, `.justify-around`.
- **Weight (elemen anak):** `.flex-1` / `.weight-1`, `.flex-2` / `.weight-2`, `.flex-3` / `.weight-3`, `.flex-auto` / `.weight-auto`.

### List (`W-030`)

- Gunakan `<ul class="list">` berisi `.list__item`. Varian: `.list--divided` (berbatas garis), `.list--cards` (tiap item berbentuk kartu), `.list--horizontal` (gulir samping), dan `.list--scrollable` (tinggi maksimum `16rem` gulir vertikal). Target sentuh item minimal `44 px` di `pointer: coarse`.

### Tabs Lengkap (`W-031`)

- Bungkus dengan `.tabs-group`: letakkan `.tabs[role="tablist"]` berisi tombol `.tabs__link[role="tab"][aria-controls="..."]` serta panel `.tabs__panel[role="tabpanel"]` (panel non-aktif diberi atribut `hidden`).
- `v2/dasa-ui.js` (`DasaUI.initTabs`) otomatis mengaktifkan klik tab serta navigasi keyboard WAI-ARIA (`ArrowRight`, `ArrowLeft`, `Home`, `End`). Baris `.tabs` statis tanpa `role="tablist"` tetap berfungsi seperti biasa.

### Modal Interaktif (`W-032`)

- Gunakan `<dialog id="id-modal" class="modal">` berisi `.modal__header`, `.modal__body`, dan `.modal__footer`. Pasang `data-modal-open="id-modal"` pada tombol pemicu dan `data-modal-close` pada tombol penutup.
- `v2/dasa-ui.js` menyediakan `DasaUI.openModal(id)`, `DasaUI.closeModal(id)`, dan `DasaUI.initModals(root)` lengkap dengan *focus trap* (`Tab`/`Shift+Tab`), penutup klik *backdrop* / `Escape`, pengembalian fokus ke tombol pemicu, dan tampilan *bottom-sheet* pada layar `< 480px`. Preview `.modal__overlay` statis tetap berfungsi tanpa JS.

### Validasi Form, DateTimeInput, & Slider (`W-033`)

- **Validasi `.field`:** Gunakan `.field--error` (sebagai pelengkap `.field--invalid`) atau atribut `aria-invalid="true"` pada kontrol; tambahkan `.field__error` untuk pesan galat dan `.field__hint` untuk keterangan bantuan.
- **`DateTimeInput`:** Input tipe `date`, `time`, `datetime-local`, `month`, dan `week` otomatis ditata seragam dengan input teks Dasa (`min-height: 2.75rem`).
- **`Slider`:** Tambahkan kelas `.slider` pada `<input type="range">` agar lintasan & jempol mengikuti warna brand dan memiliki area sentuh `>= 44px` di `pointer: coarse`.

### ChoicePicker (`W-034`)

- Bungkus pasangan `<label><input type="radio|checkbox" /><span>Label</span></label>` dengan `.choice-chips` (pil membungkus), `.choice-segmented` (kontrol bersegmen), atau `.choice-cards` (kartu pilihan responsif).
- Bekerja murni CSS (`:has(> input:checked)` dan `:has(> input:focus-visible)`), mendukung *single-select* (`radio`) maupun *multi-select* (`checkbox`), dan otomatis memenuhi target sentuh `>= 44px` pada `pointer: coarse`.

## Kontrak Katalog & Pemetaan A2UI v1.0 (Fase 2)

- **Skema Agen (`v2/a2ui/catalog.json` & `v2/a2ui/common_types.json`) (`W-035`):** Kontrak resmi A2UI v1.0 "Dasa Basic" (`catalogId: https://dasa.design/a2ui/v1_0/catalog.json`) berisi 18 komponen dasar dan 14 fungsi standar, dipisahkan secara ketat dari nama kelas CSS Dasa UI.
- **Pemetaan Renderer (`v2/a2ui/mapping.json`) (`W-036`):** Memetakan komponen, varian, dan properti A2UI ke kelas CSS & atribut Dasa UI v2 (seperti `.cluster` untuk `Row`, `.stack` untuk `Column`, `.tabs-group`/`.tabs__link`, `dialog.modal`, `.choice-chips`/`.choice-cards`/`.choice-segmented`, serta `data-theme`, `data-palette`, dan `data-device`).
- **Ekstensi Komponen Kustom (`v2/a2ui/dasa-extensions.json`) (`W-037`):** Mendaftarkan 18 komponen khas Dasa (`Navbar`, `Sidebar`, `AppShell`, `Accordion`, `Dropdown`, `Avatar`, `Badge`, `Alert`, `Toast`, `EmptyState`, `Skeleton`, `Stat`, `Table`, `Pagination`, `Breadcrumb`, `Tooltip`, `Fieldset`, `Switch`) beserta 8 palet pastel resmi (`mint`, `sky`, `peach`, `lavender`, `sakura`, `butter`, `aqua`, `lilac`) dan aturan `allowedParents`, lengkap dengan pemetaannya di `v2/a2ui/mapping.json`.
- **Galeri Uji & Fixture JSON (`v2/a2ui/gallery.html`, `v2/a2ui/renderer.js`, `tests/a2ui/fixtures/`) (`W-038`):** Menyediakan 36 fixture JSON A2UI (1 per komponen), renderer referensi ringan berbasis `mapping.json`, serta pengujian Playwright lintas viewport (`320`, `768`, `1024`, `1920` px) dengan tangkapan layar otomatis.

## Runtime Protokol A2UI v1.0 & Web Component (Fase 3)

- **Runtime Protokol (`v2/a2ui/runtime.js`) (`W-040`):** Menangani pesan `createSurface`, `updateComponents`, `updateDataModel`, dan `deleteSurface`, resolusi `@path` dua arah, serta event `a2ui:action`.
- **Evaluator Fungsi & Validasi (`v2/a2ui/functions.js`) (`W-041`):** Mengimplementasikan 14 fungsi standar A2UI v1.0 secara aman (tanpa `eval`) dan validasi `checks` menggunakan `.field--error` + `.field__error`.
- **Custom Element (`v2/a2ui/surface-element.js`) (`W-042`):** Menyediakan tag `<dasa-a2ui-surface>` (light DOM, siap pakai di HTML statis maupun Django/HTMX tanpa build).

## Pola UX Ringkas & Tenang (`W-052`)

- **Kartu Statis Tanpa Hover (`.card`):** Efek hover (`box-shadow` membesar dan `transform: translateY`) pada `.card` dimatikan agar permukaan statis tetap tenang; efek hover hanya berlaku pada tombol, tab, link, dan kontrol pilihan interaktif.
- **Blok Deskripsi Grid 2×2 (`.desc-grid`):** Gunakan `.desc-grid` berisi `.desc-grid__item` (`.desc-grid__label` + `.desc-grid__value`) untuk menampilkan blok deskripsi multi-bagian dalam 2 kolom ringkas pada layar `>= 600px` dan 1 kolom di mobile.
- **Tab Operasional dengan Jumlah Item (`.tabs__count`):** Tambahkan `<span class="tabs__count">N</span>` di dalam `.tabs__link` untuk menampilkan jumlah baris/item per tab, dan kelompokkan tabel operasional yang berkaitan ke dalam satu `.tabs-group`.
- **Form Sekunder Horizontal 1 Baris (`.form--inline`):** Tambahkan `.form--inline` pada `<form class="form form--inline">` untuk form filter/pencarian/aksi sekunder agar seluruh field dan tombol sejajar 1 baris di desktop (`>= 768px`) dan menumpuk rapi di mobile.
