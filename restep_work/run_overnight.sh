#!/usr/bin/env bash
# ReStep v4: chạy thí nghiệm chính qua đêm, trong ngân sách cố định, rồi tự viết báo cáo.
#   tmux new -s restep 'bash restep_work/run_overnight.sh'
# Xem:      tmux attach -t restep   (thoát không dừng: Ctrl-b rồi d)
# Kết quả:  restep_work/reports/SUMMARY.md   (cập nhật mỗi 30 phút và khi xong)
# Chạy lại an toàn: bản ghi đã xong được bỏ qua; lời gọi LLM và kết quả build đã có nằm trong cache.
set -uo pipefail
cd "$(dirname "$0")/.."
PY=.venv-linux/bin/python
W=restep_work
R=$W/reports
mkdir -p "$R"
export RESTEP_SLOTS=${RESTEP_SLOTS:-12}
# Chi phí tính từ thời điểm này (gồm cả phần đã tiêu từ lượt trước tối nay).
T0=${T0:-1794764341}
HARD_CAP=${HARD_CAP:-20}          # USD, TỔNG cho cả đêm; watchdog dừng mọi lượt nếu vượt
COMMON="--level build --inner-level rm --budget 3 --max-verify 3 --backend openrouter"
log() { echo "[$(date -u '+%Y-%m-%d %H:%M UTC')] $*" | tee -a "$W/overnight.log"; }
spent() {
  $PY - "$T0" <<'PYEOF'
import json, glob, os, sys
t0 = float(sys.argv[1]); tot = 0.0
for f in glob.glob("restep_work/llm_cache/*/*.json"):
    if os.path.getmtime(f) < t0:
        continue
    try:
        r = json.load(open(f))
    except ValueError:
        continue
    if r.get("ts", 0) >= t0:
        tot += (r.get("prompt_tokens", 0) * 0.15 + r.get("completion_tokens", 0) * 0.60) / 1e6
print(round(tot, 3))
PYEOF
}
left() { $PY -c "print(max(0.0, round($HARD_CAP - $(spent), 3)))"; }
summary() { $PY "$W/summarize.py" --since "$T0" > "$R/SUMMARY.md.tmp" 2> "$R/summary.err" \
            && mv "$R/SUMMARY.md.tmp" "$R/SUMMARY.md" && log "SUMMARY cập nhật (đã tiêu \$$(spent))"; }
# Mỗi lượt 2 vòng: vòng 2 chỉ làm lại bản ghi lỗi gọi API / lỗi hạ tầng.
run2() {
  local name=$1; shift
  for pass in 1 2; do
    local l; l=$(left)
    if $PY -c "import sys; sys.exit(0 if $l > 0.05 else 1)"; then
      log "$name vòng $pass (ngân sách còn \$$l)"
      $PY -m restep_pilot run --name "$name" "$@" --max-usd "$l" >> "$W/$name.log" 2>&1
    else
      log "$name: HẾT NGÂN SÁCH, bỏ qua"
    fi
  done
}

log "BẮT ĐẦU. Trần cứng \$$HARD_CAP; đã tiêu từ T0: \$$(spent)"
$PY -m restep_pilot.check_model >> "$W/overnight.log" 2>&1 || { log "LỖI: OpenRouter không dùng được"; exit 1; }

# Watchdog: dừng mọi lượt chạy nếu tổng chi phí vượt trần (mỗi lượt cũng tự dừng theo --max-usd).
( while true; do
    s=$(spent)
    if $PY -c "import sys; sys.exit(0 if $s > $HARD_CAP else 1)"; then
      log "WATCHDOG: đã tiêu \$$s > \$$HARD_CAP, dừng mọi lượt chạy"
      pkill -f "restep_pilot run --name" ; touch "$W/BUDGET_EXHAUSTED"; break
    fi
    sleep 60
  done ) &
WD=$!
( while true; do sleep 1800; summary; done ) &
SUMLOOP=$!

# 0) Build lại các cặp (commit, JDK) còn lỗi, song song vừa phải (không tốn LLM)
log "build trước: làm lại các cặp lỗi"
$PY -m restep_pilot.prewarm --per-commit --workers 4 >> "$W/prewarm_progress.log" 2>&1 &
PRE=$!

# 1) Nhánh không LLM trên 431 Move, hai giao ước (chỉ tốn máy), chạy nền suốt đêm
for c in original extended; do
  ( for pass in 1 2; do $PY -m restep_pilot run --name gate1_DZ_$c --contract $c \
        --ids-file $W/move_all431.txt --arms D,Z --level build --workers 4 --backend mock >> "$W/gate1_DZ_$c.log" 2>&1; done ) &
done

# 2) BẢNG CHÍNH: Full 1.099, giao ước gốc (so với paper)
run2 full_original --contract original --ids-file $W/ids_full1099.txt --arms A,Acand,B,C,D,Z,CFL $COMMON \
     --rep 0 --workers 32
summary
# 3) Full 431 Move, giao ước mở rộng (kiểu lồng / cùng file)
run2 full_extended --contract extended --ids-file $W/move_all431.txt --arms A,Acand,B,C,D,Z,CFL $COMMON \
     --rep 0 --workers 32
summary
# 4) BoN trên Full, giao ước gốc (H4), dùng phần ngân sách còn lại
run2 full_original --contract original --ids-file $W/ids_full1099.txt --arms BoN $COMMON --rep 0 --workers 32
summary

wait $PRE 2>/dev/null
log "chờ các lượt D/Z xong..."
while pgrep -f "name gate1_DZ" >/dev/null; do sleep 60; done
kill $WD $SUMLOOP 2>/dev/null
summary
for run in full_original full_extended gate1_DZ_original gate1_DZ_extended; do
  [ -d "$W/runs/$run" ] && $PY -m restep_pilot report --name $run --metric official \
      --compare "Acand>C,A>Acand,A>B,CFL>C,BoN>C,Z>C,D>C,A>C" > "$R/${run}_official.txt" 2>&1
done
log "XONG TẤT CẢ. Đã tiêu \$$(spent) / \$$HARD_CAP. Mở $R/SUMMARY.md"
