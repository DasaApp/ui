# FAQ — Pertanyaan Umum Implementasi A2UI & Dasa UI v2

## Kategori: Implementasi A2UI

### 1. Mengapa `catalog.json` dipisahkan dari `mapping.json`?
Agen AI hanya perlu mengetahui struktur komponen dan properti A2UI yang valid (`v2/a2ui/catalog.json` & `v2/a2ui/dasa-extensions.json`), tanpa terikat pada nama kelas CSS internal Dasa (`.cluster`, `.tabs__link`, `.choice-chips`, dll.). Pemetaan CSS dipusatkan di `v2/a2ui/mapping.json` sehingga perubahan gaya di renderer tidak merusak prompt/kontrak agen.

### 2. Bagaimana cara mengganti palet pastel atau mode gelap pada hasil render A2UI?
Tambahkan `"palette": "mint"` (pilihan: `mint`, `sky`, `peach`, `lavender`, `sakura`, `butter`, `aqua`, `lilac`) dan `"theme": "dark"` di payload surface, atau ubah atribut `data-palette` / `data-theme` pada elemen root.

### 3. Apakah komponen `v1/` atau kelas dasar `v2/` berubah karena implementasi A2UI?
Tidak. Seluruh penambahan A2UI (termasuk kelas utilitas Fase 1 dan berkas di `v2/a2ui/`) bersifat aditif dan teruji non-breaking terhadap komponen dasar `v1/` dan `v2/`.
