#!/bin/bash
# v5 pha 1 (24/11): không cần code mới. Chỉ gpt-4o-mini.
#  1) chấm lại bản ghi build trượt do hạ tầng (--recheck-build-logs), LLM lấy từ cache
#  2) công bằng: C và Z KHÔNG dùng RM trong vòng (inner-level struct, 1 lần kiểm) trên 431 Move
set -uo pipefail
cd "$(dirname "$0")/.."
PY=.venv-linux/bin/python
W=restep_work
export RESTEP_SLOTS=${RESTEP_SLOTS:-16}
COMMON="--level build --budget 3 --backend openrouter --workers 16 --max-usd 3"
log() { echo "[$(date -u '+%Y-%m-%d %H:%M UTC')] $*" | tee -a "$W/v5.log"; }
log "pha 1 bắt đầu"
log "recheck full_original"
$PY -m restep_pilot run --name full_original --contract original --ids-file $W/ids_full1099.txt \
  --arms A,Acand,B,C,D,Z,CFL,BoN --inner-level rm --max-verify 3 $COMMON --recheck-build-logs >> $W/v5_recheck_orig.log 2>&1
log "recheck full_extended"
$PY -m restep_pilot run --name full_extended --contract extended --ids-file $W/move_all431.txt \
  --arms A,Acand,B,C,D,Z,CFL --inner-level rm --max-verify 3 $COMMON --recheck-build-logs >> $W/v5_recheck_ext.log 2>&1
for c in original extended; do
  log "fair_noRM_$c (C,Z không RM trong vòng)"
  $PY -m restep_pilot run --name fair_noRM_$c --contract $c --ids-file $W/move_all431.txt \
    --arms C,Z --inner-level struct --max-verify 1 $COMMON >> $W/v5_fair_$c.log 2>&1
done
log "pha 1 xong"
