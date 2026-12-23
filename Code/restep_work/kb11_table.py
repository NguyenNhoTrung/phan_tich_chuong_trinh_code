"""KB11 (đổi model): bảng kết quả đo trên 200 bài Move, nhánh A+ (Acand) và C.

    python3 restep_work/kb11_table.py > restep_work/reports/KB11_models.md

Mọi số đọc từ restep_work/runs/<lượt>/results.jsonl, chỉ dùng thư viện chuẩn. Metric `official` (RefactoringMiner
đúng loại, build của benchmark qua), giao ước gốc, rep 0. Quy tắc chọn bản ghi và khoảng tin cậy theo cụm giống
cluster_bootstrap.py.

Bảng chính dùng bản ghi gốc của gpt-4o-mini, cùng dữ liệu với mọi bảng khác của bài. Bảy lượt C của gpt-4o-mini được
chấm lại ngày 20/12 (runs/kb11_gpt4omini_chamlai) chỉ dùng ở phần độ nhạy, vì chỉ các lượt trượt bị nghi mới được
chấm lại nên việc sửa chỉ có thể làm tăng điểm.

Sonnet 5.5 là kết quả thăm dò: câu trả lời tạo ngoài pipeline, không lưu tham số sinh (runs/kb11_sonnet55/config.json).
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cluster_bootstrap import RUNS, _latest_raw, latest, mcnemar_exact, official  # noqa: E402

MODELS = [("gpt-4o-mini", "full_original"), ("GPT-4o", "gpt4o-full-002"),
          ("Llama 3.3 70B", "kb11_llama70b"), ("Sonnet 5.5", "kb11_sonnet55")]
P1 = RUNS.parent / "p1_full3" / "results.jsonl"


def project(iid: str) -> str:
    return iid.split("::")[0]


def commit(iid: str) -> str:
    return iid.split("_")[0]


def vn(x: float, nd: int = 1) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def sgn(x: float) -> str:
    return ("+" if x >= 0 else "−") + vn(abs(x))


def pv(p: float) -> str:
    return "< 0,0001" if p < 1e-4 else (vn(p, 4) if p < 0.01 else vn(p, 2))


def ci(pairs: dict, key, n_boot: int, seed: int) -> tuple[float, float]:
    agg = collections.defaultdict(lambda: [0, 0])
    for i, (b, n) in pairs.items():
        agg[key(i)][0] += 1
        agg[key(i)][1] += n - b
    vals, rng, out = [agg[k] for k in sorted(agg)], random.Random(seed), []
    for _ in range(n_boot):
        s = rng.choices(vals, k=len(vals))
        out.append(100 * sum(d for _, d in s) / sum(t for t, _ in s))
    out.sort()
    return out[int(0.025 * n_boot)], out[int(0.975 * n_boot) - 1]


def developer_pass() -> set:
    ok = set()
    for ln in P1.read_text().splitlines():
        r = json.loads(ln)
        if r.get("dev_official"):
            ok.add(r["iid"])
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=20261220)
    a = ap.parse_args(argv)

    recs = {m: latest(run) for m, run in MODELS}
    sample = {i for i, _ in recs["GPT-4o"]}
    assert all({i for i, _ in recs[m]} == sample for m, _ in MODELS[1:]), "các lượt không cùng tập bài"
    ok = {m: {(i, arm): official(recs[m].get((i, arm))) for i in sample for arm in ("Acand", "C")} for m, _ in MODELS}
    common = {i for i in sample if all(v[(i, arm)] is not None for v in ok.values() for arm in ("Acand", "C"))}
    dev = common & developer_pass()
    rescored = {}
    for ln in (RUNS / "kb11_gpt4omini_chamlai" / "results.jsonl").read_text().splitlines():
        r = json.loads(ln)
        if not r["control"]:
            rescored[(r["iid"], r["arm"])] = r["new_official"]

    def row(name, o, items):
        pr = {i: (int(o[(i, "Acand")]), int(o[(i, "C")])) for i in items}
        n, b, c = len(pr), sum(x for x, _ in pr.values()), sum(y for _, y in pr.values())
        plus, minus = sum(y > x for x, y in pr.values()), sum(x > y for x, y in pr.values())
        cc, cp = ci(pr, commit, a.boot, a.seed), ci(pr, project, a.boot, a.seed)
        cps = f"[{sgn(cp[0])}; {sgn(cp[1])}]" if len({project(i) for i in items}) > 1 else "–"
        return (f"| {name} | {b} ({vn(100*b/n)}%) | {c} ({vn(100*c/n)}%) | +{plus} / −{minus} | {sgn(100*(c-b)/n)} | "
                f"[{sgn(cc[0])}; {sgn(cc[1])}] | {cps} | {pv(mcnemar_exact(plus, minus))} |")

    head = ("| Model | A+ | C | C thắng / thua | C − A+ (điểm %) | CI 95% cụm commit | CI 95% cụm dự án | McNemar p |\n"
            "|---|---|---|---|---|---|---|---|")
    print("# KB11: đổi model (kết quả đo)\n\nSinh bằng `restep_work/kb11_table.py`. Không sửa tay.\n")
    print(f"Mẫu {len(sample)} bài Move; {len(common)} bài có kết quả hợp lệ ở cả hai nhánh của cả bốn model, "
          f"từ {len({commit(i) for i in common})} commit và {len({project(i) for i in common})} dự án.")
    print("Bị loại: " + ", ".join(sorted(sample - common)) + ".\n")
    print("Sonnet 5.5 là kết quả thăm dò: câu trả lời tạo ngoài pipeline, không lưu tham số sinh.\n")
    for title, items in [(f"Tất cả ({len(common)} bài)", common), (f"Lời giải của developer đạt ({len(dev)} bài)", dev),
                         (f"guava ({sum(project(i)=='guava' for i in common)} bài)", {i for i in common if project(i) == "guava"}),
                         (f"Ngoài guava ({sum(project(i)!='guava' for i in common)} bài)", {i for i in common if project(i) != "guava"})]:
        print(f"## {title}\n\n{head}")
        for m, _ in MODELS:
            print(row(m, ok[m], items))
        print()

    # Bộ đọc của benchmark lấy ba khối cuối khi tách theo dấu ####, nên câu trả lời A+ sai định dạng bị tính là trượt.
    doc = {m: {i for i in common if (recs[m][(i, "Acand")].get("passed") or {}).get("parse") is True} for m, _ in MODELS}
    print("## Chỉ các bài mà bộ đọc đọc được câu trả lời A+\n\n"
          "Mỗi model có một tập bài riêng, chọn theo đầu ra của chính nhánh A+, nên không so trực tiếp giữa các model.\n\n"
          + head.replace("| Model |", "| Model (số bài) |"))
    for m, _ in MODELS:
        print(row(f"{m} ({len(doc[m])})", ok[m], doc[m]))
    print("\n| Model | A+ không đọc được | C đạt trong số đó | Bài C thắng A+ | Trong đó A+ không đọc được |\n|---|---|---|---|---|")
    for m, _ in MODELS:
        kd, thang = common - doc[m], {i for i in common if ok[m][(i, "C")] and not ok[m][(i, "Acand")]}
        print(f"| {m} | {len(kd)}/{len(common)} | {sum(ok[m][(i, 'C')] for i in kd)} | {len(thang)} | {len(thang & kd)} |")
    print()

    print("## Độ nhạy: gpt-4o-mini sau khi chấm lại 7 lượt C\n\n" + head)
    print(row("gpt-4o-mini, chấm lại", {**ok["gpt-4o-mini"], **rescored}, common) + "\n")

    print("## So sánh giữa các model trên cùng nhánh (McNemar p, chưa hiệu chỉnh)\n\n| Cặp | A+ | C |\n|---|---|---|")
    for x, (m1, _) in enumerate(MODELS):
        for m2, _ in MODELS[x + 1:]:
            cells = []
            for arm in ("Acand", "C"):
                p = sum(ok[m2][(i, arm)] and not ok[m1][(i, arm)] for i in common)
                q = sum(ok[m1][(i, arm)] and not ok[m2][(i, arm)] for i in common)
                cells.append(f"+{p} / −{q}, p {pv(mcnemar_exact(p, q))}")
            print(f"| {m2} so với {m1} | {cells[0]} | {cells[1]} |")

    print(f"\n## Số bài qua từng tầng và Aligned Success ({len(common)} bài)\n\n"
          "| Model | Nhánh | Đọc được | Đúng cấu trúc | RM nhận ra | Build qua | Khớp developer (AS) |\n|---|---|---|---|---|---|---|")
    for m, _ in MODELS:
        for arm in ("Acand", "C"):
            rs = [recs[m][(i, arm)] for i in common]
            t = [sum((r.get("passed") or {}).get(k) is True for r in rs) for k in ("parse", "struct", "rm")]
            print(f"| {m} | {'A+' if arm == 'Acand' else 'C'} | {t[0]} | {t[1]} | {t[2]} | "
                  f"{sum(bool(official(r)) for r in rs)} | {sum(bool(official(r) and r.get('aligned')) for r in rs)} |")


if __name__ == "__main__":
    main()
