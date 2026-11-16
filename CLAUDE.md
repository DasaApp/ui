# CLAUDE.md — Panduan Eksekusi AI untuk Proyek `dasa-ui`

Proyek ini menggunakan kontrak orkestrator **RAKIT v2.0**. Baca dan patuhi seluruh aturan pada [AGENTS.md](AGENTS.md) sebelum mengubah berkas apa pun.

## Ringkasan Aturan Wajib

1. **Klaim Tiket Sebelum Koding**: Jalankan `rakit next` untuk memeriksa tiket `READY`, lalu klaim dengan `rakit start <KEY>` sebelum mengedit berkas.
2. **Wajib Kategori pada Setiap Tiket**: Setiap butir tugas baru di `TASKS.md` atau tiket RAKIT **WAJIB** mencantumkan `- **Kategori:** <Nama Kategori Alur>` yang konsisten per inisiatif (mis. `Implementasi A2UI`, `Kesiapan device v2`) — dilarang mengosongkan kategori — agar kompilasi otomatis `USER_GUIDE.md`, `FAQ.md`, `HELP.md`, dan `CHANGELOG.md` tersusun rapi per bab/kategori.
3. **Prinsip Non-Breaking Design System**: Semua penambahan CSS/JS pada `v2/` **WAJIB bersifat aditif (*non-breaking*)**. Dilarang mengubah tampilan, ukuran, warna, atau perilaku komponen dan token dasar Dasa UI (`v1/` dan `v2/`) yang sudah ada (`.btn`, `.card`, `.navbar`, `.sidebar`, `.field`, `.table`, `.alert`, `.toast`, `.badge`, `.stat`, `.grid`, `.container`, `.dropdown`, `.pagination`, `.switch`, `.accordion`).
4. **Tooling & Pengujian**:
   - Gunakan `uv run ...` untuk semua perintah Python (jangan memakai `pip` atau `poetry`).
   - Wajib lulus uji regresi `uv run python tests/device/check_overflow.py` dan `uv run pytest tests/e2e` sebelum menjalankan `rakit sync --note "..."` dan `rakit verify --e2e`.
5. **Keamanan Ketat**: Dilarang membaca, mengubah, atau membocorkan `.env*`, `*.pem`, `*.key`, dan folder `secrets/`.
