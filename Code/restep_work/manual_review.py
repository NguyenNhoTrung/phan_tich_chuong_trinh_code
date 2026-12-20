"""Lấy mẫu các ca để ĐỌC TAY (RQ4: LLM bất đồng với developer; RQ2: vì sao thất bại), xuất Markdown có ô ghi nhãn.

    .venv-linux/bin/python restep_work/manual_review.py --run full_original --per 10 --seed 0 \
        > restep_work/reports/MANUAL_REVIEW.md

Các tầng (mỗi tầng lấy --per ca, cố định seed để tái lập):
  disagree_ok   C qua cổng nhưng lớp đích KHÁC developer (Move khác file)  -> lớp LLM chọn có hợp lý không?
  agree_fail    C chọn ĐÚNG lớp của developer nhưng trượt                    -> engine hỏng ở đâu?
  C_win         C qua, A trượt (Move khác file)                               -> thắng "sạch" hay lách?
  C_loss        A qua, C trượt                                                -> engine/xếp hạng bỏ lỡ gì?
  A_fail_move   A trượt ở bài Move (mọi dạng)                                 -> LLM viết mã hỏng kiểu gì?
  inline_mis    Inline: qua cổng nhưng SiteMatch không khớp                  -> inline nhầm chỗ gọi?
Nhãn gợi ý cho người đọc: HỢP_LÝ / KHÔNG_HỢP_LÝ / KHÔNG_RÕ (bất đồng); và lớp lỗi (compile, test, RM, cấu trúc, harness).
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "restep_work"))
from restep_pilot import bench  # noqa: E402
import summarize as S  # noqa: E402

MOVE = S.MOVE


def _cross(x):
    return x["type"] in MOVE and x["filePathBefore"] != x["filePathAfter"]


def _off(r):
    return S.outcome(r, "official")


def strata(rs, by):
    out = {k: [] for k in ("disagree_ok", "agree_fail", "C_win", "C_loss", "A_fail_move", "inline_mis")}
    ids = sorted({k[0] for k in rs})
    for i in ids:
        x = by[i]
        a, c = rs.get((i, "A")), rs.get((i, "C"))
        oa, oc = _off(a), _off(c)
        if c and _cross(x) and oc and c.get("aligned") is False:
            out["disagree_ok"].append(i)
        if c and x["type"] in MOVE and c.get("aligned") and oc is False:
            out["agree_fail"].append(i)
        if _cross(x) and oc and oa is False:
            out["C_win"].append(i)
        if oa and oc is False:
            out["C_loss"].append(i)
        if x["type"] in MOVE and oa is False:
            out["A_fail_move"].append(i)
        for arm in ("A", "C"):
            r = rs.get((i, arm))
            if x["type"] == "Inline Method" and r and _off(r) and r.get("aligned") is False:
                out["inline_mis"].append(i)
                break
    return out


def _choice_text(r) -> str:
    """Đích LLM chọn và đích thực sự nộp (fields.target_file_path, là cái được chấm official/aligned).

    Nhánh route=engine rơi sang ứng viên kế tiếp khi lựa chọn của LLM trượt kiểm tra trong vòng, nên hai
    đích có thể khác nhau. Bản MANUAL_REVIEW.md ngày 09/12 chỉ in lựa chọn của LLM; người đọc khi đó không
    thấy đích đã nộp ở 2/10 ca disagree_ok (xem PAPER mục 9.3)."""
    f = r.get("fields") or {}
    sub = f.get("target_file_path")
    sub_s = f"{sub}::{f['target_type']}" if sub and f.get("target_type") else sub
    llm = r.get("llm_choice")
    llm_path = llm[0] if isinstance(llm, (list, tuple)) and llm else llm
    if not llm_path or llm_path == sub:
        return f"chọn `{sub_s or llm}`"
    if not sub:
        return f"LLM chọn `{llm}` · không nộp đích nào"
    return f"LLM chọn `{llm_path}` · **nộp `{sub_s}`** (engine rơi sang ứng viên khác)"


def card(i, x, rs) -> list[str]:
    d = bench.parse_decision(x)
    L = [f"### `{i}`", "", f"- Loại: **{x['type']}** · dự án `{x['projectName']}` · "
         f"{'cùng file' if x['filePathBefore'] == x['filePathAfter'] else 'khác file'}",
         f"- RefactoringMiner: `{x['description'].split(chr(9), 1)[-1][:220]}`",
         f"- Developer: đích `{d.target_class or d.inline_into or d.new_name}` · file `{x['filePathAfter']}`"]
    for arm in ("A", "C", "Z", "CFL"):
        r = rs.get((i, arm))
        if not r:
            continue
        al = r.get("align") or {}
        extra = ""
        if al.get("inline_sites") is not None:
            extra = f" · sites {al.get('inline_sites')} vs dev {al.get('inline_sites_dev')}"
        L.append(f"- **{arm}**: official={_off(r)} aligned={r.get('aligned')} · {_choice_text(r)} · route={r.get('route')}"
                 f"{extra} · msg: `{(r.get('message') or '')[:160]}`")
        if r.get("rationale"):
            L.append(f"  - lý do LLM: _{r['rationale'][:300]}_")
    L += ["", "**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______", ""]
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="full_original")
    ap.add_argument("--rep", default=0)
    ap.add_argument("--per", type=int, default=10)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    by = {bench.iid(x): x for x in bench.load_bench()}
    rs = {(k[0], k[1]): v for k, v in S.latest(a.run).items() if str(k[2]) == str(a.rep)}
    st = strata(rs, by)
    rnd = random.Random(a.seed)
    out = [f"# Đọc tay: {a.run} (rep {a.rep}, seed {a.seed}, {a.per} ca/tầng)", "",
           "| Tầng | Tổng số ca | Lấy mẫu |", "|---|---|---|"]
    picks = {}
    for k, v in st.items():
        picks[k] = sorted(rnd.sample(v, min(a.per, len(v))))
        out.append(f"| {k} | {len(v)} | {len(picks[k])} |")
    out += ["", "Hai người đọc độc lập rồi đối chiếu; báo cáo tỷ lệ HỢP_LÝ của `disagree_ok` kèm Cohen's κ.", ""]
    for k, v in picks.items():
        out += [f"## {k}", ""]
        for i in v:
            out += card(i, by[i], rs)
    print("\n".join(out))


if __name__ == "__main__":
    main()
