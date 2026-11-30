"""Phân tích ngân sách vòng lặp k = 1, 2, 3 (trả lời phản biện "vì sao là 3 lần") và số lần chạy lại hạ tầng.

Không gọi API, không build lại. Dựa trên quan sát: mọi vòng lặp (C, Z, CFL, BoN) dừng ở lần đầu tiên qua kiểm tra
trong vòng (inner_level = rm), nên kết quả ở ngân sách k < 3 suy ra được từ log của lượt chạy k = 3:

* Z   : lần qua thứ j = n_verify. j <= k thì giữ nguyên kết quả; j > k thì không có lời giải -> trượt. Chính xác.
* CFL : số vòng = len(rounds). <= k thì giữ nguyên; > k thì đầu ra cuối là vòng k-1, vốn đã trượt tầng rm
        (rm nằm trong cổng official) -> trượt. Chính xác.
* BoN : như CFL với `samples`; nếu không mẫu nào qua thì chọn mẫu 0 (đã trượt rm) -> trượt. Chính xác.
* C   : route engine, j = n_verify <= k thì giữ nguyên. j > k thì C rơi về đường dự phòng (LLM tự viết mã) mà
        lượt chạy chưa có -> chỉ cho được cận dưới (dự phòng trượt) và cận trên (dự phòng qua).
        route fallback / no_engine: giữ nguyên (cùng prompt, nhiệt độ 0, cùng ứng viên top-1).

Chạy:  python -I restep_work/budget_ablation.py [run ...]
"""
from __future__ import annotations

import collections
import json
import math
import sys
from pathlib import Path

RUNS = Path(__file__).resolve().parent / "runs"
MOVE = ("Move Method", "Move And Rename Method")


def load(run: str):
    """Trả về (bản ghi cuối theo khóa, danh sách bản ghi theo thứ tự cho mỗi khóa). Cùng quy tắc với summarize.latest."""
    out, seq = {}, collections.defaultdict(list)
    f = RUNS / run / "results.jsonl"
    if not f.exists():
        return out, seq
    for ln in f.read_text().splitlines():
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        k = (r["iid"], r["arm"], r.get("rep", 0))
        seq[k].append(r)
        bad = bool(r.get("infra_error") or r.get("error"))
        if k in out and bad and not (out[k].get("infra_error") or out[k].get("error")):
            continue
        out[k] = r
    return out, seq


def usable(r) -> bool:
    return not (r is None or r.get("error") or r.get("skipped") or r.get("infra_error"))


def at_k(r: dict, k: int):
    """Kết quả official ở ngân sách k: True/False, hoặc None nếu không xác định (C phải rơi về dự phòng)."""
    arm, ok = r["arm"], bool(r.get("official"))
    if arm == "Z":
        return ok and (r.get("n_verify") or 0) <= k
    if arm == "CFL":
        return ok and len(r.get("rounds") or []) <= k
    if arm == "BoN":
        return ok and len(r.get("samples") or []) <= k
    if arm == "C":
        if r.get("route") != "engine":
            return ok
        if (r.get("n_verify") or 0) <= k:
            return ok
        return None
    raise ValueError(arm)


