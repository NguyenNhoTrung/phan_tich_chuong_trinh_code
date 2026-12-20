#!/usr/bin/env bash
# Chép nội dung bài báo chính thức (Paper/latex/) vào từng thư mục nơi nộp rồi dựng PDF thử theo khuôn.
# Sửa nội dung ở Paper/latex/, KHÔNG sửa bản chép trong icsme2027/, jss/.
#   ./dong_bo.sh            (cả 2 nơi)
#   ./dong_bo.sh icsme2027  (một nơi)
set -euo pipefail
cd "$(dirname "$0")"
VENUES=("${@:-icsme2027 jss}")
for v in ${VENUES[@]}; do
  [ -d "$v" ] || { echo "không có thư mục: $v" >&2; exit 1; }
  for f in preamble.tex abstract.tex body1.tex body2.tex appendix.tex fig_pipeline.tex refs.bib; do
    cp "../../Paper/latex/$f" "$v/$f"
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
