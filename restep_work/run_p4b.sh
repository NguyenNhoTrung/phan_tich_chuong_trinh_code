#!/bin/bash
# P4b (chấm lại hai cổng) chạy SAU KHI lượt overnight xong — không chạy song song với lượt gpt-4o-mini.
cd /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning
PY=.venv-linux/bin/python
L=restep_work/p4b.log
log() { echo "[$(date -u '+%F %H:%M') UTC] $*" | tee -a $L; }
log "chờ run_overnight.sh xong..."
while pgrep -f "bash restep_work/run_overnight.sh" >/dev/null; do sleep 120; done
export RESTEP_SLOTS=12
rep() { $PY restep_work/p4b_report.py > restep_work/reports/P4b_two_gates.md 2>>$L; }
( while true; do sleep 1800; rep; done ) & RL=$!
# Thứ tự ưu tiên: baseline chính (simple gpt-4o-mini) -> các nhánh của mình ở cổng lỏng -> baseline còn lại
for s in pub:simple_gpt-4o-mini our pub:ma_gpt-4o-mini pub:rag_gpt-4o-mini pub:agent_gpt-4o pub:simple_deepseek-chat; do
  for pass in 1 2; do   # lượt 2 chạy lại các bản ghi INFRA
    log "P4b $s (lượt $pass)"
    $PY restep_work/p4b_rescore.py --sources $s --gates strict,lenient --workers 32 >> $L 2>&1
  done
  rep
done
kill $RL 2>/dev/null
rep
log "P4b XONG. Xem restep_work/reports/P4b_two_gates.md"
