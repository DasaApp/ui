---
name: rakit-verify
description: Audit mutu lokal (linter, pytest, coverage, TASKS.md) menuju Gerbang G2 (QA).
---

# /rakit-verify — Verifikasi Mutu Gerbang G2
1. Pastikan to-do terkait di `TASKS.md` sudah `[x]`.
2. Jalankan linter (mis. `uv run ruff check .`) dan unit test (`uv run pytest`)
   sesuai konfigurasi `verification` di `rakit.yaml`.
3. Jalankan `rakit verify`.
4. Panggil `rakit_sync_progress` untuk melaporkan kesiapan tiket ke QA.
