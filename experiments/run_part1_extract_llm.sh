#!/usr/bin/env bash
# Phần 1: Chạy lại nhánh C và Acand (cùng A mẫu) cho engine Extract (extract_v5)
# Khắc phục 328/441 bài lỗi OpenRouter HTTP 400 ("Request path cannot be relayed").
# Chạy từ thư mục gốc: research_reasoning/

set -euo pipefail

PY="${PY:-.venv-linux/bin/python}"
RUN_NAME="extract_v5"
IDS_FILE="restep_work/ids_extract441.txt"
RESULTS_FILE="restep_work/runs/${RUN_NAME}/results.jsonl"

if [[ ! -f ".env" ]] && [[ -z "${OPENROUTER_API_KEY:-}" ]]; then
  echo "[ERROR] Thiếu OPENROUTER_API_KEY (không thấy .env hoặc biến môi trường)." >&2
  exit 1
fi

echo "=== [1/4] Kiểm tra trạng thái hiện tại của ${RUN_NAME} ==="
"$PY" - <<'PYEOF'
import json, collections, pathlib

p = pathlib.Path("restep_work/runs/extract_v5/results.jsonl")
if not p.exists():
    print("Chưa có file results.jsonl")
else:
    counts = collections.Counter()
    http400 = collections.Counter()
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        arm = r.get("arm")
        err = str(r.get("error") or "")
        if "400" in err or "Request path cannot be relayed" in err:
            http400[arm] += 1
        elif r.get("infra_error"):
            counts[(arm, "infra")] += 1
        else:
            counts[(arm, "ok")] += 1
    print("Bản ghi hợp lệ:", dict(counts))
    print("Bản ghi HTTP 400:", dict(http400))
PYEOF

echo "=== [2/4] Kiểm tra nhanh kết nối OpenRouter trước khi chạy hàng loạt ==="
"$PY" - <<'PYEOF'
import os, urllib.request, json

key = os.environ.get("OPENROUTER_API_KEY", "")
if not key and os.path.exists(".env"):
    for line in open(".env"):
        if line.strip().startswith("OPENROUTER_API_KEY="):
            key = line.strip().split("=", 1)[1].strip().strip('"').strip("'")
if not key:
    raise SystemExit("Không đọc được OPENROUTER_API_KEY")

base = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")  # cùng URL với restep_pilot/config.py
req = urllib.request.Request(
    base + "/chat/completions",
    data=json.dumps({
        "model": "openai/gpt-4o-mini-2024-07-18",
        "messages": [{"role": "user", "content": "ping"}],
        "max_tokens": 5,
    }).encode(),
    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=30) as resp:
    print("OpenRouter ping status:", resp.status)
PYEOF

echo "=== [3/4] Chạy lại extract_v5 cho nhánh Acand, C (bỏ qua bài đã xong, chỉ gọi lại bài lỗi) ==="
# Giảm workers API xuống 4-6 để tránh lỗi relay/rate-limit của OpenRouter.
# Mỗi bài lỗi đã có 2 bản ghi HTTP 400; --max-error-retries mặc định 3 chỉ cho thêm 1 lần, nên nâng lên 6.
# Cần restep_pilot/stopping.py bản đã sửa (lỗi "cannot be relayed" không tính là lỗi vĩnh viễn), nếu không lệnh run bỏ qua cả 656 việc.
# RESTEP_POOL=v5x tách pool worktree với các run khác
export RESTEP_POOL="${RESTEP_POOL:-v5x}"
export RESTEP_SLOTS="${RESTEP_SLOTS:-12}"

"$PY" -m restep_pilot run \
  --name "$RUN_NAME" \
  --contract original \
  --ids-file "$IDS_FILE" \
  --arms Acand,C \
  --extract-engine \
  --level build \
  --inner-level rm \
  --budget 3 \
  --max-verify 3 \
  --k 5 \
  --rep 0 \
  --backend openrouter \
  --workers 6 \
  --max-error-retries 6 \
  --max-usd 2.0

echo "=== [4/4] Chạy lượt 2 để vét nốt các bài lỗi hạ tầng (nếu có) và tổng hợp lại SUMMARY.md ==="
"$PY" -m restep_pilot run \
  --name "$RUN_NAME" \
  --contract original \
  --ids-file "$IDS_FILE" \
  --arms Acand,C \
  --extract-engine \
  --level build \
  --inner-level rm \
  --budget 3 \
  --max-verify 3 \
  --k 5 \
  --rep 0 \
  --backend openrouter \
  --workers 6 \
  --max-error-retries 6 \
  --max-usd 1.0

"$PY" restep_work/summarize.py > restep_work/reports/SUMMARY_v5_updated.md
echo "Hoàn tất Phần 1. Xem bảng cập nhật tại restep_work/reports/SUMMARY_v5_updated.md"
