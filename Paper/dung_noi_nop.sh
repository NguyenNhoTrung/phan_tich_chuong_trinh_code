#!/usr/bin/env bash
# Dựng bản ICSME 2027 và JSS: khuôn ở Paper/<nơi nộp>/main.tex, nội dung dùng chung ở Paper/latex/.
#   ./Paper/dung_noi_nop.sh            cả hai nơi (song song)
#   ./Paper/dung_noi_nop.sh icsme2027  một nơi
# Cần latexmk (TeX Live) hoặc tectonic. Dựng trong thư mục tạm; thêm GIU_NGUON=<thư mục> để giữ gói TeX tự đủ.
set -euo pipefail
cd "$(dirname "$0")"
[ $# -gt 0 ] || set -- icsme2027 jss
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
dung() {
  local v="$1" d="$TMP/$1"
  mkdir "$d"
  cp latex/{preamble,abstract,body1,body2,fig_pipeline}.tex latex/refs.bib "$d/"
  [ "$v" = icsme2027 ] || cp latex/appendix.tex "$d/"   # ICSME không dùng phụ lục
  cp "$v"/* "$d/"; rm -f "$d"/*.pdf
  if [ -n "${GIU_NGUON:-}" ]; then mkdir -p "$GIU_NGUON/$v"; cp "$d"/* "$GIU_NGUON/$v/"; fi
  if command -v latexmk >/dev/null; then
    (cd "$d" && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex >out.txt 2>&1) || { tail -30 "$d/out.txt" >&2; echo "$v: LỖI" >&2; return 1; }
  else
    (cd "$d" && "${TECTONIC:-tectonic}" -X compile --keep-logs --keep-intermediates main.tex >out.txt 2>&1) || { tail -30 "$d/out.txt" >&2; echo "$v: LỖI" >&2; return 1; }
  fi
  cp "$d/main.pdf" "$v/BaiBao_ReStep_$v.pdf"
  echo "$v: $(grep -oE '\([0-9]+ pages' "$d/main.log" | tail -1 | tr -dc 0-9) trang; endofbody: $(grep -o 'newlabel{endofbody}.*' "$d/main.aux" | head -1)"
  grep -E "undefined|multiply defined|Overfull .hbox \(([2-9][0-9]|[0-9]{3,})" "$d/main.log" | sort -u || echo "$v: không thiếu tham chiếu, không dòng nào tràn lề quá 20pt"
}
pids=(); for v in "$@"; do dung "$v" & pids+=($!); done
loi=0; for p in "${pids[@]}"; do wait "$p" || loi=1; done
exit $loi
