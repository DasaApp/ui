#!/usr/bin/env bash
# Mengunduh dan memperbarui aset Dasa UI v2 ke folder static proyek Anda.
# Penggunaan:
#   ./scripts/update-dasa-ui.sh [--target ./static/dasa/v2] [--base-url https://ui.dasa.my.id/v2] [--dry-run]

set -euo pipefail

TARGET="./static/dasa/v2"
BASE_URL="https://ui.dasa.my.id/v2"
DRY_RUN=0

usage() {
  cat <<'EOF'
Penggunaan: update-dasa-ui.sh [opsi]

Opsi:
  -t, --target <dir>     Direktori tujuan aset v2 (default: ./static/dasa/v2)
  -u, --base-url <url>   URL dasar sumber Dasa UI v2 (default: https://ui.dasa.my.id/v2)
  -n, --dry-run          Tampilkan rencana unduhan tanpa menulis berkas
  -h, --help             Tampilkan bantuan ini
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -t|--target)
      TARGET="${2:?Nilai --target wajib diisi}"
      shift 2
      ;;
    -u|--base-url)
      BASE_URL="${2:?Nilai --base-url wajib diisi}"
      shift 2
      ;;
    -n|--dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Opsi tidak dikenal: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

BASE_URL="${BASE_URL%/}"
FILES=(
  "styles.css"
  "tokens.css"
  "components.css"
  "palettes.css"
  "dasa-ui.js"
  "icons.svg"
  "favicon.svg"
)

echo "=== Dasa UI v2 Updater (Bash) ==="
echo "Sumber : $BASE_URL"
echo "Tujuan : $TARGET"
if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "Mode   : DRY-RUN (tidak ada berkas yang diubah)"
fi
echo ""

TMP_DIR=""
cleanup() {
  if [[ -n "$TMP_DIR" && -d "$TMP_DIR" ]]; then
    rm -rf "$TMP_DIR"
  fi
}
trap cleanup EXIT

if [[ "$DRY_RUN" -eq 0 ]]; then
  mkdir -p "$TARGET"
  TMP_DIR="$(mktemp -d)"
fi

download_file() {
  local url="$1"
  local out="$2"
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$url" -o "$out"
  elif command -v wget >/dev/null 2>&1; then
    wget -qO "$out" "$url"
  else
    echo "Error: curl atau wget tidak ditemukan." >&2
    exit 1
  fi
}

for file in "${FILES[@]}"; do
  url="$BASE_URL/$file"
  dest="$TARGET/$file"

  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DRY-RUN] Unduh $url -> $dest"
    continue
  fi

  tmp_file="$TMP_DIR/$file"
  printf "Mengunduh %s ... " "$file"
  download_file "$url" "$tmp_file"

  if [[ ! -s "$tmp_file" ]]; then
    echo "GAGAL (berkas kosong: $url)" >&2
    exit 1
  fi

  mv -f "$tmp_file" "$dest"
  echo "OK"
done

cat <<'EOF'

=== Selesai! Langkah Pasca-Update di Proyek Anda ===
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
EOF
