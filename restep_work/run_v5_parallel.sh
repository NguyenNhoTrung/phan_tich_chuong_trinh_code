#!/bin/bash
# v5: chạy SONG SONG các việc còn lại (chỉ gpt-4o-mini). Mỗi việc một nhóm worktree riêng (RESTEP_POOL) và một tên
# run riêng, nên không tranh slot và không trùng --name. Mỗi việc 2 lượt (lượt 2 làm lại lỗi hạ tầng / API).
# Giới hạn thật của máy là số thread (TasksMax 32768), không phải RAM: tổng worker giữ ở mức ~100.
set -uo pipefail
cd "$(dirname "$0")/.."
PY=.venv-linux/bin/python
W=restep_work
log() { echo "[$(date -u '+%Y-%m-%d %H:%M UTC')] $*" | tee -a "$W/v5.log"; }

job() {  # job <pool> <tên log> <tham số run...>
  local pool=$1 lg=$2; shift 2
  (
    export RESTEP_POOL=$pool RESTEP_SLOTS=${RESTEP_SLOTS:-12}
    for pass in 1 2; do
      log "$lg lượt $pass bắt đầu"; t0=$(date +%s)
      $PY -m restep_pilot run "$@" >> "$W/$lg.log" 2>&1
      log "$lg lượt $pass xong sau $(( ($(date +%s)-t0)/60 )) phút"
    done
  ) &
}

C="--level build --budget 3 --backend openrouter --workers 14 --max-usd 3"
MV="--ids-file $W/move_all431.txt"
FF="--ids-file $W/ids_format_fail.txt"

log "song song: bắt đầu 5 việc"
job v5r  v5_recheck_ext   --name full_extended --contract extended $MV --arms A,Acand,B,C,D,Z,CFL \
    --inner-level rm --max-verify 3 $C --recheck-build-logs
job v5n1 v5_fair_original --name fair_noRM_original --contract original $MV --arms C,Z --inner-level struct --max-verify 1 $C
job v5n2 v5_fair_extended --name fair_noRM_extended --contract extended $MV --arms C,Z --inner-level struct --max-verify 1 $C
job v5f1 v5_fmt_original  --name fmt_original --contract original $FF --arms A,Acand,B,C,D,Z,CFL,BoN \
    --inner-level rm --max-verify 3 $C --format-before-build
job v5f2 v5_fmt_extended  --name fmt_extended --contract extended $FF --arms A,Acand,B,C,D,Z,CFL \
    --inner-level rm --max-verify 3 $C --format-before-build
wait
log "song song: cả 5 việc xong"
