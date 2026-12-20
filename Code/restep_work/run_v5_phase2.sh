#!/bin/bash
# v5 pha 2: thí nghiệm hoán đổi cho Extract Method với engine mới (chỉ gpt-4o-mini).
# Bước 1: mẫu 40 bài (phân tầng theo dự án) để đo thời gian; bước 2: đủ 441 bài (tiếp tục cùng tên run).
set -uo pipefail
cd "$(dirname "$0")/.."
PY=.venv-linux/bin/python
W=restep_work
export RESTEP_POOL=v5x RESTEP_SLOTS=${RESTEP_SLOTS:-12}
ARGS="--name extract_v5 --contract original --arms A,Acand,C,D,Z --extract-engine --level build --inner-level rm \
  --budget 3 --max-verify 3 --backend openrouter --workers 16 --max-usd 4"
log() { echo "[$(date -u '+%Y-%m-%d %H:%M UTC')] $*" | tee -a "$W/v5.log"; }
log "extract_v5: mẫu 40"; t0=$(date +%s)
$PY -m restep_pilot run $ARGS --ids-file $W/ids_extract_sample40.txt >> $W/v5_extract.log 2>&1
t1=$(date +%s); log "extract_v5 mẫu 40 xong sau $(( (t1-t0)/60 )) phút -> ước lượng 441 bài: $(( (t1-t0)*401/40/60 )) phút nữa"
for pass in 1 2; do
  log "extract_v5: đủ 441 (lượt $pass)"
  $PY -m restep_pilot run $ARGS --ids-file $W/ids_extract441.txt >> $W/v5_extract.log 2>&1
done
log "extract_v5 xong"
