#!/bin/bash
# v5 pha 3 (sau pha 1): chuẩn hóa định dạng (spotless) trước build cho MỌI nhánh, trên 88 bài từng trượt vì định dạng.
set -uo pipefail
cd "$(dirname "$0")/.."
PY=.venv-linux/bin/python
W=restep_work
export RESTEP_SLOTS=${RESTEP_SLOTS:-12}
log() { echo "[$(date -u '+%Y-%m-%d %H:%M UTC')] $*" | tee -a "$W/v5.log"; }
until grep -q "pha 1 xong" $W/v5.log; do sleep 120; done
COMMON="--level build --inner-level rm --budget 3 --max-verify 3 --backend openrouter --workers 12 --max-usd 3 --format-before-build"
for pass in 1 2; do
  log "fmt_original lượt $pass"
  $PY -m restep_pilot run --name fmt_original --contract original --ids-file $W/ids_format_fail.txt \
    --arms A,Acand,B,C,D,Z,CFL,BoN $COMMON >> $W/v5_fmt.log 2>&1
  log "fmt_extended lượt $pass"
  $PY -m restep_pilot run --name fmt_extended --contract extended --ids-file $W/ids_format_fail.txt \
    --arms A,Acand,B,C,D,Z,CFL $COMMON >> $W/v5_fmt.log 2>&1
done
log "pha 3 xong"
