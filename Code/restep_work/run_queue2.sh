#!/bin/bash
# Hàng đợi TUẦN TỰ các việc còn ảnh hưởng tới kết quả (16/11/2026). Thay phần còn lại của run_overnight.sh:
# bỏ BoN, bỏ CFL ở giao ước mở rộng, bỏ deepseek và cổng lenient cho các nhánh phụ trong P4b.
set -uo pipefail
cd "$(dirname "$0")/.."
PY=.venv-linux/bin/python
W=restep_work
R=$W/reports
export RESTEP_SLOTS=12
T0=1794764341
HARD_CAP=20
COMMON="--level build --inner-level rm --budget 3 --max-verify 3 --backend openrouter --workers 32 --rep 0"
log() { echo "[$(date -u '+%Y-%m-%d %H:%M UTC')] $*" | tee -a "$W/queue.log"; }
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
summary() { $PY "$W/summarize.py" --since "$T0" > "$R/SUMMARY.md.tmp" 2> "$R/summary.err" && mv "$R/SUMMARY.md.tmp" "$R/SUMMARY.md"; }
run2() {
  local name=$1; shift
  for pass in 1 2; do   # lượt 2: chạy lại bản ghi lỗi hạ tầng
    local l; l=$(left)
    if $PY -c "import sys; sys.exit(0 if $l > 0.05 else 1)"; then
      log "$name lượt $pass (ngân sách còn \$$l)"
      $PY -m restep_pilot run --name "$name" "$@" --max-usd "$l" >> "$W/$name.log" 2>&1
    else
      log "$name: HẾT NGÂN SÁCH, bỏ qua"
    fi
  done
}

log "BẮT ĐẦU hàng đợi (bản rút gọn, ưu tiên xong trong vài giờ). Đã tiêu \$$(spent) / \$$HARD_CAP"
# 1) Hoàn tất full_original (việc dở + chạy lại INFRA, 1 lượt)
$PY -m restep_pilot run --name full_original --contract original --ids-file $W/ids_full1099.txt --arms A,Acand,B,C,D,Z,CFL $COMMON --max-usd $(left) >> $W/full_original.log 2>&1
# 2) Nhánh B sau khi sửa prompt Extract Method (441 bài)
run2 full_original_Bfix --contract original --ids-file $W/ids_extract441.txt --arms B $COMMON
summary
# 3) Giao ước mở rộng, 431 Move: chỉ A và C (D, Z đã có ở gate1_DZ_extended)
run2 full_extended --contract extended --ids-file $W/move_all431.txt --arms A,C $COMMON
$PY -m restep_pilot report --name full_extended --metric official --compare "A>C" > "$R/full_extended_official.txt" 2>&1
$PY -m restep_pilot report --name full_original --metric official \
    --compare "Acand>C,A>Acand,A>B,CFL>C,Z>C,D>C,A>C" > "$R/full_original_official.txt" 2>&1
# 4) P4b cổng lenient: đầu ra simple gpt-4o-mini đã công bố + nhánh A, C của mình
log "P4b lenient"
$PY $W/p4b_rescore.py --sources pub:simple_gpt-4o-mini,our --gates lenient --workers 32 >> $W/p4b.log 2>&1
$PY $W/p4b_report.py > $R/P4b_two_gates.md 2>>$W/p4b.log
# 5) P1 trên mẫu 100 bài: lời giải developer qua cổng strict (trần oracle)
log "P1 mẫu 100"
$PY -m restep_pilot p1 --ids-file $W/ids_p1_sample100.txt --repeats 1 --workers 32 >> $W/p1_full.log 2>&1
# 6) Nếu còn thời gian: P4b strict cho simple gpt-4o-mini, rồi các baseline agent
for s in pub:simple_gpt-4o-mini pub:ma_gpt-4o-mini pub:rag_gpt-4o-mini pub:agent_gpt-4o; do
  log "P4b $s"
  $PY $W/p4b_rescore.py --sources $s --gates strict,lenient --workers 32 >> $W/p4b.log 2>&1
  $PY $W/p4b_report.py > $R/P4b_two_gates.md 2>>$W/p4b.log
done
summary
log "XONG HÀNG ĐỢI. Đã tiêu \$$(spent)"
