# Help & Troubleshooting — Implementasi A2UI & Dasa UI v2

## Kategori: Implementasi A2UI

### 1. Galat Validasi: `properti wajib 'value' hilang` pada `TextField`
- **Penyebab:** Menurut skema resmi A2UI v1.0 (`v2/a2ui/catalog.json`), `TextField` mewajibkan properti `component`, `label`, dan `value` (boleh string kosong `""`).
- **Solusi:** Sertakan `"value": ""` (atau binding `{"@path": "..."}`) pada setiap objek `TextField`.

### 2. Galat `tidak diizinkan langsung di Surface` (`allowedParents`)
- **Penyebab:** Komponen seperti `Sidebar` atau `Navbar` memiliki batasan `allowedParents` di `v2/a2ui/dasa-extensions.json` (misalnya `Sidebar` hanya di dalam `Surface` atau `AppShell`).
- **Solusi:** Pastikan induk komponen sesuai daftar `allowedParents` pada definisi skema komponen terkait.

### 3. Ikon (`Icon`) tidak muncul di halaman HTML kustom
- **Penyebab:** Jalur `spritePath` pada `mapping.json` default-nya menunjuk ke `v2/icons.svg` relatif dari root proyek.
- **Solusi:** Sesuaikan `mapping.components.Icon.spritePath` sesuai lokasi berkas HTML (misalnya `./icons.svg` dari `v2/a2ui-guide.html` atau `../icons.svg` dari `v2/a2ui/gallery.html`).

### 4. Luapan horizontal (`scrollWidth > innerWidth`) di viewport `320 px`
- **Penyebab:** Blok kode `<pre>` atau `<code>` panjang tanpa `overflow-x: auto`, atau item grid tanpa `min-width: 0`.
- **Solusi:** Gunakan `min-width: 0` pada wadah grid/flex dan `overflow-x: auto; max-width: 100%;` pada `<pre>`, lalu verifikasi dengan `uv run python tests/device/check_overflow.py`.
