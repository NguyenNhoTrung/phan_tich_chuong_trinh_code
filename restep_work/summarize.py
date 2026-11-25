"""Tóm tắt kết quả ReStep thành một file Markdown dễ đọc.

    .venv-linux/bin/python restep_work/summarize.py [--since EPOCH] > restep_work/reports/SUMMARY.md

Đọc restep_work/runs/<run>/results.jsonl (bản ghi hợp lệ mới nhất cho mỗi (instance, nhánh, rep); bỏ bản ghi
lỗi hạ tầng / lỗi gọi API / skip). Metric chính: official = RefactoringMiner đúng loại ∧ build + test của benchmark.
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from restep_pilot import bench, stats  # noqa: E402

RUNS = ROOT / "restep_work" / "runs"
MOVE = ("Move Method", "Move And Rename Method")
ARM_ORDER = ["A", "Acand", "B", "C", "D", "Z", "CFL", "BoN"]
COMPARE = [("Acand", "C", "H1 engine (cùng thông tin)"), ("A", "Acand", "H2 thông tin ứng viên"),
           ("A", "B", "H3 quyết định hoàn hảo (chẩn đoán)"), ("CFL", "C", "H4 vs vòng phản hồi lỗi"),
           ("BoN", "C", "H4 vs best-of-N"), ("Z", "C", "H5 LLM vs heuristic 0-LLM"),
           ("D", "C", "chi phí quyết định của LLM (chẩn đoán)"), ("A", "C", "ReStep vs simple prompt")]


OVERLAY = {"full_original": [("full_original_Bfix", {"B"})]}  # B với prompt đã sửa 16/11 thay cho B cũ


def latest(run: str) -> dict:
    out = _latest_raw(run)
    for other, arms in OVERLAY.get(run, []):
        for k, r in _latest_raw(other).items():
            if k[1] in arms and not (r.get("infra_error") or r.get("error")):
                out[k] = r
    return out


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
        k = (r["iid"], r["arm"], r.get("rep", 0))
        bad = bool(r.get("infra_error") or r.get("error"))
        if k in out and bad and not (out[k].get("infra_error") or out[k].get("error")):
            continue
        out[k] = _realign(r)
    return out


_BY = None


def _realign(r: dict) -> dict:
    """Tính lại `aligned` từ đầu ra đã lưu, bản ghi trên đĩa giữ nguyên.
    Extract And Move: metric đã sửa 16/11 (đáp án lấy từ file lớp đích; bản cũ thiếu đáp án ở 99/142 bài).
    Inline Method: SiteMatch (24/11; trước đó chưa có metric, aligned luôn None -> AS = 0).
    Extract Method: v2 (24/11) so câu lệnh biến mất khỏi method gốc ở hai phía; v1 chỉ coi 88/441 lời giải của
    chính developer là khớp."""
    global _BY
    if r.get("type") not in ("Extract And Move Method", "Inline Method", "Extract Method") or not r.get("fields"):
        return r
    from restep_pilot import harness, metrics
    if _BY is None:
        _BY = {bench.iid(x): x for x in bench.load_bench()}
    x = _BY.get(r["iid"])
    if x is None:
        return r
    fd = r["fields"]
    kind = {"Inline Method": "inline", "Extract Method": "extract"}.get(r["type"], "extract_move")
    fl = harness.Fields(kind, target_file_path=fd.get("target_file_path"), moved_code=fd.get("moved_code"),
                        refactored_code=fd.get("refactored_code"), target_type=fd.get("target_type"),
                        extra_target_imports=fd.get("extra_target_imports") or [])
    al = metrics.alignment(x, fl)
    return {**r, "aligned": al.get("aligned"), "align": al}


def outcome(r, metric):
    if r is None or r.get("error") or r.get("skipped") or r.get("infra_error"):
        return None
    if metric == "official":
        return r.get("official") if r.get("official") is not None else (False if r.get("passed", {}).get("rm") is False
                                                                          or r.get("level_reached") in ("", "parse", "struct") else None)
    if metric == "aligned_success":
        o = outcome(r, "official")
        return None if o is None else (bool(o) and bool(r.get("aligned")))
    if metric == "rm":
        return bool(r.get("passed", {}).get("rm"))
    raise ValueError(metric)


def group_of(x):
    if x["type"] in MOVE:
        return f"{x['type']} ({'cùng file' if x['filePathBefore'] == x['filePathAfter'] else 'khác file'})"
    return x["type"]


def table(run: str, rep: int, metric: str, by: dict) -> list[str]:
    rs = {k: v for k, v in latest(run).items() if k[2] == rep}
    if not rs:
        return [f"_(chưa có dữ liệu cho {run} rep {rep})_"]
    arms = [a for a in ARM_ORDER if any(k[1] == a for k in rs)]
    groups = sorted({group_of(by[k[0]]) for k in rs})
    lines = ["| Nhóm | n | " + " | ".join(arms) + " |", "|---|---|" + "---|" * len(arms)]
    tot = collections.defaultdict(lambda: [0, 0])
    for g in groups + ["**TẤT CẢ**"]:
        ids = sorted({k[0] for k in rs if g == "**TẤT CẢ**" or group_of(by[k[0]]) == g})
        cells = []
        for a in arms:
            vals = [outcome(rs.get((i, a, rep)), metric) for i in ids]
            vals = [v for v in vals if v is not None]
            k, n = sum(vals), len(vals)
            cells.append(f"{k}/{n}" + (f" ({k / n:.0%})" if n else ""))
        lines.append(f"| {g} | {len(ids)} | " + " | ".join(cells) + " |")
    infra = collections.Counter(k[1] for k, r in rs.items() if r.get("infra_error"))
    err = collections.Counter(k[1] for k, r in rs.items() if r.get("error"))
    if infra or err:
        lines.append(f"\nBị loại: lỗi hạ tầng {dict(infra)}; lỗi gọi API/khác {dict(err)}")
    return lines


def paired(run: str, rep: int, metric: str, ids_filter=None) -> list[str]:
    rs = {k: v for k, v in latest(run).items() if k[2] == rep}
    lines = ["| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |", "|---|---|---|---|---|---|---|---|"]
    pv = {}
    rows = []
    for base, new, lab in COMPARE:
        pr = stats.Paired()
        ids = {k[0] for k in rs if k[1] in (base, new)}
        for i in ids:
            if ids_filter and not ids_filter(i):
                continue
            b, n = outcome(rs.get((i, base, rep)), metric), outcome(rs.get((i, new, rep)), metric)
            if b is None or n is None:
                continue
            pr.add(b, n)
        if pr.n == 0:
            continue
        s = pr.summary()
        pv[f"{base}>{new}"] = s["p_mcnemar"]
        rows.append((base, new, lab, s))
    holm = stats.holm(pv) if len(pv) > 1 else pv
    for base, new, lab, s in rows:
        lines.append(f"| {new} vs {base} | {lab} | {s['n']} | {s['base']} | {s['new']} | +{s['b(new+)']} / −{s['c(new-)']} "
                     f"| {s['delta']:+.3f} | {s['p_mcnemar']:.4f} (Holm {holm[f'{base}>{new}']:.4f}) |")
    return lines


def cost(since: float) -> str:
    pi, po = 0.15, 0.60
    usd = calls = 0
    for f in glob.glob(str(ROOT / "restep_work" / "llm_cache" / "*" / "*.json")):
        if os.path.getmtime(f) < since:
            continue
        r = json.load(open(f))
        if r.get("ts", 0) >= since:
            calls += 1
            usd += (r.get("prompt_tokens", 0) * pi + r.get("completion_tokens", 0) * po) / 1e6
    return f"{calls} lời gọi API thật, ≈ ${usd:.2f} (gpt-4o-mini, giá 0,15/0,60 USD mỗi 1M token)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", type=float, default=0.0, help="epoch: tính chi phí từ thời điểm này")
    a = ap.parse_args()
    by = {bench.iid(x): x for x in bench.load_bench()}
    out = [f"# ReStep: kết quả (tạo lúc {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())})", "",
           "Metric chính `official` = RefactoringMiner phát hiện đúng loại ∧ build + test của benchmark qua. "
           "`aligned_success` = official ∧ quyết định (file + lớp đích / đoạn extract) khớp developer.",
           "B và D dùng đáp án của developer: chỉ để chẩn đoán, không phải phương pháp.", ""]
    import json as _j
    base_ok = set()  # bài mà code gốc (trước refactor) build được ở bước build trước
    pre = {}
    for ln in open(ROOT / "restep_work" / "prewarm.jsonl"):
        r = _j.loads(ln)
        k = (r["project"], r["commit"], r["jdk"])
        if k not in pre or r["ok"]:
            pre[k] = r
    from restep_pilot import repo
    for i, x in by.items():
        c = repo.resolve_before_commit(x)
        if c and pre.get((x["projectName"], c, str(x["compileJDK"])), {}).get("ok"):
            base_ok.add(i)
    sections = [("full_original", 0, "Full 1.099, giao ước gốc (BẢNG CHÍNH, so với paper)"),
                ("full_extended", 0, "Full 431 Move, giao ước mở rộng (kiểu lồng / cùng file)"),
                ("gate1_DZ_original", 0, "431 Move, nhánh không LLM (D, Z), giao ước gốc"),
                ("gate1_DZ_extended", 0, "431 Move, nhánh không LLM (D, Z), giao ước mở rộng"),
                ("extract_v5", 0, "v5: 441 Extract Method, engine Extract (hoán đổi đủ A/Acand/C/D/Z)"),
                ("fair_noRM_original", 0, "v5: C và Z KHÔNG dùng RefactoringMiner trong vòng (431 Move, gốc)"),
                ("fair_noRM_extended", 0, "v5: C và Z KHÔNG dùng RefactoringMiner trong vòng (431 Move, mở rộng)"),
                ("fmt_original", 0, "v5: chạy formatter trước build, 88 bài từng trượt vì định dạng (gốc)"),
                ("fmt_extended", 0, "v5: chạy formatter trước build, 88 bài từng trượt vì định dạng (mở rộng)")]
    for run, rep, title in sections:
        if not latest(run):
            continue
        out += [f"## {title}  (`{run}`)", "", "### Tỷ lệ thành công (official)", ""]
        out += table(run, rep, "official", by) + [""]
        out += ["### So sánh ghép cặp (official)", ""] + paired(run, rep, "official") + [""]
        out += ["### Như trên, chỉ bài mà code gốc build được (loại nhiễu môi trường)", ""]
        out += paired(run, rep, "official", lambda i: i in base_ok) + [""]
        out += ["### Aligned Success", ""] + table(run, rep, "aligned_success", by) + [""]
        if run == "full_original":
            mv_other = lambda i: by[i]["type"] in MOVE and by[i]["filePathBefore"] != by[i]["filePathAfter"]  # noqa
            out += ["### Ghép cặp, riêng Move khác file", ""] + paired(run, rep, "official", mv_other) + [""]
            out += ["### Ghép cặp, BỎ guava (lệnh build của benchmark có -DskipTests)", ""]
            out += paired(run, rep, "official", lambda i: by[i]["projectName"] != "guava") + [""]
            out += ["### Ghép cặp, riêng guava", ""]
            out += paired(run, rep, "official", lambda i: by[i]["projectName"] == "guava") + [""]
    for rep in ([] if not any(k[2] in (1, 2) for k in latest("pilot_original")) else [1, 2]):
        out += [f"### rep {rep}", ""] + table("pilot_original", rep, "official", by) + [""]
        out += paired("pilot_original", rep, "official") + [""]
    out += [f"_Bài mà code gốc build được: {len(base_ok)}/1099._", ""]
    out += ["## Chi phí", "", cost(a.since), ""]
    out += ["## Tham chiếu: số đã công bố (GPT-4o-mini, 1.099)", "",
            "Simple prompt 438 · RAG 451 · Multi-agent 579 (chỉ 345 kiểm chứng được từ dữ liệu Zenodo; 8 repo thiếu) "
            "· Codex 151/200 (tập con riêng).", ""]
    print("\n".join(out))


if __name__ == "__main__":
    main()
