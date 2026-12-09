#!/usr/bin/env bash
# Chép các tệp dùng chung (shared/) vào từng thư mục nơi nộp rồi dựng PDF bằng pdfLaTeX.
# Sửa nội dung ở shared/, KHÔNG sửa bản chép trong arxiv/, icsme2027/, jss/.
#   ./dong_bo.sh            (cả 3 nơi)
#   ./dong_bo.sh icsme2027  (một nơi)
set -euo pipefail
cd "$(dirname "$0")"
VENUES=("${@:-arxiv icsme2027 jss}")
for v in ${VENUES[@]}; do
  [ -d "$v" ] || { echo "không có thư mục: $v" >&2; exit 1; }
  for f in preamble.tex abstract.tex body1.tex body2.tex appendix.tex fig_pipeline.tex refs.bib; do
    cp "shared/$f" "$v/$f"
  done
  [ "$v" = icsme2027 ] && rm -f "$v/appendix.tex"   # ICSME không dùng phụ lục (giới hạn 10 trang)
  if command -v latexmk >/dev/null; then
    (cd "$v" && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex >/dev/null 2>&1 \
       && echo "$v: OK, $(grep -o "([0-9]* pages" main.log | tail -1 | tr -dc 0-9) trang" \
       || { echo "$v: LỖI, xem $v/main.log" >&2; exit 1; })
  else   # không có TeX Live: dùng Tectonic (XeTeX), đặt biến TECTONIC nếu không nằm trong PATH
    (cd "$v" && "${TECTONIC:-tectonic}" -X compile --keep-logs main.tex >/dev/null 2>&1 \
       && echo "$v: OK (tectonic), $(grep -o "([0-9]* pages" main.log | tail -1 | tr -dc 0-9) trang" \
       || { echo "$v: LỖI, xem $v/main.log" >&2; exit 1; })
  fi
done
echo "Còn $(grep -c 'sevietsau{' shared/*.tex arxiv/main.tex icsme2027/main.tex jss/main.tex | awk -F: '{s+=$2} END{print s}') chỗ [SẼ VIẾT SAU] (gồm cả định nghĩa macro)."
