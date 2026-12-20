#!/usr/bin/env bash
# Dựng bài báo chính thức: Paper/latex/*.tex -> Paper/BaiBao_ReStep_arXiv.pdf
# Cần latexmk (TeX Live) hoặc tectonic.
set -euo pipefail
cd "$(dirname "$0")"
if command -v latexmk >/dev/null; then
  latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex >/dev/null
else
  "${TECTONIC:-tectonic}" -X compile --keep-logs main.tex >/dev/null
fi
cp main.pdf ../BaiBao_ReStep_arXiv.pdf
grep -E "undefined|Overfull .hbox \(([2-9][0-9]|[0-9]{3,})" main.log || echo "Không có tham chiếu thiếu hay dòng tràn lề quá 20pt"
echo "Đã dựng Paper/BaiBao_ReStep_arXiv.pdf"
