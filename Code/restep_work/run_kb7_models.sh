#!/usr/bin/env bash
# KB7: đổi model. Chạy lại các nhánh A, A+ (Acand), C với model khác gpt-4o-mini, cùng giao thức với full_original.
# Chạy từ thư mục gốc của repo:
#
#   PY=.venv-linux/bin/python bash restep_work/run_kb7_models.sh              # cả ba model, cả hai tập
#   MODELS="gpt-4o" SETS="move" bash restep_work/run_kb7_models.sh            # một model, chỉ 431 bài Move
#   DRY=1 bash restep_work/run_kb7_models.sh                                  # chỉ in lệnh, không chạy
#
# Hai tập, đúng các dòng của bảng KB7:
#   move  431 bài Move, nhánh A, Acand, C   -> restep_work/runs/kb7_<model>_move
#   full  1.099 bài,    nhánh A, C          -> restep_work/runs/kb7_<model>_full
# Nhánh Z không dùng LLM nên không chạy lại: bảng lấy Z từ gate1_DZ_original.
#
# Các lời gọi LLM trùng nhau giữa hai tập (A và C trên 431 bài Move) lấy từ llm_cache, không tốn tiền lần hai.
# Lượt bị ngắt: chạy lại đúng lệnh, bản ghi đã xong được bỏ qua.
# Sau khi chạy:  $PY restep_work/kb7_table.py > restep_work/reports/KB7_models.md
set -uo pipefail
PY=${PY:-python}
MODELS=${MODELS:-"qwen2.5-coder-7b gpt-4o o3-mini"}
SETS=${SETS:-"move full"}
CONTRACT=${CONTRACT:-original}
WORKERS=${WORKERS:-24}
DRY=${DRY:-0}
# Trần chi phí thật cho MỖI lượt (USD). Ước lượng thô, phải xem lại sau khi đo trên vài chục bài:
# gpt-4o đắt hơn gpt-4o-mini khoảng 17 lần theo bảng giá; o3-mini còn tính cả token suy luận.
cap_for() {  # $1 = model, $2 = move|full   (không dùng mảng kết hợp: chạy được cả với bash 3.2 của macOS)
  case "$1:$2" in
    qwen*:move) echo 3 ;;  qwen*:full) echo 5 ;;
    gpt-4o*:move) echo 40 ;; gpt-4o*:full) echo 80 ;;
    o3-mini*:move) echo 40 ;; o3-mini*:full) echo 80 ;;
    *:move) echo 10 ;; *) echo 20 ;;
  esac
}
export RESTEP_SLOTS=${RESTEP_SLOTS:-16}
mkdir -p restep_work/reports
COMMON="--contract $CONTRACT --level build --inner-level rm --budget 3 --max-verify 3 --rep 0 --workers $WORKERS --backend openrouter"

run() {  # in lệnh rồi chạy (hoặc chỉ in khi DRY=1)
  echo "+ $*"
  [ "$DRY" = "1" ] || "$@"
}

if [ "$DRY" != "1" ]; then
  echo "== Kiểm tra endpoint phục vụ đúng model (dừng nếu sai)"
  # shellcheck disable=SC2086
  $PY -m restep_pilot.check_model $MODELS || { echo "check_model thất bại: sửa id/endpoint trong restep_pilot/models.py hoặc biến RESTEP_ROUTE_*"; exit 2; }
fi

for m in $MODELS; do
  slug=$($PY -c "from restep_pilot import models; print(models.slug('$m'))")
  for s in $SETS; do
    case "$s" in
      move) ids=restep_work/move_all431.txt; arms=A,Acand,C; cap=${MAX_USD:-$(cap_for "$m" move)} ;;
      full) ids=restep_work/ids_full1099.txt; arms=A,C;      cap=${MAX_USD:-$(cap_for "$m" full)} ;;
      *) echo "SETS chỉ nhận move|full, gặp: $s"; exit 2 ;;
    esac
    name=kb7_${slug}_${s}
    echo "== $name: model=$m, nhánh=$arms, trần \$$cap"
    # shellcheck disable=SC2086
    run $PY -m restep_pilot run --name "$name" --model "$m" --ids-file "$ids" --arms "$arms" $COMMON --max-usd "$cap"
    rc=$?
    if [ "$DRY" != "1" ]; then
      [ $rc -eq 3 ] && echo "!! $name dừng theo tiêu chí dừng (mã 3): xem log, KHÔNG coi là chạy xong"
      # shellcheck disable=SC2086
      run $PY -m restep_pilot report --name "$name" --contract "$CONTRACT" --metric official \
          --compare "$([ "$s" = move ] && echo 'Acand>C,A>Acand,A>C' || echo 'A>C')" \
          > "restep_work/reports/${name}_official.txt" 2>&1
    fi
  done
done

if [ "$DRY" != "1" ]; then
  $PY restep_work/kb7_table.py > restep_work/reports/KB7_models.md && echo "Bảng: restep_work/reports/KB7_models.md"
fi
