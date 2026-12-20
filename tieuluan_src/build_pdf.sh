#!/usr/bin/env bash
# Dựng PDF báo cáo tiểu luận từ tieuluan.html bằng WeasyPrint.
# tieuluan.html được ghép từ phan/*.html bằng ghep.py; sửa nội dung trong phan/, không sửa tieuluan.html.
#   pip install weasyprint        (cần pango trên máy)
#   ./tieuluan_src/build_pdf.sh   -> Paper/TieuLuan_ReStep_KHMT01_IT5440.pdf
# Font Tinos (Apache 2.0, cùng số đo với Times New Roman) nằm trong tieuluan_src/fonts/,
# nên bản dựng giống nhau trên máy có hoặc không có Times New Roman.
set -euo pipefail
cd "$(dirname "$0")"
"${PYTHON:-python3}" ghep.py
OUT=../Paper/TieuLuan_ReStep_KHMT01_IT5440.pdf
"${PYTHON:-python3}" -c "import weasyprint,sys; weasyprint.HTML('tieuluan.html').write_pdf(sys.argv[1])" "$OUT"
echo "Đã dựng $OUT"
