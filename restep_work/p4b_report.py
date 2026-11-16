"""Bảng P4b: mọi phương pháp × hai cổng (strict = build + test của benchmark; lenient = không test, tắt dần style).
Chạy: .venv-linux/bin/python restep_work/p4b_report.py > restep_work/reports/P4b_two_gates.md
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from restep_pilot import bench, config  # noqa: E402

W = config.WORK
TYPES = ["Extract Method", "Move Method", "Extract And Move Method", "Inline Method", "Move And Rename Method",
         "Move And Inline Method"]
N_BENCH = 1099


def load():
    res = {}  # (src, gate, iid) -> rec ; bản ghi sau thắng, bỏ INFRA nếu đã có bản không INFRA
    f = W / "runs" / "p4b" / "results.jsonl"
    for ln in (f.read_text().splitlines() if f.exists() else []):
        r = json.loads(ln)
        k = (r["src"], r["gate"], r["iid"])
        if r.get("infra") and k in res and not res[k].get("infra"):
            continue
        res[k] = r
    return res


def main():
    by = {bench.iid(x): x for x in bench.load_bench()}
    res = load()
    e1 = {}
    ef = W / "reports" / "E1_aligned_published.jsonl"
    for ln in (ef.read_text().splitlines() if ef.exists() else []):
        r = json.loads(ln)
        e1[(r["arm"], r["iid"])] = r["aligned"]
    ours = {}
    for ln in (W / "runs" / "full_original" / "results.jsonl").read_text().splitlines():
        r = json.loads(ln)
        if r.get("rep", 0) == 0 and not r.get("skipped") and not r.get("error") and not r.get("infra_error"):
            ours[(r["arm"], r["iid"])] = r

    rows = []  # mỗi dòng: src, iid, type, published, strict, lenient, aligned, unrec
    for arm in bench.PUBLISHED:
        for i, p in bench.load_published(arm).items():
            if i not in by:
                continue
            s, l_ = res.get((f"pub:{arm}", "strict", i)), res.get((f"pub:{arm}", "lenient", i))
            rows.append(dict(src=f"pub:{arm}", iid=i, type=by[i]["type"], published=bool(p["success"]),
                             strict=None if not s or s.get("infra") else s.get("official"),
                             lenient=None if not l_ or l_.get("infra") else l_.get("official"),
                             unrec=bool((s or l_ or {}).get("unrecoverable")), aligned=e1.get((arm, i))))
    for (a, i), r in ours.items():
        l_ = res.get((f"our:{a}", "lenient", i))
        rows.append(dict(src=f"our:{a}", iid=i, type=r["type"], published=None, strict=r.get("official"),
                         lenient=None if not l_ or l_.get("infra") else l_.get("official"), unrec=False,
                         aligned=r.get("aligned")))

    agg = collections.defaultdict(collections.Counter)
    for r in rows:
        for key in (r["src"], (r["src"], r["type"])):
            c = agg[key]
            c["n"] += 1
            c["pub"] += bool(r["published"])
            c["unrec"] += r["unrec"]
            for g in ("strict", "lenient"):
                c[f"{g}_done"] += r[g] is not None
                c[g] += bool(r[g])
                c[f"{g}_AS"] += bool(r[g]) and bool(r["aligned"])
    srcs = [s for s in [f"pub:{a}" for a in bench.PUBLISHED] + [f"our:{a}" for a in
            ["A", "Acand", "B", "C", "CFL", "Z", "D"]] if s in agg]
    out = ["# P4b: mọi phương pháp chấm bằng cùng một harness, hai cổng", "",
           "- **strict**: `compileCommand` của benchmark (build + chạy test; riêng guava lệnh benchmark đã có "
           "`-DskipTests`).",
           "- **lenient**: không chạy test, đỏ thì thử lại với style check tắt (Gradle: đúng chuỗi lệnh "
           "`compile_experiment.py:40` của paper; Maven: `-DskipTests`, rồi tắt checkstyle/spotless/enforcer/pmd).",
           "- Cả hai cổng đều cần RefactoringMiner phát hiện đúng loại. Số tính trên 1.099 instance (bài không có "
           "đầu ra = thất bại, như paper).",
           "- `published`: cờ thành công trong file kết quả Zenodo. `không dựng lại được`: đầu ra agent lưu không đủ "
           "để ghép (thiếu mã method trong log, file bị lược `// ...`, thiếu package), tính là thất bại ở cả hai cổng.",
           "- AS = thành công ∧ quyết định khớp developer (Inline chưa có metric nên AS = 0).", "",
           "| Phương pháp | có đầu ra | published | không dựng lại được | **strict** | lenient | AS strict | "
           "AS lenient | chưa chấm (strict/lenient) |",
           "|---|---|---|---|---|---|---|---|---|"]
    for s in srcs:
        c = agg[s]
        pub = str(c["pub"]) if s.startswith("pub") else "-"
        out.append(f"| {s} | {c['n']} | {pub} | {c['unrec']} | **{c['strict']}** ({c['strict'] / N_BENCH:.1%}) | "
                   f"{c['lenient']} ({c['lenient'] / N_BENCH:.1%}) | {c['strict_AS']} | {c['lenient_AS']} | "
                   f"{c['n'] - c['strict_done']}/{c['n'] - c['lenient_done']} |")
    out += ["", "## Theo loại refactoring (strict / lenient / published)", "",
            "| Phương pháp | " + " | ".join(TYPES) + " |", "|---|" + "---|" * len(TYPES)]
    for s in srcs:
        cells = []
        for t in TYPES:
            c = agg.get((s, t))
            cells.append(f"{c['strict']} / {c['lenient']} / {c['pub'] if s.startswith('pub') else '-'}" if c
                         else "-")
        out.append(f"| {s} | " + " | ".join(cells) + " |")
    # Đầu ra đã công bố "success": còn giữ được bao nhiêu
    out += ["", "## Bài paper ghi 'success': qua cổng nào", "",
            "| Phương pháp | published success | qua strict | qua lenient | không dựng lại được |",
            "|---|---|---|---|---|"]
    for s in [x for x in srcs if x.startswith("pub")]:
        rs = [r for r in rows if r["src"] == s and r["published"]]
        out.append(f"| {s} | {len(rs)} | {sum(bool(r['strict']) for r in rs)} | "
                   f"{sum(bool(r['lenient']) for r in rs)} | {sum(r['unrec'] for r in rs)} |")
    print("\n".join(out))
    (W / "reports" / "P4b_rows.jsonl").write_text("\n".join(json.dumps(r) for r in rows))


if __name__ == "__main__":
    main()
