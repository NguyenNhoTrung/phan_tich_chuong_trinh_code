#!/usr/bin/env bash
# Phần 2: Sửa lỗi khóa Gradle cho 37 bài D/Z của extract_v5 (hibernate-orm, jadx)
# và (tùy chọn) chấm lại 69 bản ghi lỗi hạ tầng với RESTEP_NO_BUILD_CACHE=1.
# Chạy từ thư mục gốc: research_reasoning/

set -euo pipefail

PY="${PY:-.venv-linux/bin/python}"
RUN_NAME="extract_v5"
IDS_FILE="restep_work/ids_extract441.txt"

echo "=== [1/4] Dọn Gradle daemon treo (bao gồm PID 4094916 nếu còn sống) ==="
if kill -0 4094916 2>/dev/null; then
  echo "Phát hiện PID 4094916 đang chạy -> gửi SIGTERM..."
  kill 4094916 || true
  sleep 2
  kill -9 4094916 2>/dev/null || true
fi

# Dừng mọi GradleDaemon còn sót từ các lần chạy trước
pkill -f "GradleDaemon" 2>/dev/null || true
sleep 2

echo "=== [2/4] Xóa các file .lock bị treo trong ~/.gradle/caches (giữ nguyên jar cache) ==="
if [[ -d "${HOME}/.gradle/caches" ]]; then
  find "${HOME}/.gradle/caches" -name "*.lock" -type f -delete 2>/dev/null || true
  echo "Đã dọn file .lock trong ~/.gradle/caches"
fi

echo "=== [3/4] Chạy lại D, Z trên extract_v5 với số worker thấp để tránh tranh chấp khóa Gradle ==="
# Dùng --workers 4 (thay vì 16-24) để tránh hibernate-orm và jadx đụng khóa Gradle cùng lúc
export RESTEP_POOL="${RESTEP_POOL:-v5x}"
export RESTEP_SLOTS="${RESTEP_SLOTS:-8}"

"$PY" -m restep_pilot run \
  --name "$RUN_NAME" \
  --contract original \
  --ids-file "$IDS_FILE" \
  --arms D,Z \
  --extract-engine \
  --level build \
  --inner-level rm \
  --max-verify 3 \
  --rep 0 \
  --backend mock \
  --workers 4

echo "=== [4/4] (Tùy chọn) Chấm lại 69 bản ghi lỗi hạ tầng với RESTEP_NO_BUILD_CACHE=1 ==="
# Đặt RECHECK_INFRA=1 khi gọi script nếu muốn chạy bước này:
#   RECHECK_INFRA=1 bash experiments/run_part2_extract_dz_gradle_fix.sh
if [[ "${RECHECK_INFRA:-0}" == "1" ]]; then
  echo "Đang chấm lại full_original và full_extended với RESTEP_NO_BUILD_CACHE=1..."
  RESTEP_NO_BUILD_CACHE=1 "$PY" -m restep_pilot run \
    --name full_original \
    --contract original \
    --ids-file restep_work/ids_full1099.txt \
    --arms A,Acand,B,C,D,Z,CFL,BoN \
    --level build \
    --inner-level rm \
    --budget 3 \
    --max-verify 3 \
    --k 5 \
    --rep 0 \
    --backend openrouter \
    --workers 8 \
    --recheck-build-logs

  RESTEP_NO_BUILD_CACHE=1 "$PY" -m restep_pilot run \
    --name full_extended \
    --contract extended \
    --ids-file restep_work/move_all431.txt \
    --arms A,Acand,B,C,D,Z,CFL \
    --level build \
    --inner-level rm \
    --budget 3 \
    --max-verify 3 \
    --k 5 \
    --rep 0 \
    --backend openrouter \
    --workers 8 \
    --recheck-build-logs
else
  echo "Bỏ qua bước recheck infra (đặt RECHECK_INFRA=1 để bật)."
fi

"$PY" restep_work/summarize.py > restep_work/reports/SUMMARY_v5_updated.md
echo "Hoàn tất Phần 2. Xem bảng cập nhật tại restep_work/reports/SUMMARY_v5_updated.md"
