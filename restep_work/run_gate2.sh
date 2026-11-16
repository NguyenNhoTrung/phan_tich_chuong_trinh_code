#!/usr/bin/env bash
# Cổng 2 (Pilot 200, rep 0) với tổng ngân sách LLM cố định. Chạy từ research_reasoning/:
#   PY=<python> TOTAL_USD=5 bash restep_work/run_gate2.sh
set -uo pipefail
PY=${PY:-python}
TOTAL=${TOTAL_USD:-5}
W=restep_work
export RESTEP_SLOTS=${RESTEP_SLOTS:-48}
COMMON="--level build --inner-level rm --budget 3 --max-verify 3 --rep 0 --workers 40 --backend openrouter"

spent() {  # chi phí THẬT kể từ T0: mỗi lời gọi API thật được lưu vào llm_cache kèm token và thời điểm
  $PY - <<'PYEOF'
import json, glob, os
t0 = float(os.environ.get("GATE2_T0", "1794762000"))
pi, po = 0.15, 0.60  # USD / 1M token, gpt-4o-mini
tot = 0.0
for f in glob.glob("restep_work/llm_cache/*/*.json"):
    if os.path.getmtime(f) < t0:
        continue
    r = json.load(open(f))
    if r.get("ts", 0) >= t0:
        tot += (r.get("prompt_tokens", 0) * pi + r.get("completion_tokens", 0) * po) / 1e6
print(round(tot, 4))
PYEOF
}
left() { $PY -c "print(max(0.0, round($TOTAL - $(spent) - $1, 4)))"; }

L1=$($PY -c "print(max(0.0, round(2.0 - $(spent), 4)))")
echo "== Lượt 1: original A,Acand,B,C,D,Z (trần còn lại \$$L1, đã tiêu \$$(spent))"
$PY -m restep_pilot run --name pilot_original --contract original --n 37 --arms A,Acand,B,C,D,Z $COMMON --max-usd "$L1"
echo "đã tiêu: \$$(spent)"

L2=$($PY -c "print(max(0.0, min(3.0 - $(spent), $(left 0))))")
echo "== Lượt 2: extended, chỉ Move, A,Acand,B,C,D,Z (trần \$$L2)"
$PY -m restep_pilot run --name pilot_extended --contract extended --n 37 \
    --types "Move Method,Move And Rename Method" --arms A,Acand,B,C,D,Z $COMMON --max-usd "$L2"
echo "đã tiêu: \$$(spent)"

L3=$(left 0.05)
echo "== Lượt 3: original CFL,BoN (trần \$$L3)"
$PY -m restep_pilot run --name pilot_original_loops --contract original --n 37 --arms CFL,BoN $COMMON --max-usd "$L3"
echo "TỔNG đã tiêu: \$$(spent) / \$$TOTAL"
