# AGENTS.md — Kontrak Eksekusi Proyek dasa-ui

## 0. Protokol Wajib Awal Sesi AI/LLM (Periksa RAKIT Terlebih Dahulu)
Setiap kali agen AI/LLM memulai sesi di repositori ini, kamu DIWAJIBKAN:
1. **Eksekusi Riil (Bukan Simulasi)**: DILARANG KERAS hanya menampilkan atau mensimulasikan output teks/markdown di obrolan chat! Agen WAJIB mengeksekusi tool MCP (`rakit_claim_ticket`, `rakit_sync_progress`, dll.) atau menjalankan perintah terminal secara nyata ke peladen RAKIT.
2. **Autentikasi Token RAKIT**: Gunakan environment variable `RAKIT_API_TOKEN` atau header `Authorization: Token <TOKEN>`. Token aktif dapat dilihat di menu Profil & Token Web Console RAKIT (`/accounts/profile/`).
3. **Cari Tiket READY**: Jalankan `rakit next` di terminal atau panggil tool MCP `rakit_list_ready_tickets` untuk mengambil tiket `READY` dari Web Console (`rakit next --claim` langsung mengklaim yang teratas).
4. **Klaim Tiket Sebelum Koding**: DILARANG mengubah berkas tanpa tiket aktif! Jalankan `rakit start <KEY>` atau panggil tool MCP `rakit_claim_ticket`.
5. **Disiplin TDD**: Setiap modifikasi fungsi wajib disertai Unit Test yang sesuai.
6. **Sinkronisasi Progres (Wajib Detail & Lengkap)**: Centang to-do `[x]` pada `TASKS.md`, lalu jalankan `rakit sync --note "..."` **sebelum** `rakit verify` agar seluruh rincian tercatat permanen di Kronologi Jejak Audit Web Console RAKIT. Catatan `--note` **dilarang** hanya berupa judul singkat; wajib memuat:
   - **Ringkasan Masalah / Temuan**: Akar masalah atau hasil audit kode.
   - **Daftar File & Perubahan**: Path file yang diubah/ditambahkan beserta ringkasan perbaikannya.
   - **Hasil Pengujian**: Perintah test yang dijalankan secara riil beserta jumlah lulus/gagal.
   - **Catatan / Batasan**: Hal di luar cakupan atau perhatian khusus untuk QA/UAT.
7. **Ambiguitas / Keraguan**: Jangan berasumsi — panggil tool MCP `rakit_ask_human` atau laporkan via `rakit sync --note` agar dijawab pengembang di Web Console.
8. **Verifikasi Akhir**: Setelah kode selesai & tes lulus, jalankan `rakit verify` menuju Gerbang G2 (QA & UAT Review).
9. **Wajib Kategori Tiket (`- **Kategori:**`)**: Setiap penambahan tugas di `TASKS.md` atau pendaftaran tiket ke RAKIT (`rakit scan --persist`) WAJIB menyertakan `- **Kategori:** <Nama Kategori Alur>` yang seragam per inisiatif (mis. `Implementasi A2UI`, `Kesiapan device v2`) agar kompilasi otomatis `USER_GUIDE.md`, `FAQ.md`, `HELP.md`, dan `CHANGELOG.md` terkelompok rapi.
10. **Prinsip Non-Breaking Design System**: DILARANG mengubah atau merusak tampilan, ukuran, warna, maupun perilaku komponen dan token dasar Dasa UI (`v1/` dan `v2/`) yang sudah ada. Semua fitur baru wajib bersifat aditif dan lulus uji regresi `uv run python tests/device/check_overflow.py` serta `uv run pytest tests/e2e`.

## 1. Identitas Proyek
- **Slug RAKIT**: `dasa-ui`
- **Mesin Notebook**: `ether`

## 2. Modul Terdeteksi (Keranjang 1 Smart Scan)
- `apps/core` (Modul Inti)

## 3. Aturan Keamanan Ketat
1. Dilarang keras membaca, memodifikasi, atau mengirim berkas rahasia `.env*`, `*.pem`, `*.key`, dan folder `secrets/`.
2. Selalu gunakan `uv` untuk eksekusi Python (`uv run ...`). Dilarang memakai `pip` atau `poetry` langsung.
