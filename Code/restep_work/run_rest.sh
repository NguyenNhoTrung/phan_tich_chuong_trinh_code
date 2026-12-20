#!/bin/bash
# ReStep v4: chạy NỐT mọi việc còn thiếu để có báo cáo đầy đủ, KHÔNG dùng số liệu công bố của paper.
#   tmux new -s rest 'bash restep_work/run_rest.sh'
# Chạy lại an toàn: bản ghi đã xong được bỏ qua, bản ghi INFRA được thử lại.
# Bật/tắt từng bước bằng biến môi trường, vd:  DO_PILOT=0 DO_QWEN=0 bash restep_work/run_rest.sh
set -uo pipefail
cd "$(dirname "$0")/.."
PY=.venv-linux/bin/python
W=restep_work
R=$W/reports
export RESTEP_SLOTS=${RESTEP_SLOTS:-12}
T0=${T0:-1794764341}
HARD_CAP=${HARD_CAP:-30}                       # USD, tổng tính từ T0 (đã tiêu ~\$10)
QWEN_MODEL=${QWEN_MODEL:-qwen/qwen-2.5-coder-32b-instruct}   # OpenRouter không có bản 14B
COMMON="--level build --inner-level rm --budget 3 --max-verify 3 --backend openrouter --workers 16"
log() { echo "[$(date -u '+%Y-%m-%d %H:%M UTC')] $*" | tee -a "$W/rest.log"; }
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
    if r.get("ts", 0) >= t0:   # giá gpt-4o-mini; với Qwen chỉ là ước lượng
        tot += (r.get("prompt_tokens", 0) * 0.15 + r.get("completion_tokens", 0) * 0.60) / 1e6
print(round(tot, 3))
PYEOF
}
left() { $PY -c "print(max(0.0, round($HARD_CAP - $(spent), 3)))"; }
run2() {  # 2 lượt: lượt 2 làm lại INFRA / lỗi API
  local name=$1; shift
  for pass in 1 2; do
    local l; l=$(left)
    if $PY -c "import sys; sys.exit(0 if $l > 0.05 else 1)"; then
      log "$name lượt $pass (còn \$$l)"
      $PY -m restep_pilot run --name "$name" "$@" --max-usd "$l" >> "$W/$name.log" 2>&1
    else
      log "$name: HẾT NGÂN SÁCH, bỏ qua"
    fi
  done
}

log "BẮT ĐẦU run_rest. Đã tiêu \$$(spent) / \$$HARD_CAP"
log "chờ P4b lenient đang chạy xong..."
while pgrep -f "p4b_rescore.py" >/dev/null; do sleep 60; done
$PY -m restep_pilot.check_model >> "$W/rest.log" 2>&1 || { log "LỖI: OpenRouter không dùng được"; exit 1; }

# ---- Nhánh B (không LLM, chạy nền): P1 đầy đủ 1.099 x 3 lần -> flaky + dev_official cho MỌI instance
if [ "${DO_P1:-1}" = 1 ]; then
  ( log "P1 full 1099 x3 (out=p1_full3)"
    $PY -m restep_pilot p1 --ids-file $W/ids_full1099.txt --repeats 3 --workers 8 --out p1_full3 >> $W/p1_full3.log 2>&1
    $PY -m restep_pilot p1 --ids-file $W/ids_full1099.txt --repeats 3 --workers 8 --out p1_full3 >> $W/p1_full3.log 2>&1
    log "P1 xong" ) &
  P1PID=$!
fi

# ---- 1) Dọn INFRA còn sót (không / gần như không tốn LLM)
for c in original extended; do
  $PY -m restep_pilot run --name gate1_DZ_$c --contract $c --ids-file $W/move_all431.txt \
      --arms D,Z --level build --workers 8 --backend mock >> $W/gate1_DZ_$c.log 2>&1
done
run2 full_original      --contract original --ids-file $W/ids_full1099.txt --arms A,Acand,B,C,D,Z,CFL $COMMON --rep 0
run2 full_original_Bfix --contract original --ids-file $W/ids_extract441.txt --arms B $COMMON --rep 0

# ---- 2) H4: BoN trên Full, giao ước gốc
run2 full_original --contract original --ids-file $W/ids_full1099.txt --arms BoN $COMMON --rep 0

