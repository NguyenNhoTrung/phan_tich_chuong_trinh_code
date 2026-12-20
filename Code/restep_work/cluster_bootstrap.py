"""Khoảng tin cậy theo cụm dự án cho các so sánh ghép cặp chính (đáp ứng nhận xét của giảng viên, Tiêu chí 4).

McNemar coi mọi instance là độc lập, nhưng các instance cùng dự án dùng chung lệnh build, bộ test và cấu trúc mã.
Script này lấy mẫu lại DỰ ÁN (có hoàn lại, mặc định 5.000 lần), giữ nguyên mọi instance của dự án được chọn,
và tính khoảng phân vị 95% cho hiệu số tỷ lệ thành công (new − base). Chỉ dùng thư viện chuẩn.

    python3 restep_work/cluster_bootstrap.py [--boot 5000] [--seed 20261208] > restep_work/reports/CLUSTER_BOOTSTRAP.md

Nguồn: bản ghi hợp lệ mới nhất cho mỗi (instance, nhánh) trong runs/<run>/results.jsonl, nhánh B của
full_original lấy từ full_original_Bfix (cùng quy tắc với summarize.py). Metric: official (RM ∧ build + test).
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import random
from pathlib import Path

RUNS = Path(__file__).resolve().parent / "runs"
MOVE = ("Move Method", "Move And Rename Method")
OVERLAY = {"full_original": [("full_original_Bfix", {"B"})]}


def _latest_raw(run: str) -> dict:
    out = {}
    f = RUNS / run / "results.jsonl"
    if not f.exists():
        return out
    for ln in f.read_text().splitlines():
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        if r.get("rep", 0) != 0:
            continue
        k = (r["iid"], r["arm"])
        bad = bool(r.get("infra_error") or r.get("error"))
        if k in out and bad and not (out[k].get("infra_error") or out[k].get("error")):
            continue
        out[k] = r
    return out


def latest(run: str) -> dict:
    out = _latest_raw(run)
    for other, arms in OVERLAY.get(run, []):
        for k, r in _latest_raw(other).items():
            if k[1] in arms and not (r.get("infra_error") or r.get("error")):
                out[k] = r
    return out


def official(r):
    """Giống summarize.outcome(..., 'official'): trượt trước build là thất bại; lỗi/skip/hạ tầng là None."""
    if r is None or r.get("error") or r.get("skipped") or r.get("infra_error"):
        return None
    if r.get("official") is not None:
        return bool(r["official"])
    if r.get("passed", {}).get("rm") is False or r.get("level_reached") in ("", "parse", "struct"):
        return False
    return None


def mcnemar_exact(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, p)


def compare(rs: dict, base: str, new: str, keep, n_boot: int, rng: random.Random) -> dict | None:
    per_proj = collections.defaultdict(list)  # project -> [(base_ok, new_ok)]
    for (iid, arm), r in rs.items():
        if arm != base or not keep(r):
            continue
        b, n = official(r), official(rs.get((iid, new)))
        if b is None or n is None:
            continue
        per_proj[r["project"]].append((b, n))
    if not per_proj:
        return None
    pairs = [p for v in per_proj.values() for p in v]
    N = len(pairs)
    nb, nn = sum(b for b, _ in pairs), sum(n for _, n in pairs)
    plus = sum(1 for b, n in pairs if n and not b)
    minus = sum(1 for b, n in pairs if b and not n)
    projs = sorted(per_proj)
    agg = {p: (len(v), sum(n - b for b, n in v)) for p, v in per_proj.items()}
    deltas = []
    for _ in range(n_boot):
        tot = diff = 0
        for p in (rng.choice(projs) for _ in projs):
            tot += agg[p][0]
            diff += agg[p][1]
        deltas.append(diff / tot)
    deltas.sort()
    lo, hi = deltas[int(0.025 * n_boot)], deltas[int(0.975 * n_boot) - 1]
    fav_new = sum(1 for p in projs if agg[p][1] > 0)
    fav_base = sum(1 for p in projs if agg[p][1] < 0)
    return {"n": N, "base": nb, "new": nn, "plus": plus, "minus": minus, "delta": (nn - nb) / N,
            "p": mcnemar_exact(plus, minus), "lo": lo, "hi": hi, "n_proj": len(projs),
            "fav_new": fav_new, "fav_base": fav_base}


def plan():
    """Danh sách so sánh (run, base, new, lọc, nhãn). Thứ tự quyết định chuỗi số ngẫu nhiên: đổi thứ tự là đổi CI."""
    allr = lambda r: True  # noqa: E731
    noguava = lambda r: r["project"] != "guava"  # noqa: E731
    move = lambda r: r["type"] in MOVE  # noqa: E731
    move_ng = lambda r: r["type"] in MOVE and r["project"] != "guava"  # noqa: E731
    return [
        ("full_original", "A", "C", allr, "C − A, toàn tập (ReStep vs simple prompt)"),
        ("full_original", "CFL", "C", allr, "C − CFL, toàn tập"),
        ("full_original", "BoN", "C", allr, "C − BoN, toàn tập"),
        ("full_original", "A", "C", noguava, "C − A, bỏ guava"),
        ("full_original", "CFL", "C", noguava, "C − CFL, bỏ guava"),
        ("full_original", "C", "BoN", noguava, "BoN − C, bỏ guava"),
        ("full_original", "Acand", "C", move, "C − Acand, Move (Δexec, giao ước gốc)"),
        ("full_original", "A", "Acand", move, "Acand − A, Move (hiệu của danh sách ứng viên)"),
        ("full_original", "Z", "C", move, "C − Z, Move (LLM vs heuristic)"),
        ("full_original", "Acand", "C", move_ng, "C − Acand, Move bỏ guava"),
        ("full_original", "A", "B", lambda r: r["type"] == "Extract Method", "B − A, Extract (quyết định hoàn hảo)"),
        ("full_extended", "Acand", "C", move, "C − Acand, Move, giao ước mở rộng"),
        ("full_extended", "Z", "C", move, "C − Z, Move, giao ước mở rộng"),
    ]


def run_plan(n_boot: int = 5000, seed: int = 20261208) -> list[tuple[str, dict | None]]:
    """Chạy mọi so sánh trong plan() theo đúng thứ tự, trả về [(nhãn, kết quả compare hoặc None)]."""
    rng = random.Random(seed)
    cache, out = {}, []
    for run, base, new, keep, lab in plan():
        if run not in cache:
            cache[run] = latest(run)
        out.append((lab, compare(cache[run], base, new, keep, n_boot, rng)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=20261208)
    a = ap.parse_args()
    print("# Khoảng tin cậy theo cụm dự án (bootstrap)\n")
    print(f"Lấy mẫu lại dự án có hoàn lại, {a.boot} lần, seed {a.seed}. Δ = hiệu tỷ lệ thành công official "
          "(new − base) trên các cặp có kết quả ở cả hai nhánh. p là McNemar chính xác, coi instance độc lập "
          "(như paper). CI cụm chứa 0 nghĩa là kết luận không còn đứng khi tính tương quan theo dự án.\n")
    print("| So sánh | n cặp | base | new | new+ / new− | Δ (điểm %) | p McNemar | CI 95% theo dự án | "
          "Số dự án: new hơn / base hơn (trên tổng) | Kết luận còn đứng? |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for lab, s in run_plan(a.boot, a.seed):
        if s is None:
            print(f"| {lab} | _(không có dữ liệu)_ |||||||||")
            continue
        stands = "Có" if (s["lo"] > 0 or s["hi"] < 0) else "**Không** (CI chứa 0)"
        print(f"| {lab} | {s['n']} | {s['base']} | {s['new']} | +{s['plus']} / −{s['minus']} | "
              f"{100 * s['delta']:+.1f} | {s['p']:.2g} | [{100 * s['lo']:+.1f}; {100 * s['hi']:+.1f}] | "
              f"{s['fav_new']} / {s['fav_base']} (trên {s['n_proj']}) | {stands} |")


if __name__ == "__main__":
    main()