def mcnemar(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    p = sum(math.comb(n, i) for i in range(0, min(b, c) + 1)) / 2 ** n
    return min(1.0, 2 * p)


def budget_table(run: str, subset: str):
    last, _ = load(run)
    arms = sorted({k[1] for k in last} & {"C", "Z", "CFL", "BoN"}, key=["C", "Z", "CFL", "BoN"].index)
    print(f"\n### {run}, {subset}\n")
    print("| Nhánh | n | k = 1 | k = 2 | k = 3 | Ghi chú |")
    print("|---|---|---|---|---|---|")
    res = {}
    for arm in arms:
        rs = [r for (i, a, _), r in last.items() if a == arm and usable(r)
              and (subset == "all" or (subset == "move") == (r["type"] in MOVE))]
        if not rs:
            continue
        cells, note = [], ""
        for k in (1, 2, 3):
            v = [at_k(r, k) for r in rs]
            lo, unk = sum(1 for x in v if x), sum(1 for x in v if x is None)
            cells.append(f"{lo}" if not unk else f"{lo} đến {lo + unk}")
            res[(arm, k)] = {r["iid"]: at_k(r, k) for r in rs}
        if arm == "C":
            fb = [r for r in rs if r.get("route") == "fallback"]
            rate = sum(1 for r in fb if r.get("official")) / len(fb) if fb else 0
            note = f"dự phòng đạt {sum(1 for r in fb if r.get('official'))}/{len(fb)} ({rate:.0%})"
        print(f"| {arm} | {len(rs)} | " + " | ".join(cells) + f" | {note} |")
    # phân bố lần qua
    print("\nLần qua kiểm tra trong vòng (chỉ các bài đạt official):\n")
    for arm in arms:
        rs = [r for (i, a, _), r in last.items() if a == arm and usable(r) and r.get("official")
              and (subset == "all" or (subset == "move") == (r["type"] in MOVE))]
        if arm == "C":
            rs = [r for r in rs if r.get("route") == "engine"]
            pos = collections.Counter(r.get("n_verify") for r in rs)
        elif arm == "Z":
            pos = collections.Counter(r.get("n_verify") for r in rs)
        elif arm == "CFL":
            pos = collections.Counter(len(r.get("rounds") or []) for r in rs)
        else:
            pos = collections.Counter(len(r.get("samples") or []) for r in rs)
        print(f"- {arm}: " + ", ".join(f"lần {j}: {pos[j]}" for j in sorted(pos)))
    # so sánh ghép cặp ở từng k
    print("\nGhép cặp C với đối thủ ở cùng k (C chỉ tính phần xác định; bài C không xác định bị loại):\n")
    print("| k | So sánh | n cặp | C+ / C− | p (McNemar) |")
    print("|---|---|---|---|---|")
    for k in (1, 2, 3):
        for other in ("CFL", "BoN", "Z"):
            a, b = res.get(("C", k)), res.get((other, k))
            if not a or not b:
                continue
            ids = [i for i in a if i in b and a[i] is not None]
            plus = sum(1 for i in ids if a[i] and not b[i])
            minus = sum(1 for i in ids if b[i] and not a[i])
            print(f"| {k} | C vs {other} | {len(ids)} | +{plus} / −{minus} | {mcnemar(plus, minus):.4f} |")
    for arm in arms:
        a, b = res.get((arm, 1)), res.get((arm, 3))
        ids = [i for i in a if i in b and a[i] is not None and b[i] is not None]
        plus = sum(1 for i in ids if b[i] and not a[i])
        minus = sum(1 for i in ids if a[i] and not b[i])
        print(f"| 3 so với 1 | {arm} | {len(ids)} | +{plus} / −{minus} | {mcnemar(plus, minus):.4f} |")


def infra_table(run: str):
    _, seq = load(run)
    first_ok = collections.Counter()
    never = collections.Counter()
    for k, rs in seq.items():
        if not rs or not rs[0].get("infra_error"):
            continue
        idx = next((j for j, r in enumerate(rs) if not r.get("infra_error")), None)
        if idx is None:
            never[len(rs)] += 1
        else:
            first_ok[idx + 1] += 1
    total = sum(1 for rs in seq.values() if rs)
    print(f"\n### Chạy lại hạ tầng, {run} ({total} cặp bài × nhánh)\n")
    print("| Lần chạy cho kết quả hợp lệ đầu tiên | Số cặp |")
    print("|---|---|")
    print(f"| 1 | {total - sum(first_ok.values()) - sum(never.values())} |")
    for j in sorted(first_ok):
        print(f"| {j} | {first_ok[j]} |")
    for j in sorted(never):
        print(f"| không hợp lệ sau {j} lần | {never[j]} |")


if __name__ == "__main__":
    runs = sys.argv[1:] or ["full_original", "full_extended"]
    for run in runs:
        for subset in ("move", "all"):
            budget_table(run, subset)
        infra_table(run)
