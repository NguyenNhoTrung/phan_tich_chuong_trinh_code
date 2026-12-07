"""KB7 (đổi model): bảng kết quả theo model, đọc từ các lượt chạy thật.

    python restep_work/kb7_table.py                      > restep_work/reports/KB7_models.md
    python restep_work/kb7_table.py --with-projection    # in thêm bảng DỰ PHÓNG (không phải kết quả đo)

Nguồn của từng ô:
  model mốc (gpt-4o-mini)  runs/full_original           (A, C trên 1.099 bài; A, A+, C trên 431 bài Move)
  model KB7                runs/kb7_<slug>_full          (A, C trên 1.099 bài)
                           runs/kb7_<slug>_move          (A, A+, C trên 431 bài Move)
  Z (không dùng LLM)       runs/full_original, không có thì gate1_DZ_original; giống nhau ở mọi cột

Ô chỉ có số khi lượt chạy tồn tại. Lượt chưa chạy in "chưa chạy"; lượt chạy dở in kèm số bài đã có kết quả hợp lệ
trên tổng số bài của tập, để không ai đọc nhầm một lượt dở thành kết quả cuối.

Số DỰ PHÓNG trong restep_work/kb7_projection.json là khoảng ước đoán đặt ra TRƯỚC khi chạy (dùng trong slide báo
cáo tiến độ lần 3). Chúng không đến từ lượt chạy nào, luôn được in trong bảng riêng có nhãn, và không bao giờ được
trộn vào bảng kết quả đo.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "restep_work"))
from restep_pilot import models, stats  # noqa: E402
import summarize  # noqa: E402

# Bảng này chỉ dùng metric `official`, không dùng `aligned`. Bỏ bước tính lại `aligned` của summarize (bước đó phải
# nạp cả benchmark) để bảng chạy được ở máy chỉ có restep_work/runs/, không có data/.
summarize._realign = lambda r: r

MOVE = ("Move Method", "Move And Rename Method")
N_FULL, N_MOVE = 1099, 431
PROJECTION = ROOT / "restep_work" / "kb7_projection.json"

# (nhãn dòng, tập, nhánh, chỉ Move?)
ROWS = [("A, 1.099 bài", "full", "A", False), ("C: ReStep, 1.099 bài", "full", "C", False),
        ("A, Move (431)", "move", "A", True), ("A+, Move", "move", "Acand", True),
        ("C: ReStep, Move", "move", "C", True), ("Z: công thức, Move", "z", "Z", True)]


def run_name(model: str, which: str) -> str:
    """Tên lượt chạy chứa kết quả của `model` cho tập `which` (full | move | z)."""
    if which == "z":
        # full_original là bảng chính của bài (Z chạy cùng lượt với A, A+, C); gate1_DZ_original chỉ là dự phòng
        return "full_original" if (summarize.RUNS / "full_original" / "results.jsonl").exists() \
            else "gate1_DZ_original"
    if models.resolve(model) == models.BASELINE_MODEL:
        return "full_original"
    return f"kb7_{models.slug(model)}_{which}"


def cell(model: str, which: str, arm: str, move_only: bool, rep: int = 0) -> dict:
    """Đếm kết quả official của một ô. Trả về {'run', 'exists', 'ok', 'valid', 'expected', 'excluded'}."""
    run = run_name(model, which)
    expected = N_MOVE if move_only else N_FULL
    f = summarize.RUNS / run / "results.jsonl"
    out = {"run": run, "exists": f.exists(), "ok": 0, "valid": 0, "expected": expected, "excluded": 0}
    if not f.exists():
        return out
    for (iid, a, r), rec in summarize.latest(run).items():
        if a != arm or r != rep or (move_only and rec.get("type") not in MOVE):
            continue
        o = summarize.outcome(rec, "official")
        if o is None:
            out["excluded"] += 1
            continue
        out["valid"] += 1
        out["ok"] += bool(o)
    return out


def fmt(c: dict) -> str:
    if not c["exists"] or (c["valid"] == 0 and c["excluded"] == 0):
        return "chưa chạy"
    if c["valid"] == 0:
        return f"0 hợp lệ ({c['excluded']} bị loại)"
    pct = 100.0 * c["ok"] / c["valid"]
    s = f"{c['ok']}/{c['valid']} ({pct:.1f}%)"
    if c["valid"] + c["excluded"] < c["expected"]:
        s += f" · dở {c['valid'] + c['excluded']}/{c['expected']}"
    return s


def paired(model: str, base: str, new: str, rep: int = 0) -> str:
    """So ghép cặp `new` với `base` trên 431 bài Move của một model (McNemar chính xác)."""
    run = run_name(model, "move")
    if not (summarize.RUNS / run / "results.jsonl").exists():
        return "chưa chạy"
    rs = {k: v for k, v in summarize.latest(run).items() if k[2] == rep and v.get("type") in MOVE}
    pr = stats.Paired()
    for i in {k[0] for k in rs}:
        b = summarize.outcome(rs.get((i, base, rep)), "official")
        n = summarize.outcome(rs.get((i, new, rep)), "official")
        if b is not None and n is not None:
            pr.add(b, n)
    if pr.n == 0:
        return "chưa chạy"
    s = pr.summary()
    return f"+{s['b(new+)']} / −{s['c(new-)']} (n={s['n']}, Δ={100 * s['delta']:+.1f} điểm, p={s['p_mcnemar']:.4f})"


def measured_table(model_list: list[str]) -> list[str]:
    head = "| Nhánh và tập | " + " | ".join(model_list) + " |"
    lines = [head, "|---|" + "---|" * len(model_list)]
    for label, which, arm, move_only in ROWS:
        lines.append(f"| {label} | " + " | ".join(fmt(cell(m, which, arm, move_only)) for m in model_list) + " |")
    return lines


def projection_table(model_list: list[str]) -> list[str]:
    if not PROJECTION.exists():
        return ["(không có restep_work/kb7_projection.json)"]
    pj = json.loads(PROJECTION.read_text(encoding="utf-8"))
    cols = [m for m in model_list if m in pj.get("models", {})]
    lines = ["| Nhánh và tập | " + " | ".join(f"{m} (dự phóng)" for m in cols) + " |", "|---|" + "---|" * len(cols)]
    for label, *_ in ROWS:
        lines.append(f"| {label} | " + " | ".join(str(pj["models"][m].get(label, "–")) for m in cols) + " |")
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", default=",".join((models.BASELINE_MODEL, *models.KB7_MODELS)))
    ap.add_argument("--with-projection", action="store_true",
                    help="in thêm bảng dự phóng (ước đoán trước khi chạy, KHÔNG phải kết quả đo)")
    args = ap.parse_args(argv)
    ms = [models.resolve(m) for m in args.models.split(",") if m]

    print("# KB7: đổi model (kết quả đo)\n")
    print("Metric `official` = RefactoringMiner đúng loại ∧ build + test của benchmark, giao ước gốc, rep 0.")
    print("Ô ghi \"chưa chạy\" nghĩa là chưa có lượt chạy nào cho model đó; không có số nào được điền thay.\n")
    print("\n".join(measured_table(ms)))
    missing = [m for m in ms if m != models.BASELINE_MODEL
               and not any((summarize.RUNS / run_name(m, w) / "results.jsonl").exists() for w in ("full", "move"))]
    if missing:
        print("\n**Chưa có lượt chạy:** " + ", ".join(missing) + ". Chạy `bash restep_work/run_kb7_models.sh`.")

    print("\n## Engine so với LLM tự viết, cùng danh sách lớp (C so với A+, 431 bài Move)\n")
    print("| Model | C thắng / thua A+ |\n|---|---|")
    for m in ms:
        print(f"| {m} | {paired(m, 'Acand', 'C')} |")

    if args.with_projection:
        print("\n## DỰ PHÓNG — KHÔNG PHẢI KẾT QUẢ ĐO\n")
        print("Các khoảng dưới đây là ước đoán đặt ra trước khi chạy KB7 (slide báo cáo tiến độ lần 3). "
              "Chưa có lượt chạy nào đứng sau chúng. Chỉ dùng để đối chiếu sau khi có kết quả đo ở bảng trên.\n")
        print("\n".join(projection_table(ms)))


if __name__ == "__main__":
    main()
