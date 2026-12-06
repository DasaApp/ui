<#
.SYNOPSIS
    Mengunduh dan memperbarui aset Dasa UI v2 ke folder static proyek Anda.
.DESCRIPTION
    Mengunduh berkas inti Dasa UI v2 (styles.css, tokens.css, components.css,
    palettes.css, dasa-ui.js, icons.svg, favicon.svg) secara aman melalui file
    sementara lalu menampilkan panduan pasca-update.
.PARAMETER Target
    Direktori tujuan aset v2 di proyek Anda (default: ./static/dasa/v2).
.PARAMETER BaseUrl
    URL dasar sumber Dasa UI v2 (default: https://ui.dasa.my.id/v2).
.PARAMETER DryRun
    Hanya tampilkan rencana unduhan tanpa menulis berkas ke disk.
.EXAMPLE
    .\scripts\update-dasa-ui.ps1 -Target .\static\dasa\v2
.EXAMPLE
    .\scripts\update-dasa-ui.ps1 -Target .\app\static\ui\v2 -DryRun
#>
[CmdletBinding()]
param(
    [string]$Target = "./static/dasa/v2",
    [string]$BaseUrl = "https://ui.dasa.my.id/v2",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

$Files = @(
    "styles.css",
    "tokens.css",
    "components.css",
    "palettes.css",
    "dasa-ui.js",
    "icons.svg",
    "favicon.svg"
)

$BaseUrl = $BaseUrl.TrimEnd("/")

Write-Host "=== Dasa UI v2 Updater (PowerShell) ===" -ForegroundColor Cyan
Write-Host "Sumber : $BaseUrl"
Write-Host "Tujuan : $Target"
if ($DryRun) {
    Write-Host "Mode   : DRY-RUN (tidak ada berkas yang diubah)" -ForegroundColor Yellow
}
Write-Host ""

if (-not $DryRun) {
    New-Item -ItemType Directory -Path $Target -Force | Out-Null
}

$TempDir = Join-Path ([System.IO.Path]::GetTempPath()) ("dasa-ui-v2-" + [System.Guid]::NewGuid().ToString("N"))
if (-not $DryRun) {
    New-Item -ItemType Directory -Path $TempDir -Force | Out-Null
}

try {
    foreach ($File in $Files) {
        $Url = "$BaseUrl/$File"
        $DestPath = Join-Path $Target $File

        if ($DryRun) {
            Write-Host "[DRY-RUN] Unduh $Url -> $DestPath"
            continue
        }

        $TempFile = Join-Path $TempDir $File
        Write-Host "Mengunduh $File ... " -NoNewline
        Invoke-WebRequest -Uri $Url -OutFile $TempFile -UseBasicParsing

        if (-not (Test-Path $TempFile) -or (Get-Item $TempFile).Length -eq 0) {
            throw "Berkas unduhan kosong atau gagal: $Url"
        }

        Move-Item -Path $TempFile -Destination $DestPath -Force
        Write-Host "OK" -ForegroundColor Green
    }
}
finally {
    if (Test-Path $TempDir) {
        Remove-Item -Path $TempDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}

Write-Host ""
Write-Host "=== Selesai! Langkah Pasca-Update di Proyek Anda ===" -ForegroundColor Cyan
Write-Host @"
1. Cache-busting & Static Files:
   - Jika memakai Django: jalankan 'uv run python manage.py collectstatic'
   - Perbarui query versi di template, mis. styles.css?v=20261206

2. Bersihkan CSS Kustom Lama:
   - Efek hover .card sudah dimatikan di components.css.
   - Hapus override .card:hover / .section:hover di CSS aplikasi jika masih ada.

3. Terapkan Pola UX Terbaru di Template HTML / Django-Cotton:
   - Blok deskripsi 2x2  : <div class="desc-grid"><div class="desc-grid__item">
                           <span class="desc-grid__label">...</span>
                           <p class="desc-grid__value">...</p></div></div>
   - Tab + jumlah item   : <div class="tabs-group"> + <span class="tabs__count">N</span>
                           di dalam .tabs__link, berisi <div class="table-wrap"> per panel.
   - Form sekunder 1 brs : <form class="form form--inline"> (sejajar 1 baris di desktop).

4. Verifikasi:
   - Cek tampilan di desktop (>= 1024px) dan mobile (320px-375px) tanpa scroll horizontal.
"@