# ---- 3) Giao ước mở rộng, 431 Move: đủ nhánh (đang thiếu Acand, B, CFL; D, Z để so cùng run)
run2 full_extended --contract extended --ids-file $W/move_all431.txt --arms A,Acand,B,C,D,Z,CFL $COMMON --rep 0

# ---- 4) Kiểm tra tuần tự = song song (Cổng 0; equiv_seq mới có 2/40)
RESTEP_POOL=seq RESTEP_SLOTS=1 $PY -m restep_pilot run --name equiv_seq --ids-file $W/ids_equiv20.txt \
    --arms D,Z --level build --workers 1 --backend mock >> $W/equiv_seq.log 2>&1
$PY -m restep_pilot run --name equiv_par --ids-file $W/ids_equiv20.txt \
    --arms D,Z --level build --workers 16 --backend mock >> $W/equiv_par.log 2>&1
$PY -m restep_pilot compare-runs --a equiv_seq --b equiv_par > $R/equiv_compare.txt 2>&1

# ---- 5) Pilot 200 x 3 lần (phương sai giữa các lần chạy), cả hai giao ước
if [ "${DO_PILOT:-1}" = 1 ]; then
  for r in 0 1 2; do
    run2 pilot_original --contract original --n 37 --rep $r --arms A,Acand,B,C,D,Z,CFL,BoN $COMMON
  done
  for r in 0 1 2; do
    run2 pilot_extended --contract extended --n 37 --rep $r --types "Move Method,Move And Rename Method" \
         --arms A,Acand,B,C,D,Z,CFL,BoN $COMMON
  done
fi

# ---- 6) P4b: chấm lại MỌI đầu ra công bố bằng harness của mình, cổng strict + lenient (không gọi LLM)
#      Đây là số baseline dùng trong báo cáo thay cho số tự báo cáo của paper.
log "chờ run_queue2.sh (tmux queue) xong để không chấm P4b chồng nhau..."
while pgrep -f "run_queue2.sh" >/dev/null || pgrep -f "p4b_rescore.py" >/dev/null; do sleep 120; done
for s in our pub:simple_gpt-4o-mini pub:rag_gpt-4o-mini pub:ma_gpt-4o-mini; do   # chỉ gpt-4o-mini
  for pass in 1 2; do
    log "P4b $s strict+lenient lượt $pass"
    $PY $W/p4b_rescore.py --sources $s --gates strict,lenient --workers 32 >> $W/p4b.log 2>&1
  done
  $PY $W/p4b_report.py > $R/P4b_two_gates.md 2>>$W/p4b.log
done

# ---- 7) Cổng 4: model nhỏ (H1 không bị bác bỏ ở Full -> điều kiện đã thỏa)
if [ "${DO_QWEN:-0}" = 1 ]; then
  log "Cổng 4: $QWEN_MODEL"
  RESTEP_MODEL=$QWEN_MODEL $PY -m restep_pilot.check_model >> "$W/rest.log" 2>&1 \
    && run2 full_original_qwen32b --contract original --ids-file $W/ids_full1099.txt --arms A,Acand,C,CFL \
            --model "$QWEN_MODEL" $COMMON --rep 0 \
    || log "Cổng 4: model không gọi được, bỏ qua"
fi

[ -n "${P1PID:-}" ] && { log "chờ P1..."; wait $P1PID; }

# ---- 8) Báo cáo
$PY $W/summarize.py --since "$T0" > $R/SUMMARY.md 2> $R/summary.err
CMP="Acand>C,A>Acand,A>B,CFL>C,BoN>C,Z>C,D>C,A>C"
for run in full_original full_extended full_original_Bfix gate1_DZ_original gate1_DZ_extended \
           pilot_original pilot_extended full_original_qwen32b; do
  [ -d "$W/runs/$run" ] || continue
  for m in official aligned_success; do
    $PY -m restep_pilot report --name $run --metric $m --compare "$CMP" > "$R/${run}_${m}.txt" 2>&1
  done
done
$PY $W/p4b_report.py > $R/P4b_two_gates.md 2>>$W/p4b.log
log "XONG run_rest. Đã tiêu \$$(spent) / \$$HARD_CAP"
