#!/usr/bin/env bash
# Phát lại (Replay): tính lại kết quả thống kê từ bản ghi từng bài đã lưu rồi so từng byte với báo cáo trong repo.
# Không gọi LLM, không build Java, không cần dữ liệu SWE-Refactor. Chạy từ đâu cũng được:  bash Code/replay.sh
set -uo pipefail
cd "$(dirname "$0")"
PY="${PY:-python3}"; R=restep_work/reports; T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
export PYTHONDONTWRITEBYTECODE=1
"$PY" restep_work/cluster_bootstrap.py > "$T/CLUSTER_BOOTSTRAP.md" & p1=$!
"$PY" restep_work/commit_analysis.py   > "$T/COMMIT_ANALYSIS.md" & p2=$!
"$PY" restep_work/kb11_table.py        > "$T/KB11_models.md" & p3=$!
"$PY" restep_work/budget_ablation.py   > "$T/BUDGET_ABLATION.md" & p4=$!
loi=0
for x in "$p1 CLUSTER_BOOTSTRAP" "$p2 COMMIT_ANALYSIS" "$p3 KB11_models" "$p4 BUDGET_ABLATION"; do
  set -- $x
  if wait "$1" && cmp -s "$T/$2.md" "$R/$2.md"; then echo "KHỚP  $2.md"; else echo "LỆCH  $2.md"; diff "$T/$2.md" "$R/$2.md" | head -5; loi=1; fi
done
grep -F '| C − A, toàn tập' "$T/CLUSTER_BOOTSTRAP.md" || true
exit $loi
