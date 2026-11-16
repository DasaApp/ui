---
name: rakit-new-task
description: Formulasi tiket baru berformat GWT, tentukan allowed_paths, & daftar ke backlog.
---

# /rakit-new-task — Buat Tiket Baru
1. Tentukan sejak awal bersama pengguna:
   - **Kategori Alur** (WAJIB diisi dan tidak boleh kosong, mis. `Implementasi A2UI`, `Manajemen Aset`, `Auth & Login`, `Inti Sistem`; seluruh pekerjaan dalam satu fitur/inisiatif wajib memakai nama kategori yang persis sama agar dokumentasi pasca-G3 terkelompok rapi),
   - **Story Points** (mis. `3` atau `5`), **Allowed Paths**, **Given-When-Then**, dan **Cakupan**.
2. Tambahkan butir `- [ ]` terstruktur ke `TASKS.md` dengan format metadata berikut
   agar langsung terbaca oleh `rakit scan --persist`:
   - `- **Kategori:** <Kategori Alur>`
   - `- **Story Points:** <angka>`
   - `- **Allowed Paths:** <daftar folder/berkas dipisah koma>`
   - `- **Given-When-Then (GWT):**` (`- **Given:**`, `- **When:**`, `- **Then:**`)
   - `- **Cakupan:** <rincian poin pekerjaan & unit test>`
3. Jalankan `rakit scan --persist` untuk mendaftarkan tiket lengkap ke BACKLOG Web Console.
