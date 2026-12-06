# Skrip Operasional (`scripts/`)

Daftar skrip utilitas untuk memperbarui aset **Dasa UI v2** ke proyek konsumen.

| Skrip | Platform | Fungsi |
|---|---|---|
| [`update-dasa-ui.ps1`](update-dasa-ui.ps1) | Windows (PowerShell) | Mengunduh aset inti `v2/` (`styles.css`, `tokens.css`, `components.css`, `palettes.css`, `dasa-ui.js`, `icons.svg`, `favicon.svg`) ke folder static proyek dan menampilkan panduan pasca-update. |
| [`update-dasa-ui.sh`](update-dasa-ui.sh) | Linux / macOS (Bash) | Versi Bash dari pembaru aset `v2/` (mendukung `curl` maupun `wget`). |

## Cara Pakai Cepat

### Windows (PowerShell)
```powershell
# Pratinjau tanpa menulis berkas
.\scripts\update-dasa-ui.ps1 -Target .\static\dasa\v2 -DryRun

# Unduh & perbarui aset
.\scripts\update-dasa-ui.ps1 -Target .\static\dasa\v2
```

### Linux / macOS (Bash)
```bash
# Pratinjau tanpa menulis berkas
./scripts/update-dasa-ui.sh --target ./static/dasa/v2 --dry-run

# Unduh & perbarui aset
./scripts/update-dasa-ui.sh --target ./static/dasa/v2
```

Kedua skrip mendukung parameter `-BaseUrl` / `--base-url` (default: `https://ui.dasa.my.id/v2`) bila Anda ingin mengunduh dari mirror internal atau branch tertentu.
