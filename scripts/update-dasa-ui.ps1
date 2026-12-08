<#
.SYNOPSIS
    Mengunduh dan memperbarui aset Dasa UI (default: v3) ke folder static proyek Anda.
.DESCRIPTION
    Mengunduh berkas inti Dasa UI v3 (styles.css, dasa-ui.js, a2ui-v2-schema.json,
    css/tokens.css, css/a2ui.css, css/components.css) atau v2 secara aman melalui
    file sementara lalu menampilkan panduan pasca-update.
.PARAMETER Version
    Versi Dasa UI yang diunduh: v3 atau v2 (default: v3).
.PARAMETER Target
    Direktori tujuan aset di proyek Anda (default: ./static/dasa/<Version>).
.PARAMETER BaseUrl
    URL dasar sumber Dasa UI (default: https://ui.dasa.my.id/<Version>).
.PARAMETER DryRun
    Hanya tampilkan rencana unduhan tanpa menulis berkas ke disk.
.EXAMPLE
    .\scripts\update-dasa-ui.ps1 -Target .\static\dasa\v3
.EXAMPLE
    .\scripts\update-dasa-ui.ps1 -Version v2 -Target .\static\dasa\v2 -DryRun
#>
[CmdletBinding()]
param(
    [ValidateSet("v3", "v2")]
    [string]$Version = "v3",
    [string]$Target = "",
    [string]$BaseUrl = "",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

if ($Version -eq "v3") {
    $Files = @(
        "styles.css",
        "dasa-ui.js",
        "a2ui-v2-schema.json",
        "css/tokens.css",
        "css/a2ui.css",
        "css/components.css"
    )
} else {
    $Files = @(
        "styles.css",
        "tokens.css",
        "components.css",
        "palettes.css",
        "dasa-ui.js",
        "icons.svg",
        "favicon.svg"
    )
}

if ([string]::IsNullOrWhiteSpace($Target)) {
    $Target = "./static/dasa/$Version"
}
if ([string]::IsNullOrWhiteSpace($BaseUrl)) {
    $BaseUrl = "https://ui.dasa.my.id/$Version"
}
$BaseUrl = $BaseUrl.TrimEnd("/")

Write-Host "=== Dasa UI $Version Updater (PowerShell) ===" -ForegroundColor Cyan
Write-Host "Sumber : $BaseUrl"
Write-Host "Tujuan : $Target"
if ($DryRun) {
    Write-Host "Mode   : DRY-RUN (tidak ada berkas yang diubah)" -ForegroundColor Yellow
}
Write-Host ""

if (-not $DryRun) {
    New-Item -ItemType Directory -Path $Target -Force | Out-Null
}

$TempDir = Join-Path ([System.IO.Path]::GetTempPath()) ("dasa-ui-$Version-" + [System.Guid]::NewGuid().ToString("N"))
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
        New-Item -ItemType Directory -Path (Split-Path -Parent $TempFile) -Force | Out-Null
        New-Item -ItemType Directory -Path (Split-Path -Parent $DestPath) -Force | Out-Null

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
Write-Host "=== Selesai! Langkah Pasca-Update Dasa UI $Version ===" -ForegroundColor Cyan
if ($Version -eq "v3") {
    Write-Host @"
1. Cache-busting & Static Files:
   - Jika memakai Django: jalankan 'uv run python manage.py collectstatic'
   - Perbarui query versi di template, mis. styles.css?v=20261208

2. Aktifkan Token v3 di tag <html>:
   - <html lang="id" data-theme="light" data-palette="dasa" data-density="comfortable">
   - Pilihan data-palette: dasa | mint | sky | peach | lavender | sakura | aqua

3. Verifikasi:
   - Cek tampilan di desktop (>= 1024px) dan mobile (320px-375px) tanpa scroll horizontal.
"@
} else {
    Write-Host @"
1. Cache-busting & Static Files:
   - Jika memakai Django: jalankan 'uv run python manage.py collectstatic'
   - Perbarui query versi di template, mis. styles.css?v=20261206

2. Verifikasi:
   - Cek tampilan di desktop (>= 1024px) dan mobile (320px-375px) tanpa scroll horizontal.
"@
}
