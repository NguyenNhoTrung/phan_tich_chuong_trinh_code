#!/usr/bin/env bash
# Phần 2: Sửa lỗi khóa Gradle cho 37 bài D/Z của extract_v5 (hibernate-orm, jadx)
# và (tùy chọn) chấm lại 69 bản ghi lỗi hạ tầng với RESTEP_NO_BUILD_CACHE=1.
# Chạy từ thư mục gốc: research_reasoning/

set -euo pipefail

PY="${PY:-.venv-linux/bin/python}"
RUN_NAME="extract_v5"
IDS_FILE="restep_work/ids_extract441.txt"

echo "=== [1/4] Kiểm tra không có lượt restep nào đang chạy ==="
if pgrep -f "restep_pilot run" >/dev/null; then
  echo "[ERROR] Có lượt 'restep_pilot run' đang chạy; dừng nó trước (nếu không sẽ giết nhầm build đang dùng)." >&2
  exit 1
fi

echo "=== [2/4] Dừng các tiến trình Gradle/Java treo của pool v5x (chỉ trong restep_work/repos/.wt) ==="
# Build Gradle của harness dùng GRADLE_USER_HOME riêng theo worktree (restep_work/repos/.wt/<project>/_build_<pool>/
# .gradle-home-N, xem harness.build_env), không dùng ~/.gradle. Khóa treo là do tiến trình còn sống giữ khóa, nên chỉ
# cần dừng đúng các tiến trình đó; không xóa file .lock (Gradle tự quản lý khi không còn tiến trình giữ).
# Lọc theo đường dẫn thay vì PID cố định: PID 4094916 (daemon từ 24/11) có thể đã được hệ điều hành cấp lại.
WT="$(pwd)/restep_work/repos/.wt/"
PIDS="$(pgrep -f -- "${WT}[^ ]*_build_${RESTEP_POOL:-v5x}" || true)"
if [[ -n "$PIDS" ]]; then
  echo "Dừng: $PIDS"
  kill $PIDS 2>/dev/null || true
  sleep 5
  kill -9 $PIDS 2>/dev/null || true
else
  echo "Không có tiến trình treo."
fi

echo "=== [3/4] Chạy lại D, Z trên extract_v5 với số worker thấp để tránh tranh chấp khóa Gradle ==="
# Dùng --workers 4 (thay vì 16-24) để tránh hibernate-orm và jadx đụng khóa Gradle cùng lúc.
# 3/37 bản ghi đã đủ 3 lần thử INFRA (mặc định --max-infra-retries 3) nên sẽ bị bỏ qua; nâng lên 5.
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
  --max-infra-retries 5 \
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
