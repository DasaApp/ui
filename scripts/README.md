# Skrip Operasional (`scripts/`)

Daftar skrip utilitas untuk memperbarui aset **Dasa UI v3** (default) maupun **v2** ke proyek konsumen.

| Skrip | Platform | Fungsi |
|---|---|---|
| [`update-dasa-ui.ps1`](update-dasa-ui.ps1) | Windows (PowerShell) | Mengunduh aset inti `v3/` (`styles.css`, `dasa-ui.js`, `a2ui-v2-schema.json`, `css/tokens.css`, `css/a2ui.css`, `css/components.css`) atau `v2/` ke folder static proyek dan menampilkan panduan pasca-update. |
| [`update-dasa-ui.sh`](update-dasa-ui.sh) | Linux / macOS (Bash) | Versi Bash dari pembaru aset `v3/` / `v2/` (mendukung `curl` maupun `wget`). |

## Cara Pakai Cepat

### Windows (PowerShell)
```powershell
# Pratinjau tanpa menulis berkas (v3 default)
.\scripts\update-dasa-ui.ps1 -Target .\static\dasa\v3 -DryRun

# Unduh & perbarui aset v3
.\scripts\update-dasa-ui.ps1 -Target .\static\dasa\v3

# Unduh aset v2 bila masih diperlukan
.\scripts\update-dasa-ui.ps1 -Version v2 -Target .\static\dasa\v2
```

### Linux / macOS (Bash)
```bash
# Pratinjau tanpa menulis berkas (v3 default)
./scripts/update-dasa-ui.sh --target ./static/dasa/v3 --dry-run

# Unduh & perbarui aset v3
./scripts/update-dasa-ui.sh --target ./static/dasa/v3

# Unduh aset v2 bila masih diperlukan
./scripts/update-dasa-ui.sh --version v2 --target ./static/dasa/v2
```

Kedua skrip mendukung parameter `-BaseUrl` / `--base-url` (default: `https://ui.dasa.my.id/v3`) bila Anda ingin mengunduh dari mirror internal atau branch tertentu.
