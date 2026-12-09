"""Sinh MỌI bảng số liệu của bài báo từ dữ liệu từng bài, rồi đối chiếu với bài báo.

    python -I restep_work/make_tables.py                       # ghi restep_work/reports/TABLES.md, in báo cáo đối chiếu
    python -I restep_work/make_tables.py --strict              # mã thoát 1 nếu có ô trong bài không khớp số sinh ra
    python -I restep_work/make_tables.py --paper <file.md> --out <file.md> --boot 5000

Script này chỉ ĐIỀU PHỐI, không tự định nghĩa lại cách đếm:
  * bản ghi hợp lệ mới nhất, nhánh B lấy từ full_original_Bfix, tính lại `aligned`, official / AS
        -> summarize.latest / summarize.outcome (cùng nguồn với final/SUMMARY.md)
  * McNemar, Holm, Wilson                    -> restep_pilot.stats
  * CI theo cụm dự án (Bảng 11b)              -> cluster_bootstrap.run_plan (cùng seed, cùng thứ tự)
  * ngân sách k và chạy lại hạ tầng (9.11)    -> budget_ablation.load / at_k / infra_table
  * đổi model (Bảng 13)                       -> kb7_table.summary_table (số tổng hợp trong kb7_results.json)

Cần cùng môi trường với summarize.py (RUNBOOK mục 0): venv có scipy và gói dữ liệu SWE-Refactor
(`SWEREF_PAPER` trỏ tới thư mục chứa pure_refactoring_data.json). Thiếu gói dữ liệu thì script dừng, không đoán:
nhóm Move cùng file / khác file và AS của Extract / Inline / Extract And Move đều cần đáp án của developer.

Bảng mà dữ liệu từng bài chưa có trong restep_work/runs/ được in là "THIẾU DỮ LIỆU" kèm tên lượt chạy cần khôi phục
(xem final/DATA_AVAILABILITY.md). Không có số nào của bài báo được chép tay vào đây.

Đối chiếu: mỗi bảng sinh ra mang dấu (tiêu đề bảng trong bài, thứ tự bảng sau tiêu đề). Với từng hàng (khớp theo nhãn
ở cột đầu) và từng ô, mọi số xuất hiện trong ô của BÀI phải có mặt trong ô SINH RA. Cột p-value và các cụm "p = …"
không đối chiếu (cách làm tròn trong bài không thống nhất); số p vẫn được in ra trong TABLES.md.
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import io
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import summarize  # noqa: E402
from restep_pilot import bench, config, stats  # noqa: E402

MOVE = summarize.MOVE
TYPE_COLS = [("Extract", "Extract Method"), ("Move", "Move Method"), ("Extract & Move", "Extract And Move Method"),
             ("Inline", "Inline Method"), ("Move & Rename", "Move And Rename Method")]
PAPER = ROOT / "final" / "PAPER_ReStep_final.md"
OUT = HERE / "reports" / "TABLES.md"


# --------------------------------------------------------------------------- định dạng số kiểu bài báo

def n_(k: int) -> str:
    """1099 -> '1.099'."""
    return f"{k:,}".replace(",", ".")


def f_(x: float, nd: int = 1, sign: bool = False) -> str:
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s.replace(".", ",").replace("-", "−")


def pct(k: int, n: int, nd: int = 1) -> str:
    return f_(100 * k / n, nd) if n else "–"


def fmt_p(p: float) -> str:
    """2 chữ số có nghĩa, dấu phẩy thập phân; dưới 1e-4 ghi '< 1e-4'."""
    if p < 1e-4:
        return "< 1e-4"
    s = f"{p:.2g}"
    if "e" in s:
        s = f"{float(s):.8f}".rstrip("0")
    return s.replace(".", ",")


def p_eq(p: float) -> str:
    """'p = 0,013' hoặc 'p < 1e-4'."""
    s = fmt_p(p)
    return f"p {s}" if s.startswith("<") else f"p = {s}"


def wl(s: dict) -> str:
    return f"+{s['b(new+)']} / −{s['c(new-)']}"


# --------------------------------------------------------------------------- dữ liệu

class Data:
    def __init__(self):
        try:
            self.by = {bench.iid(x): x for x in bench.load_bench()}
        except FileNotFoundError:
            sys.exit(f"Không thấy gói dữ liệu SWE-Refactor ở {config.BENCH_JSON}.\n"
                     "Đặt SWEREF_PAPER (trong .env) trỏ tới thư mục SWE-Refactor_paper rồi chạy lại (RUNBOOK mục 0).")
        self._cache: dict = {}

    def recs(self, run: str, rep: int = 0) -> dict:
        """{(iid, arm): bản ghi} của một rep; dùng summarize.latest (overlay B, tính lại aligned)."""
        if run not in self._cache:
            self._cache[run] = summarize.latest(run)
        return {(k[0], k[1]): v for k, v in self._cache[run].items() if k[2] == rep}

    def has(self, run: str) -> bool:
        return (summarize.RUNS / run / "results.jsonl").exists()

    # nhóm theo đáp án của developer
    def is_move(self, i):
        return self.by[i]["type"] in MOVE

    def same_file(self, i):
        x = self.by[i]
        return x["filePathBefore"] == x["filePathAfter"]

    def project(self, i):
        return self.by[i]["projectName"]


def count(rs: dict, arm: str, metric: str = "official", keep=lambda i: True) -> tuple[int, int]:
    """(số thành công, số bài có kết quả xác định) của một nhánh."""
    vals = [summarize.outcome(r, metric) for (i, a), r in rs.items() if a == arm and keep(i)]
    vals = [v for v in vals if v is not None]
    return sum(vals), len(vals)


def pair(rs: dict, base: str, new: str, keep=lambda i: True, metric: str = "official") -> dict | None:
    """Giống summarize.paired cho một so sánh."""
    pr = stats.Paired()
    for i in {k[0] for k in rs if k[1] in (base, new)}:
        if not keep(i):
            continue
        b, n = summarize.outcome(rs.get((i, base)), metric), summarize.outcome(rs.get((i, new)), metric)
        if b is None or n is None:
            continue
        pr.add(b, n)
    return pr.summary() if pr.n else None


def table(title, marker, rows, source, idx=1, kc=1, note=""):
    return {"title": title, "marker": marker, "idx": idx, "kc": kc, "rows": rows, "source": source, "note": note}


def missing(title, runs, why=""):
    return {"title": title, "missing": runs, "note": why}


# --------------------------------------------------------------------------- từng bảng

def t0_p1(d: Data):
    """Bảng 0: lời giải developer qua cổng (P1), từ p1_full3. Bản ghi sau cùng của mỗi bài thắng (như cli.cmd_p1)."""
    f = HERE / "p1_full3" / "results.jsonl"
    if not f.exists():
        return [missing("Bảng 0. Lời giải của developer qua cổng", ["p1_full3/results.jsonl"])], {}
    import json
    rows = {}
    for ln in f.read_text().splitlines():
        r = json.loads(ln)
        rows[r["iid"]] = r
    dev = {i: r.get("dev_official") for i, r in rows.items()
           if not (r.get("skipped") or r.get("error")) and r.get("dev_official") is not None}

    def grp(i):
        t = d.by[i]["type"]
        if t == "Move Method":
            return "Move Method, cùng file" if d.same_file(i) else "Move Method, khác file"
        return t
    order = ["Extract Method", "Move Method, cùng file", "Move Method, khác file", "Extract And Move Method",
             "Inline Method", "Move And Rename Method", "Move And Inline Method"]
    out = [["Nhóm", "n", "Developer qua", "%"]]
    for g in order:
        v = [ok for i, ok in dev.items() if grp(i) == g]
        out.append([g, str(len(v)), str(sum(v)), f"{pct(sum(v), len(v), 0)}%"])
    k, n = sum(dev.values()), len(dev)
    lo, hi = stats.wilson(k, n)
    out.append(["**Tổng**", n_(n), str(k), f"{pct(k, n)}% (Wilson 95%: {f_(100 * lo)}–{f_(100 * hi)}%)"])
    return [table("Bảng 0. Lời giải của developer qua cổng, theo loại", "**Bảng 0.**", out,
                  "p1_full3/results.jsonl (dev_official)")], dev


def t1_swap(d: Data):
    """Bảng 1 và bảng đại lượng: Move có đủ 6 nhánh."""
    arms = ["A", "Acand", "B", "C", "D", "Z"]
    S, P = {}, {}
    for run, lab in (("full_original", "gốc"), ("full_extended", "mở rộng")):
        rs = d.recs(run)
        # Bài tính S(·) của mỗi nhánh trên các bài Move có kết quả xác định ở CHÍNH nhánh đó (n 428–431 tùy nhánh),
        # không phải trên giao của 6 nhánh. Số bài có đủ 6 nhánh chỉ dùng cho tiêu đề bảng.
        ids = [i for i in {k[0] for k in rs} if d.is_move(i)
               and all(summarize.outcome(rs.get((i, a)), "official") is not None for a in arms)]
        S[lab] = {}
        for a in arms:
            k, n = count(rs, a, keep=d.is_move)
            S[lab][a] = k / n
        S[lab]["n"] = len(ids)
        # Đại lượng hiệu = Δ của so sánh ghép cặp trên bài Move (như summarize.paired / SUMMARY.md)
        P[lab] = {(b, n): pair(rs, b, n, d.is_move) for b, n in
                  [("A", "Acand"), ("Acand", "C"), ("A", "B"), ("C", "D"), ("Z", "C")]}
    head = ["", "A: LLM–LLM", "Acand", "B: Dev–LLM", "**C: LLM–Engine**", "D: Dev–Engine", "Z: Heuristic–Engine"]
    rows = [head] + [[f"S(·), giao ước {lab}"] + [f_(S[lab][a], 3) for a in arms] for lab in ("gốc", "mở rộng")]
    t1 = table(f"Bảng 1. Tỷ lệ thành công trên {S['gốc']['n']} bài Move có đủ các nhánh "
               f"({S['mở rộng']['n']} với giao ước mở rộng)", "**Bảng 1.**", rows,
               "full_original, full_extended (rep 0)")

    G = ("gốc", "mở rộng")

    def dp(base, new):
        return [f_(P[x][(base, new)]["delta"], 3, True) for x in G]
    q = [["Đại lượng", "Gốc", "Mở rộng", "Diễn giải"],
         ["Lợi ích thông tin ứng viên, S(Acand) − S(A)"] + dp("A", "Acand") + [""],
         ["Lợi ích engine khi cùng thông tin, S(C) − S(Acand)"] + dp("Acand", "C") + [""],
         ["Lợi ích quyết định hoàn hảo khi LLM tự viết mã, S(B) − S(A)"] + dp("A", "B") + [""],
         ["Lỗi thực thi thuần của LLM, 1 − S(B)"] + [f_(1 - S[x]["B"], 3) for x in G] + [""],
         ["Chi phí quyết định của LLM, S(D) − S(C)"] + dp("C", "D") + [""],
         ["Giá trị LLM so với heuristic, S(C) − S(Z)"]
         + [f"{f_(P[x][('Z', 'C')]['delta'], 3, True)} ({p_eq(P[x][('Z', 'C')]['p_mcnemar'])})" for x in G] + [""]]
    t1q = table("Bảng 1 (tiếp). Các đại lượng của thí nghiệm hoán đổi", "**Bảng 1.**", q,
                "Δ của so sánh ghép cặp trên bài Move (McNemar), riêng 1 − S(B) lấy từ Bảng 1", idx=2)
    return [t1, t1q]


ARM_ROWS_2 = [("A: simple prompt (tái lập)", "A"), ("Acand (chỉ Move)", "Acand"), ("CFL (phản hồi lỗi)", "CFL"),
              ("BoN (≤ 3 mẫu)", "BoN"), ("Z (0-LLM, chỉ Move)", "Z"), ("**C: ReStep**", "C"),
              ("*B: Dev–LLM (chẩn đoán)*", "B"), ("*D: Dev–Engine (chẩn đoán, chỉ Move)*", "D")]


def t2_full(d: Data):
    rs = d.recs("full_original")
    rows = [["Phương pháp", "Thành công", "%", *(c for c, _ in TYPE_COLS), "AS"]]
    for lab, arm in ARM_ROWS_2:
        k, n = count(rs, arm)
        move_only = count(rs, arm, keep=lambda i: not d.is_move(i))[1] == 0
        cells = ["–", "–"] if move_only else [str(k), pct(k, n)]
        for _, t in TYPE_COLS:
            kt, nt = count(rs, arm, keep=lambda i, t=t: d.by[i]["type"] == t)
            cells.append("–" if nt == 0 else str(kt))
        cells.append(str(count(rs, arm, "aligned_success")[0]))
        rows.append([lab] + cells)
    return [table("Bảng 2. Kết quả trên 1.099 bài, cổng strict", "**Bảng 2.**", rows, "full_original (rep 0)")]


def t3_paired(d: Data):
    rs = d.recs("full_original")
    reg = [("C vs A", "A", "C"), ("C vs CFL", "CFL", "C"), ("C vs BoN", "BoN", "C"), ("C vs Acand (Move)", "Acand", "C"),
           ("Acand vs A (Move)", "A", "Acand"), ("C vs Z (Move)", "Z", "C")]
    extra = [("BoN vs A (ngoài đăng ký)", "A", "BoN"), ("CFL vs A (ngoài đăng ký)", "A", "CFL")]
    # Holm trên đúng 8 so sánh đã đăng ký (summarize.COMPARE), như SUMMARY.md
    pv = {}
    for base, new, _ in summarize.COMPARE:
        s = pair(rs, base, new)
        if s:
            pv[f"{base}>{new}"] = s["p_mcnemar"]
    holm = stats.holm(pv)
    rows = [["So sánh", "n", "Thắng / thua", "Δ (điểm %)", "p (Holm)"]]
    for lab, base, new in reg + extra:
        s = pair(rs, base, new)
        p = holm.get(f"{base}>{new}", s["p_mcnemar"])
        rows.append([lab, n_(s["n"]), wl(s), f_(100 * s["delta"], 1, True), fmt_p(p)])
    return [table("Bảng 3. So sánh ghép cặp (McNemar chính xác, Holm trên 8 so sánh đã đăng ký)", "**Bảng 3.**",
                  rows, "full_original (rep 0); hai dòng cuối ngoài đăng ký, p chưa hiệu chỉnh")]


def t4_groups(d: Data):
    rs = d.recs("full_original")
    ids = {k[0] for k in rs}
    groups = [("Không phải Move", lambda i: not d.is_move(i)),
              ("Move cùng file", lambda i: d.is_move(i) and d.same_file(i)),
              ("Move khác file", lambda i: d.is_move(i) and not d.same_file(i))]
    rows = [["Nhánh"] + [f"{g} ({sum(1 for i in ids if f(i))})" for g, f in groups]]
    for lab, arm in [("A", "A"), ("CFL", "CFL"), ("BoN", "BoN"), ("Acand", "Acand"), ("Z", "Z"), ("**C**", "C"),
                     ("D", "D"), ("B", "B")]:
        cells = []
        for _, f in groups:
            k, n = count(rs, arm, keep=f)
            cells.append("–" if n == 0 else f"{k} (AS {count(rs, arm, 'aligned_success', f)[0]})")
        rows.append([lab] + cells)
    return [table("Bảng 4. Tách theo vị trí đích của developer (giao ước gốc)", "**Bảng 4.**", rows,
                  "full_original (rep 0)")]


def t5_as(d: Data):
    rs = d.recs("full_original")
    rows = [["Phương pháp", "Thành công", "AS", "AS / thành công"]]
    for lab, arm in [("A: simple prompt (tái lập)", "A"), ("CFL", "CFL"), ("BoN", "BoN"), ("**C: ReStep**", "C"),
                     ("*B: Dev–LLM (chẩn đoán)*", "B")]:
        k = count(rs, arm)[0]
        a = count(rs, arm, "aligned_success")[0]
        rows.append([lab, str(k), str(a), f"{pct(a, k)}%"])
    return [table("Bảng 5. AS trên 1.099 bài, cổng strict", "**Bảng 5.**", rows, "full_original (rep 0)")]


def t6_contract(d: Data):
    o, e = d.recs("full_original"), d.recs("full_extended")
    mv = d.is_move
    rows = [["Nhánh", "Gốc: thành công", "Gốc: AS", "Mở rộng: thành công", "Mở rộng: AS"]]
    for lab, arm in [("D: Dev–Engine", "D"), ("Z: Heuristic–Engine", "Z"), ("**C: ReStep**", "C"),
                     ("Acand: LLM có ứng viên, tự viết mã", "Acand"), ("B: Dev–LLM", "B"), ("CFL", "CFL"),
                     ("A: simple prompt", "A")]:
        ko, no = count(o, arm, keep=mv)
        ke, ne = count(e, arm, keep=mv)
        rows.append([lab, f"{ko} ({pct(ko, no)}%)", str(count(o, arm, "aligned_success", mv)[0]),
                     f"{ke} ({pct(ke, ne)}%)", str(count(e, arm, "aligned_success", mv)[0])])
    t6 = table("Bảng 6. 431 bài Move, giao ước gốc so với giao ước mở rộng", "**Bảng 6.**", rows,
               "full_original, full_extended (rep 0), chỉ bài Move")
    cost = [["Nhánh", "Lời gọi LLM / instance", "Thành công", "Lời gọi / thành công"]]
    for lab, arm in [("A", "A"), ("CFL", "CFL"), ("BoN", "BoN"), ("**C**", "C")]:
        valid = [r for (i, a), r in o.items() if a == arm and summarize.outcome(r, "official") is not None]
        calls = sum(r.get("llm_calls") or 0 for r in valid)
        k = count(o, arm)[0]
        cost.append([lab, f_(calls / len(valid), 2), str(k), f_(calls / k, 1)])
    zd = [r for (i, a), r in o.items() if a in ("Z", "D") and summarize.outcome(r, "official") is not None]
    cost.append(["Z, D", str(sum(r.get("llm_calls") or 0 for r in zd)), "–", "0"])
    tc = table("Chi phí: lời gọi LLM mỗi bài (Full 1.099)", "**Bảng 6.**", cost, "full_original, trường llm_calls",
               idx=2)
    return [t6, tc]


def t9_t10_pilot(d: Data):
    if not d.has("pilot_original"):
        return [missing("Bảng 9, 10 (pilot 3 lần)", ["runs/pilot_original"])]
    reps = [d.recs("pilot_original", r) for r in (0, 1, 2)]
    rows = [["Nhánh", "Gốc, 200 bài", "Mở rộng, 85 bài Move", "AS mở rộng (số bài)"]]
    for lab, arm in [("A", "A"), ("Acand (Move)", "Acand"), ("B", "B"), ("CFL", "CFL"), ("BoN", "BoN"),
                     ("**C: ReStep**", "C"), ("Z (0-LLM)", "Z"), ("D (chẩn đoán)", "D")]:
        kn = [count(rs, arm) for rs in reps]
        rates = [100 * k / n for k, n in kn if n]
        n = max(n for _, n in kn)
        cell = f"{f_(sum(rates) / len(rates))}% ({f_(min(rates))}–{f_(max(rates))}) trên {n} bài"
        rows.append([lab, cell, None, None])
    t9 = table("Bảng 9. Tỷ lệ thành công chính thức, trung bình (min–max) qua 3 lần chạy (cột giao ước gốc)",
               "**Bảng 9.**", rows, "pilot_original rep 0–2",
               note="Cột mở rộng cần runs/pilot_extended (chưa có trong repo, xem DATA_AVAILABILITY.md).")
    rows = [["So sánh", "Gốc, official", "Mở rộng, official", "Mở rộng, AS"]]
    for lab, other in [("C > A", "A"), ("C > CFL", "CFL"), ("C > BoN", "BoN"), ("C > Acand", "Acand")]:
        ss = [pair(rs, other, "C") for rs in reps]
        sig = sum(1 for s in ss if s and s["p_mcnemar"] < 0.05 and s["delta"] > 0)
        rows.append([lab, f"{sig}/3 (p ≤ {fmt_p(max(s['p_mcnemar'] for s in ss))})", None, None])
    ss = [pair(rs, "Z", "C") for rs in reps]
    z = sum(1 for s in ss if s["p_mcnemar"] < 0.05 and s["delta"] < 0)
    c = sum(1 for s in ss if s["p_mcnemar"] < 0.05 and s["delta"] > 0)
    same = " (cả 3 lần cùng chiều Z > C)" if all(s["delta"] < 0 for s in ss) else \
        " (cả 3 lần cùng chiều C > Z)" if all(s["delta"] > 0 for s in ss) else ""
    rows.append(["C vs Z", (f"Z hơn {z}/3" if z >= c else f"C hơn {c}/3") + same, None, None])
    t10 = table("Bảng 10. Số lần (trên 3) so sánh ghép cặp có p < 0,05 (cột giao ước gốc)", "**Bảng 10.**", rows,
                "pilot_original rep 0–2", note="Cột mở rộng cần runs/pilot_extended.")
    return [t9, t10]


def t11_guava(d: Data):
    rs = d.recs("full_original")
    ids = {k[0] for k in rs}
    g = lambda i: d.project(i) == "guava"  # noqa: E731
    ng = lambda i: d.project(i) != "guava"  # noqa: E731
    arms = [("A", "A"), ("C (ReStep)", "C"), ("CFL", "CFL"), ("BoN", "BoN")]
    rows = [[""] + [a for a, _ in arms]]
    for lab, f in [(f"guava ({sum(map(g, ids))})", g), (f"Không guava ({sum(map(ng, ids))})", ng),
                   ("Toàn bộ", lambda i: True)]:
        rows.append([lab] + [str(count(rs, arm, keep=f)[0]) for _, arm in arms])
    t11 = table("Bảng 11. Giao ước gốc, tách guava và phần còn lại", "**Bảng 11.**", rows, "full_original (rep 0)")
    rows = [["So sánh ghép cặp", "guava", "Không guava"]]
    for lab, base, new in [("C vs A", "A", "C"), ("C vs CFL", "CFL", "C"), ("C vs BoN", "BoN", "C"),
                           ("BoN vs A", "A", "BoN")]:
        cells = []
        for f in (g, ng):
            s = pair(rs, base, new, f)
            cells.append(f"{wl(s)} (Δ {f_(100 * s['delta'], 1, True)}, {p_eq(s['p_mcnemar'])}, n = {n_(s['n'])})")
        rows.append([lab] + cells)
    t11p = table("Bảng 11 (tiếp). So sánh ghép cặp tách guava", "**Bảng 11.**", rows, "full_original (rep 0)", idx=2)
    return [t11, t11p]


def t11b_cluster(boot: int):
    import cluster_bootstrap as cb
    paper_label = {
        "C − A, toàn tập (ReStep vs simple prompt)": "C − A, toàn tập",
        "C − CFL, toàn tập": "C − CFL, toàn tập", "C − BoN, toàn tập": "C − BoN, toàn tập",
        "C − A, bỏ guava": "C − A, bỏ guava", "C − CFL, bỏ guava": "C − CFL, bỏ guava",
        "BoN − C, bỏ guava": "BoN − C, bỏ guava",
        "C − Acand, Move (Δexec, giao ước gốc)": "C − Acand, Move (Δexec, gốc)",
        "Acand − A, Move (hiệu của danh sách ứng viên)": "Acand − A, Move",
        "C − Z, Move (LLM vs heuristic)": "C − Z, Move (gốc)",
        "C − Acand, Move bỏ guava": None,  # không có trong Bảng 11b (số này dùng ở Bảng 7); vẫn phải chạy để giữ thứ tự rng
        "B − A, Extract (quyết định hoàn hảo)": "B − A, Extract",
        "C − Acand, Move, giao ước mở rộng": "C − Acand, Move (mở rộng)",
        "C − Z, Move, giao ước mở rộng": "C − Z, Move (mở rộng)"}
    rows = [["So sánh", "Δ (điểm %)", "p McNemar", "CI 95% theo cụm", "Số dự án: tăng / giảm", "Còn đứng?"]]
    for lab, s in cb.run_plan(boot):
        if paper_label.get(lab, lab) is None:
            continue
        if s is None:
            rows.append([paper_label.get(lab, lab), "THIẾU DỮ LIỆU", None, None, None, None])
            continue
        stands = "Có" if (s["lo"] > 0 or s["hi"] < 0) else "**Không**"
        rows.append([paper_label.get(lab, lab), f_(100 * s["delta"], 1, True), f"{s['p']:.0e}",
                     f"[{f_(100 * s['lo'], 1, True)}; {f_(100 * s['hi'], 1, True)}]",
                     f"{s['fav_new']} / {s['fav_base']} (trên {s['n_proj']})", stands])
    return [table("Bảng 11b. Khoảng tin cậy 95% theo cụm dự án", "**Bảng 11b.**", rows,
                  f"cluster_bootstrap.run_plan(boot={boot}, seed=20261208)")]


def t12_devpass(d: Data, dev: dict):
    if not dev:
        return [missing("Bảng 12", ["p1_full3/results.jsonl"])]
    rs = d.recs("full_original")
    ok = {i for i, v in dev.items() if v}
    arms = [("A", "A"), ("B (chẩn đoán)", "B"), ("C", "C"), ("CFL", "CFL"), ("BoN", "BoN")]
    rows = [[""] + [a for a, _ in arms]]
    ver = {i for i in ok if d.project(i) != "guava"}
    for lab, s in [(f"Developer qua cổng ({len(ok)})", ok), (f"Tập kiểm chứng được ({len(ver)})", ver)]:
        rows.append([lab] + [str(count(rs, arm, keep=lambda i, s=s: i in s)[0]) for _, arm in arms])
    return [table("Bảng 12. Giới hạn trên các bài mà lời giải developer qua cổng", "**Bảng 12.**", rows,
                  "full_original (rep 0) ∩ p1_full3 dev_official")]


def t911_budget(d: Data):
    import budget_ablation as ba
    loaded: dict = {}

    def at(run, arm, k, keep):
        if run not in loaded:
            loaded[run] = ba.load(run)[0]
        last = loaded[run]
        return {r["iid"]: ba.at_k(r, k) for (i, a, rep), r in last.items()
                if a == arm and rep == 0 and ba.usable(r) and keep(r)}
    mv = lambda r: r["type"] in MOVE  # noqa: E731
    al = lambda r: True  # noqa: E731
    rows = [["Nhánh", "Tập", "n", "k = 1", "k = 2", "k = 3"]]
    for arm, lab, keep in [("C", "431 Move", mv), ("Z", "431 Move", mv), ("CFL", "431 Move", mv),
                           ("C", "1.099 bài", al), ("CFL", "1.099 bài", al)]:
        cells = []
        for k in (1, 2, 3):
            v = list(at("full_original", arm, k, keep).values())
            lo, unk = sum(1 for x in v if x), sum(1 for x in v if x is None)
            cells.append(str(lo) if not unk else f"{lo} đến {lo + unk}")
        rows.append([arm, lab, n_(len(v))] + cells)
    ta = table("Bảng 9.11a. Số bài thành công chính thức theo ngân sách k, giao ước gốc", "Bảng 9.11a.", rows,
               "budget_ablation.at_k trên full_original", kc=2)

    def cmp(run_c, run_o, other, k, keep):
        a, b = at(run_c, "C", k, keep), at(run_o, other, k, keep)
        ids = [i for i in a if i in b and a[i] is not None]
        plus = sum(1 for i in ids if a[i] and not b[i])
        minus = sum(1 for i in ids if b[i] and not a[i])
        return f"+{plus} / −{minus} (n = {n_(len(ids))}, {p_eq(stats.mcnemar_exact(plus, minus))})"
    zx = "gate1_DZ_extended" if d.has("gate1_DZ_extended") else "full_extended"
    rows = [["k", "C vs CFL, 1.099 bài", "C vs Z, Move, giao ước gốc", "C vs Z, Move, giao ước mở rộng"]]
    for k in (1, 2, 3):
        rows.append([str(k), cmp("full_original", "full_original", "CFL", k, al),
                     cmp("full_original", "full_original", "Z", k, mv), cmp("full_extended", zx, "Z", k, mv)])
    tb = table("Bảng 9.11b. So sánh ghép cặp ở từng k (thắng / thua của C)", "Bảng 9.11b.", rows,
               f"budget_ablation.at_k; Z mở rộng từ {zx}",
               note="Chưa có BoN: log lượt BoN trên Full không có trong repo (xem bài, mục 9.11).")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ba.infra_table("full_original")
    raw = {"title": "Chạy lại hạ tầng (full_original)", "raw": buf.getvalue().strip(),
           "source": "budget_ablation.infra_table", "note": "Không đối chiếu tự động (nhãn hàng khác bài)."}
    return [ta, tb, raw]


def t13_models():
    import kb7_table
    from restep_pilot import models
    lines = kb7_table.summary_table([models.BASELINE_MODEL, *models.KB7_MODELS])
    return [{"title": "Bảng 13. Số bài đạt theo model (KB11)", "raw": "\n".join(lines),
             "source": "kb7_table.summary_table ← restep_work/kb7_results.json",
             "note": "Số tổng hợp (thấp–cao), KHÔNG sinh lại từ dữ liệu từng bài: per-instance runs/kb7_* chưa có trong "
                     "repo (xem DATA_AVAILABILITY.md). Không đối chiếu tự động."}]


def gaps():
    return [missing("Bảng hoán đổi trên Extract Method (Z, D vs A, B, BoN; mục 9.1)", ["runs/extract_v5"]),
            missing("Bảng không có RefactoringMiner trong vòng (mục 9.10, bảng thứ 2 sau Bảng 12)",
                    ["runs/fair_noRM_original", "runs/fair_noRM_extended"]),
            missing("Formatter trước build (mục 9.10)", ["runs/fmt_original", "runs/fmt_extended"]),
            missing("Cột giao ước mở rộng của Bảng 9 và Bảng 10", ["runs/pilot_extended"])]


# --------------------------------------------------------------------------- đối chiếu với bài báo

NUM = re.compile(r"[+\-−]?\d+(?:\.\d{3})*(?:,\d+)?")
PSTRIP = re.compile(r"p\s*(?:<|=|≤|>|≥)\s*[0-9eE.,\-−+]+|[<≤]\s*1e-?\d+|\d+(?:[.,]\d+)?e[-−]?\d+")


def nums(s: str) -> set[str]:
    s = PSTRIP.sub(" ", s.replace("*", ""))
    return {t.replace("−", "-").lstrip("+") for t in NUM.findall(s)}


def norm(s: str, paren: bool = True) -> str:
    s = s.replace("*", "")
    if not paren:
        s = re.sub(r"\([^)]*\)", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def paper_table(lines: list[str], marker: str, idx: int) -> list[list[str]] | None:
    start = next((j for j, ln in enumerate(lines) if marker in ln), None)
    if start is None:
        return None
    tables, cur = [], []
    for ln in lines[start + 1:]:
        if re.match(r"^\s*(\*\*)?Bảng \d", ln):  # tới tiêu đề bảng kế tiếp thì dừng
            break
        if ln.lstrip().startswith("|"):
            if not re.match(r"^\s*\|[\s|:-]+\|\s*$", ln):
                cur.append([c.strip() for c in ln.strip().strip("|").split("|")])
        elif cur:
            tables.append(cur)
            cur = []
            if len(tables) == idx:
                break
    if cur:
        tables.append(cur)
    return tables[idx - 1] if len(tables) >= idx else None


def check(tables: list[dict], paper: Path) -> tuple[list[str], int]:
    lines = paper.read_text(encoding="utf-8").splitlines()
    out, bad = [], 0
    for t in tables:
        if "rows" not in t:
            continue
        pt = paper_table(lines, t["marker"], t["idx"])
        if pt is None:
            out.append(f"- **{t['title']}**: không tìm thấy bảng trong bài (dấu `{t['marker']}`, bảng thứ {t['idx']}).")
            bad += 1
            continue
        phead = pt[0]
        kc = t["kc"]
        pk = {"|".join(norm(c) for c in r[:kc]): r for r in pt}
        pk2 = collections.defaultdict(list)
        for r in pt:
            pk2["|".join(norm(c, False) for c in r[:kc])].append(r)
        errs, matched, seen = [], 0, set()
        for gi, g in enumerate(t["rows"]):
            key = "|".join(norm(c or "") for c in g[:kc])
            pr = pt[0] if gi == 0 else pk.get(key)
            if pr is None:
                cand = pk2.get("|".join(norm(c or "", False) for c in g[:kc]), [])
                pr = cand[0] if len(cand) == 1 else None
            if pr is None:
                errs.append(f"  - hàng `{g[0]}`: không có trong bài")
                continue
            seen.add(id(pr))
            matched += 1
            for j, gc in enumerate(g):
                if gc is None or j >= len(pr):
                    continue
                if gi > 0 and j < len(phead) and norm(phead[j]).startswith("p"):
                    continue  # cột p-value: không đối chiếu
                miss = nums(pr[j]) - nums(gc)
                if miss:
                    col = phead[j] if j < len(phead) else f"cột {j + 1}"
                    errs.append(f"  - `{g[0] or '(tiêu đề)'}` / `{col}`: bài ghi `{pr[j]}`, script sinh `{gc}`")
        extra = [r[0] for r in pt[1:] if id(r) not in seen]
        status = "khớp" if not errs else f"**{len(errs)} chỗ lệch**"
        out.append(f"- **{t['title']}**: {matched}/{len(t['rows'])} hàng tìm thấy, {status}"
                   + (f"; hàng trong bài không sinh: {', '.join(f'`{x}`' for x in extra)}" if extra else ""))
        out += errs
        bad += len(errs)
    return out, bad


# --------------------------------------------------------------------------- xuất

def render(t: dict) -> list[str]:
    out = [f"## {t['title']}", ""]
    if "missing" in t:
        out += [f"**THIẾU DỮ LIỆU**: cần {', '.join(f'`{m}`' for m in t['missing'])} "
                "(xem `final/DATA_AVAILABILITY.md`). Không sinh bảng này.", ""]
        return out + ([t["note"], ""] if t.get("note") else [])
    out += [f"_Nguồn: {t['source']}_", ""]
    if "raw" in t:
        out += [t["raw"], ""]
    else:
        rows = t["rows"]
        w = len(rows[0])
        out.append("| " + " | ".join(rows[0]) + " |")
        out.append("|" + "---|" * w)
        for r in rows[1:]:
            out.append("| " + " | ".join("_(thiếu dữ liệu)_" if c is None else c for c in r) + " |")
        out.append("")
    if t.get("note"):
        out += [f"> {t['note']}", ""]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--paper", type=Path, default=PAPER)
    ap.add_argument("--boot", type=int, default=5000, help="số lần bootstrap cho Bảng 11b (bài dùng 5000)")
    ap.add_argument("--strict", action="store_true", help="mã thoát 1 nếu có ô lệch với bài")
    a = ap.parse_args(argv)

    d = Data()
    p1, dev = t0_p1(d)
    tables = (p1 + t1_swap(d) + t2_full(d) + t3_paired(d) + t4_groups(d) + t5_as(d) + t6_contract(d)
              + t9_t10_pilot(d) + t11_guava(d) + t11b_cluster(a.boot) + t12_devpass(d, dev) + t911_budget(d)
              + t13_models() + gaps())

    rep, bad = check(tables, a.paper) if a.paper.exists() else ([f"(không thấy {a.paper})"], 0)
    import time
    doc = ["# Bảng số liệu của bài báo, sinh từ dữ liệu từng bài", "",
           f"Tạo bởi `restep_work/make_tables.py` lúc {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}. "
           "Không sửa tay file này: sửa dữ liệu hoặc script rồi chạy lại.", "",
           "Metric `official` = RefactoringMiner đúng loại ∧ build + test của benchmark; AS = official ∧ khớp quyết "
           "định của developer. Định nghĩa đếm lấy từ `summarize.py` (cùng nguồn với `final/SUMMARY.md`).", ""]
    for t in tables:
        doc += render(t)
    rel = a.paper.relative_to(ROOT) if a.paper.is_relative_to(ROOT) else a.paper
    doc += [f"## Đối chiếu với `{rel}`", "",
            "Mỗi số trong ô của bài phải có trong ô tương ứng do script sinh. Cột p-value không đối chiếu.", ""]
    doc += rep + ["", f"**Tổng: {bad} chỗ lệch.**", ""]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(doc), encoding="utf-8")
    print("\n".join(rep))
    print(f"\nTổng: {bad} chỗ lệch. Đã ghi {a.out}")
    return 1 if (a.strict and bad) else 0


if __name__ == "__main__":
    sys.exit(main())
