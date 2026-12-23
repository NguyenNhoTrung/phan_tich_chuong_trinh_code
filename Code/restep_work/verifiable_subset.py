"""Tập 271 bài kiểm chứng được: lời giải của developer qua cổng (P1) và dự án có chạy test (mọi dự án trừ guava,
vì lệnh build của guava trong benchmark có -DskipTests).

    python3 restep_work/verifiable_subset.py > ../Evidence/VERIFIABLE_271.txt      (chạy từ Code/)

Mỗi dòng một mã bài, cùng dạng với ids_full1099.txt. Chỉ dùng thư viện chuẩn.
"""
from kb11_table import developer_pass, project
from cluster_bootstrap import RUNS

tap = sorted(i for i in developer_pass() if project(i) != "guava")
assert len(tap) == 271, f"bài báo ghi 271 bài, dữ liệu cho {len(tap)}"
assert set(tap) <= set((RUNS.parent / "ids_full1099.txt").read_text(encoding="utf-8").split()), "có mã ngoài 1.099 bài"
print("\n".join(tap))
