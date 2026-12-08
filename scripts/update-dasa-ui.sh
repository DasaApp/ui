#!/usr/bin/env bash
# Mengunduh dan memperbarui aset Dasa UI (default: v3) ke folder static proyek Anda.
# Penggunaan:
#   ./scripts/update-dasa-ui.sh [--version v3|v2] [--target ./static/dasa/v3] [--base-url https://ui.dasa.my.id/v3] [--dry-run]

set -euo pipefail

VERSION="v3"
TARGET=""
BASE_URL=""
DRY_RUN=0

usage() {
  cat <<'EOF'
Penggunaan: update-dasa-ui.sh [opsi]

Opsi:
  -v, --version <v3|v2>  Versi Dasa UI yang diunduh (default: v3)
  -t, --target <dir>     Direktori tujuan aset (default: ./static/dasa/<version>)
  -u, --base-url <url>   URL dasar sumber (default: https://ui.dasa.my.id/<version>)
  -n, --dry-run          Tampilkan rencana unduhan tanpa menulis berkas
  -h, --help             Tampilkan bantuan ini
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -v|--version)
      VERSION="${2:?Nilai --version wajib diisi}"
      shift 2
      ;;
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

case "$VERSION" in
  v3)
    FILES=(
      "styles.css"
      "dasa-ui.js"
      "a2ui-v2-schema.json"
      "css/tokens.css"
      "css/a2ui.css"
      "css/components.css"
    )
    ;;
  v2)
    FILES=(
      "styles.css"
      "tokens.css"
      "components.css"
      "palettes.css"
      "dasa-ui.js"
      "icons.svg"
      "favicon.svg"
    )
    ;;
  *)
    echo "Versi tidak didukung: $VERSION (gunakan v3 atau v2)" >&2
    exit 1
    ;;
esac

if [[ -z "$TARGET" ]]; then
  TARGET="./static/dasa/$VERSION"
fi
if [[ -z "$BASE_URL" ]]; then
  BASE_URL="https://ui.dasa.my.id/$VERSION"
fi
BASE_URL="${BASE_URL%/}"

echo "=== Dasa UI $VERSION Updater (Bash) ==="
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
  mkdir -p "$(dirname "$tmp_file")" "$(dirname "$dest")"
  printf "Mengunduh %s ... " "$file"
  download_file "$url" "$tmp_file"

  if [[ ! -s "$tmp_file" ]]; then
    echo "GAGAL (berkas kosong: $url)" >&2
    exit 1
  fi

  mv -f "$tmp_file" "$dest"
  echo "OK"
done

if [[ "$VERSION" == "v3" ]]; then
  cat <<'EOF'

=== Selesai! Langkah Pasca-Update Dasa UI v3 ===
1. Cache-busting & Static Files:
   - Jika memakai Django: jalankan 'uv run python manage.py collectstatic'
   - Perbarui query versi di template, mis. styles.css?v=20261208

2. Aktifkan Token v3 di tag <html>:
   - <html lang="id" data-theme="light" data-palette="dasa" data-density="comfortable">
   - Pilihan data-palette: dasa | mint | sky | peach | lavender | sakura | aqua

3. Verifikasi:
   - Cek tampilan di desktop (>= 1024px) dan mobile (320px-375px) tanpa scroll horizontal.
EOF
else
  cat <<'EOF'

=== Selesai! Langkah Pasca-Update Dasa UI v2 ===
1. Cache-busting & Static Files:
   - Jika memakai Django: jalankan 'uv run python manage.py collectstatic'
   - Perbarui query versi di template, mis. styles.css?v=20261206

2. Verifikasi:
   - Cek tampilan di desktop (>= 1024px) dan mobile (320px-375px) tanpa scroll horizontal.
EOF
fi
