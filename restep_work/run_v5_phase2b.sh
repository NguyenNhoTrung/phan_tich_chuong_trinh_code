#!/bin/bash
# v5 pha 2b: hoán đổi cho Extract Method với engine mới (chỉ gpt-4o-mini).
# A lấy từ full_original (cùng đầu ra LLM vì cache), nên chỉ chạy Acand, C, D, Z.
# Chờ lượt mẫu 40 bài (cùng tên run) kết thúc: không chạy hai lượt cùng --name đồng thời.
set -uo pipefail
cd "$(dirname "$0")/.."
PY=.venv-linux/bin/python
W=restep_work
export RESTEP_POOL=v5x RESTEP_SLOTS=${RESTEP_SLOTS:-16}
ARGS="--name extract_v5 --contract original --arms Acand,C,D,Z --extract-engine --level build --inner-level rm \
  --budget 3 --max-verify 3 --backend openrouter --workers 28 --max-usd 4"
log() { echo "[$(date -u '+%Y-%m-%d %H:%M UTC')] $*" | tee -a "$W/v5.log"; }
while pgrep -f "name extract_v5 " > /dev/null; do sleep 60; done
log "extract_v5: mẫu 40 đã xong ($(grep -c . $W/runs/extract_v5/results.jsonl) bản ghi)"
for pass in 1 2; do
  log "extract_v5: đủ 441 (lượt $pass, 28 worker)"; t0=$(date +%s)
  $PY -m restep_pilot run $ARGS --ids-file $W/ids_extract441.txt >> $W/v5_extract.log 2>&1
  log "extract_v5 lượt $pass xong sau $(( ($(date +%s)-t0)/60 )) phút"
done
log "extract_v5 xong"
