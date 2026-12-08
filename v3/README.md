# Dasa UI v3 (Flagship — M3 Expressive + OKLCH + A2UI v2)

Paket ini siap dimasukkan langsung ke direktori root repositori `DasaApp/ui` berdampingan dengan `v1/` dan `v2/` tanpa merusak proyek lama.

## Struktur Folder

```text
v3/
├── styles.css            # Stylesheet lengkap zero-build (siap langsung di-link di HTML)
├── dasa-ui.js            # Runtime Vanilla JS (Theme, OKLCH Palette, 8dp Density, Toast, Split Button, OTP)
├── showcase.html         # Aplikasi showcase penuh (Landing, Auth, Dashboard, AI Chat A2UI v2, Wizard, Pricing, Settings, Kanban, 404)
├── a2ui-v2-schema.json   # Skema deklaratif JSON untuk 4 komponen baru A2UI v2
├── README.md             # Panduan ini
└── css/
    ├── tokens.css        # Token OKLCH, 7 palet, Dark Mode Navy, 8dp spacing, Spring Motion
    ├── a2ui.css          # Gaya khusus komponen AI & A2UI v2
    └── components.css    # Entrypoint modular
```

## Cara Pakai Cepat (Zero-Build)

```html
<!DOCTYPE html>
<html lang="id" data-theme="light" data-palette="dasa" data-density="comfortable">
<head>
  <link rel="stylesheet" href="/v3/styles.css" />
</head>
<body>
  <button class="btn btn--primary">Mulai Sekarang</button>
  <script src="/v3/dasa-ui.js"></script>
</body>
</html>
```

## Atribut HTML yang Didukung

- `data-theme`: `light` | `dark`
- `data-palette`: `dasa` | `mint` | `sky` | `peach` | `lavender` | `sakura` | `aqua`
- `data-density`: `comfortable` | `compact` (mengatur skala spasi 8dp secara otomatis)
