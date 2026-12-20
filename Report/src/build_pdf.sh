#!/usr/bin/env bash
# Dựng PDF báo cáo tiểu luận: Report/src/phan/*.html -> Report/TieuLuan_ReStep_KHMT01_IT5440.pdf
# Cần Chrome/Chromium và uv (để lấy pymupdf điền số trang mục lục). Sửa nội dung trong phan/, không sửa tieuluan.html.
# Font Tinos (Apache 2.0, cùng số đo với Times New Roman) nằm trong fonts/, nên máy nào dựng cũng giống nhau.
#   CHROME=/duong/dan/chrome ./Report/src/build_pdf.sh
set -euo pipefail
cd "$(dirname "$0")"
"${PYTHON:-python3}" ghep.py
OUT="$(cd .. && pwd)/TieuLuan_ReStep_KHMT01_IT5440.pdf"
CHROME="${CHROME:-$(command -v google-chrome || command -v chromium || echo "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")}"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
in_pdf() { "$CHROME" --headless --disable-gpu --no-first-run --user-data-dir="$TMP" --no-pdf-header-footer --print-to-pdf="$1" "file://$PWD/tieuluan.html" 2>/dev/null; }
in_pdf "$OUT"
# Lượt 2: điền số trang vào mục lục (cần pymupdf; không có thì giữ bản không số trang)
if ${PYMUPDF:-uv run -q --no-project --with pymupdf python} so_trang.py "$OUT" tieuluan.html; then in_pdf "$OUT"; fi
echo "Đã dựng $OUT"
