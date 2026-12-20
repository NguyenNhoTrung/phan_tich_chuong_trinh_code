"""Ảnh hưởng của dự án guava và của từng commit lên các so sánh chính.

    python3 restep_work/commit_analysis.py [--boot 5000] [--seed 20261220] > restep_work/reports/COMMIT_ANALYSIS.md

Nhiều bài của SWE-Refactor lấy từ cùng một commit nên không độc lập. Script dùng lại đúng các so sánh trong
cluster_bootstrap.plan(), thêm: (1) khoảng tin cậy khi lấy mẫu lại COMMIT; (2) hiệu khi bỏ 1, 3, 5 commit góp nhiều nhất
cho chiều đang thắng; (3) hiệu khi bỏ lần lượt từng dự án; (4) trung bình theo commit (mỗi commit một phiếu).
Mục (2) chọn commit sau khi nhìn kết quả, nên là phân tích độ nhạy thăm dò, không phải kiểm định.
Chỉ dùng thư viện chuẩn, không gọi LLM, không build.
"""
from __future__ import annotations

import argparse
import collections
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cluster_bootstrap import latest, official, plan  # noqa: E402


def project(iid: str) -> str:
    return iid.split("::")[0]


def commit(iid: str) -> str:
    return iid.split("_")[0]


def vn(x: float, nd: int = 1) -> str:
    return ("+" if x >= 0 else "−") + f"{abs(x):.{nd}f}".replace(".", ",")


def pct(x: float) -> str:
    return f"{x:.1f}%".replace(".", ",")


def pairs(rs: dict, base: str, new: str, keep) -> dict:
    out = {}
    for (iid, arm), r in rs.items():
        if arm != base or not keep(r):
            continue
        b, n = official(r), official(rs.get((iid, new)))
        if b is not None and n is not None:
            out[iid] = (int(b), int(n))
    return out


def delta(pr: dict) -> float:
    return 100 * sum(n - b for b, n in pr.values()) / len(pr)


def group(pr: dict, key) -> dict:
    g = collections.defaultdict(lambda: [0, 0])
    for i, (b, n) in pr.items():
        g[key(i)][0] += 1
        g[key(i)][1] += n - b
    return g


def ci(pr: dict, key, n_boot: int, seed: int) -> tuple[float, float]:
    g = group(pr, key)
    vals, rng, out = [g[k] for k in sorted(g)], random.Random(seed), []
    for _ in range(n_boot):
        s = rng.choices(vals, k=len(vals))
        out.append(100 * sum(d for _, d in s) / sum(t for t, _ in s))
    out.sort()
    return out[int(0.025 * n_boot)], out[int(0.975 * n_boot) - 1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--boot", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=20261220)
    a = ap.parse_args()
    cache = {}
    data = []
    for run, base, new, keep, lab in plan():
        cache.setdefault(run, latest(run))
        data.append((lab, pairs(cache[run], base, new, keep)))

    print("# Ảnh hưởng của guava và của từng commit\n\nSinh bằng `restep_work/commit_analysis.py`. Không sửa tay.\n")
    allr = cache["full_original"]
    recs = {i: r for (i, arm), r in allr.items() if arm == "A"}
    print("## 1. Các bài tập trung ở bao nhiêu commit\n\n| Tập | Số bài | Số commit | Commit lớn nhất (số bài) | 5 commit lớn nhất (% số bài) |\n|---|---|---|---|---|")
    mv = ("Move Method", "Move And Rename Method")
    for name, f in [("Toàn bộ", lambda r: True), ("guava", lambda r: r["project"] == "guava"),
                    ("Ngoài guava", lambda r: r["project"] != "guava"), ("Move", lambda r: r["type"] in mv),
                    ("Move, guava", lambda r: r["type"] in mv and r["project"] == "guava"),
                    ("Move, ngoài guava", lambda r: r["type"] in mv and r["project"] != "guava"),
                    ("Extract Method", lambda r: r["type"] == "Extract Method")]:
        c = collections.Counter(commit(i) for i, r in recs.items() if f(r)).most_common()
        n = sum(x for _, x in c)
        k, top = c[0]
        print(f"| {name} | {n} | {len(c)} | `{k.split('::')[0]}::{k.split('::')[1][:8]}` ({top}) | {pct(100*sum(x for _, x in c[:5])/n)} |")

    print(f"\n## 2. Khoảng tin cậy 95% theo cụm commit\n\nLấy mẫu lại commit có hoàn lại, {a.boot} lần, seed {a.seed} (đặt lại cho mỗi so sánh). "
          "\"Trung bình theo commit\" cho mỗi commit trọng số bằng nhau.\n")
    print("| So sánh | n cặp | Số commit | Δ (điểm %) | CI 95% cụm commit | Trung bình theo commit | Commit: new hơn / base hơn | CI chứa 0? |\n|---|---|---|---|---|---|---|---|")
    for lab, pr in data:
        g = group(pr, commit)
        lo, hi = ci(pr, commit, a.boot, a.seed)
        m = 100 * sum(d / t for t, d in g.values()) / len(g)
        print(f"| {lab} | {len(pr)} | {len(g)} | {vn(delta(pr))} | [{vn(lo)}; {vn(hi)}] | {vn(m)} | "
              f"{sum(d > 0 for _, d in g.values())} / {sum(d < 0 for _, d in g.values())} | {'**Có**' if lo <= 0 <= hi else 'Không'} |")

    print("\n## 3. Bỏ các commit góp nhiều nhất cho chiều đang thắng (thăm dò)\n")
    print("| So sánh | Δ đủ bài | Bỏ 1 commit | Bỏ 3 commit | Bỏ 5 commit | Số bài bị bỏ (1 / 3 / 5) |\n|---|---|---|---|---|---|")
    for lab, pr in data:
        g, s = group(pr, commit), (1 if delta(pr) >= 0 else -1)
        order = sorted(g, key=lambda k: (-s * g[k][1], k))
        cells, cnt = [], []
        for k in (1, 3, 5):
            drop = set(order[:k])
            cells.append(vn(delta({i: v for i, v in pr.items() if commit(i) not in drop})))
            cnt.append(str(sum(g[c][0] for c in drop)))
        print(f"| {lab} | {vn(delta(pr))} | {' | '.join(cells)} | {' / '.join(cnt)} |")

    print("\n## 4. Bỏ lần lượt từng dự án\n\n| So sánh | Δ đủ bài | Δ nhỏ nhất (bỏ dự án) | Δ lớn nhất (bỏ dự án) | Δ khi bỏ guava |\n|---|---|---|---|---|")
    for lab, pr in data:
        loo = {p: delta({i: v for i, v in pr.items() if project(i) != p}) for p in {project(i) for i in pr}}
        mn, mx = min(loo, key=lambda p: (loo[p], p)), max(loo, key=lambda p: (loo[p], p))
        gv = vn(loo["guava"]) if "guava" in loo else "đã bỏ"
        print(f"| {lab} | {vn(delta(pr))} | {vn(loo[mn])} ({mn}) | {vn(loo[mx])} ({mx}) | {gv} |")


if __name__ == "__main__":
    main()
