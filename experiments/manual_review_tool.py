#!/usr/bin/env python3
"""Công cụ hỗ trợ Đọc tay (Phần 3) cho MANUAL_REVIEW.md.

Chức năng:
  1. parse       : Đọc MANUAL_REVIEW.md -> xuất JSON có cấu trúc (51 ca, 6 tầng).
  2. export-html : Tạo file HTML độc lập (offline) để 2 người chấm độc lập trên trình duyệt.
  3. review      : Chấm trực tiếp trên terminal (CLI).
  4. score       : Tính Cohen's kappa, tỷ lệ đồng thuận, tỷ lệ HỢP_LÝ của disagree_ok
                   (kèm khoảng tin cậy Wilson 95%), phân bố lớp lỗi, và xuất báo cáo Markdown.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import pathlib
import random
import re
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from typing import Any

LABELS = ("HỢP_LÝ", "KHÔNG_HỢP_LÝ", "KHÔNG_RÕ")
ERROR_CLASSES = (
    "none",
    "grounding_hallucination",
    "contract_mismatch",
    "execution_compile",
    "execution_test_fail",
    "rm_miss_or_mismatch",
    "other",
)


@dataclass
class ReviewCase:
    index: int
    stratum: str
    instance_id: str
    refactoring_type: str
    project: str
    body_markdown: str

    @property
    def key(self) -> str:
        """Khóa nhãn: tầng + instance. Một instance có thể nằm ở hai tầng (vd disagree_ok và C_win)."""
        return f"{self.stratum}::{self.instance_id}"


def parse_manual_review(md_path: pathlib.Path) -> list[ReviewCase]:
    """Tách các ca đọc tay từ MANUAL_REVIEW.md theo từng tầng (##) và từng ca (###)."""
    text = md_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    cases: list[ReviewCase] = []
    current_stratum = ""
    current_id = ""
    current_lines: list[str] = []

    def flush() -> None:
        if not current_id:
            return
        body = "\n".join(current_lines).strip()
        ref_type = ""
        project = ""
        for ln in current_lines:
            m_type = re.search(r"Loại:\s*\*\*([^*]+)\*\*", ln)
            if m_type:
                ref_type = m_type.group(1).strip()
            m_proj = re.search(r"dự án\s+`([^`]+)`", ln)
            if m_proj:
                project = m_proj.group(1).strip()
            if ref_type or project:
                break
        cases.append(
            ReviewCase(
                index=len(cases) + 1,
                stratum=current_stratum,
                instance_id=current_id,
                refactoring_type=ref_type,
                project=project,
                body_markdown=body,
            )
        )

    for line in lines:
        if line.startswith("## "):
            flush()
            current_id = ""
            current_lines = []
            current_stratum = line[3:].strip()
        elif line.startswith("### "):
            flush()
            current_id = line[4:].strip().strip("`")
            current_lines = []
        elif current_id:
            if line.startswith("**Nhãn:**"):
                continue
            current_lines.append(line)
    flush()
    return cases


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Khoảng tin cậy Wilson 95% cho tỷ lệ k/n."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def cohens_kappa(y1: list[str], y2: list[str]) -> dict[str, Any]:
    """Tính Cohen's kappa giữa hai danh sách nhãn cùng độ dài."""
    assert len(y1) == len(y2)
    n = len(y1)
    if n == 0:
        return {"n": 0, "po": 0.0, "pe": 0.0, "kappa": 0.0}

    cats = sorted(set(y1) | set(y2))
    agree = sum(1 for a, b in zip(y1, y2) if a == b)
    po = agree / n

    c1 = Counter(y1)
    c2 = Counter(y2)
    pe = sum((c1[c] / n) * (c2[c] / n) for c in cats)

    if abs(1.0 - pe) < 1e-12:
        kappa = 1.0 if abs(po - 1.0) < 1e-12 else 0.0
    else:
        kappa = (po - pe) / (1.0 - pe)

    return {
        "n": n,
        "agree": agree,
        "po": po,
        "pe": pe,
        "kappa": kappa,
    }


def interpret_kappa(k: float) -> str:
    if k < 0:
        return "kém (nhỏ hơn ngẫu nhiên)"
    if k < 0.20:
        return "rất yếu (slight)"
    if k < 0.40:
        return "trung bình yếu (fair)"
    if k < 0.60:
        return "trung bình (moderate)"
    if k < 0.80:
        return "tốt (substantial)"
    return "rất tốt (almost perfect)"


def cmd_parse(args: argparse.Namespace) -> None:
    cases = parse_manual_review(pathlib.Path(args.input))
    out = pathlib.Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps([asdict(c) for c in cases], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    by_stratum = Counter(c.stratum for c in cases)
    print(f"Đã trích xuất {len(cases)} ca -> {out}")
    for s, cnt in by_stratum.items():
        print(f"  - {s}: {cnt}")


def cmd_review(args: argparse.Namespace) -> None:
    cases = parse_manual_review(pathlib.Path(args.input))
    out_path = pathlib.Path(args.output)
    existing: dict[str, dict[str, str]] = {}
    if out_path.exists():
        data = json.loads(out_path.read_text(encoding="utf-8"))
        existing = data.get("annotations", {})

    print(f"Bắt đầu chấm cho người đọc: {args.annotator} ({len(cases)} ca)")
    print("Nhãn: [1] HỢP_LÝ  [2] KHÔNG_HỢP_LÝ  [3] KHÔNG_RÕ  [s] Bỏ qua  [q] Lưu & thoát\n")

    for c in cases:
        if args.stratum and c.stratum != args.stratum:
            continue
        if c.key in existing and not args.overwrite:
            continue
        print("=" * 72)
        print(f"[{c.index}/{len(cases)}] Tầng: {c.stratum} | ID: {c.instance_id}")
        print("-" * 72)
        print(c.body_markdown)
        print("-" * 72)

        while True:
            ans = input("Chọn nhãn (1/2/3/s/q): ").strip().lower()
            if ans == "q":
                _save_annotations(out_path, args.annotator, existing)
                print(f"Đã lưu {len(existing)} ca vào {out_path}")
                return
            if ans == "s":
                break
            if ans in ("1", "2", "3"):
                label = LABELS[int(ans) - 1]
                err = input(f"Lớp lỗi {ERROR_CLASSES} (Enter=none): ").strip() or "none"
                note = input("Ghi chú (Enter=bỏ qua): ").strip()
                existing[c.key] = {
                    "instance_id": c.instance_id,
                    "stratum": c.stratum,
                    "label": label,
                    "error_class": err,
                    "note": note,
                }
                _save_annotations(out_path, args.annotator, existing)
                break
            print("Lựa chọn không hợp lệ.")

    _save_annotations(out_path, args.annotator, existing)
    print(f"Hoàn tất! Đã lưu {len(existing)} ca vào {out_path}")


def _save_annotations(
    out_path: pathlib.Path, annotator: str, annotations: dict[str, dict[str, str]]
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"annotator": annotator, "annotations": annotations}
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _index_by_instance(
    ann: dict[str, dict[str, str]], independent: bool = True
) -> dict[str, dict[str, dict[str, str]]]:
    """instance_id -> {tầng: nhãn}. Nhận cả khóa `tầng::instance_id` (CLI/parse) lẫn khóa
    `instance_id` trần (bản xuất từ manual_review_app.html gộp ca trùng giữa hai tầng).

    Nhãn đổi sau khi đối chiếu giữ nhãn chấm độc lập ở `label_independent` / `error_class_independent`.
    independent=True lấy nhãn độc lập (dùng cho κ); False lấy nhãn sau đối chiếu."""
    out: dict[str, dict[str, dict[str, str]]] = defaultdict(dict)
    for k, v in ann.items():
        if not v.get("label"):
            continue
        st = v.get("stratum", "")
        iid = v.get("instance_id") or (k[len(st) + 2 :] if st and k.startswith(st + "::") else k)
        e = {**v, "stratum": st, "instance_id": iid}
        if independent:
            e["label"] = v.get("label_independent", v["label"])
            e["error_class"] = v.get("error_class_independent", v.get("error_class", "none"))
        out[iid][st] = e
    return out


def _lookup(idx: dict[str, dict[str, dict[str, str]]], iid: str, st: str) -> dict[str, str] | None:
    """Nhãn của một người cho (tầng, ca). Nếu người đó chỉ chấm ca ở tầng khác thì dùng nhãn đó,
    miễn là mọi nhãn của họ cho ca này giống nhau."""
    by_st = idx.get(iid, {})
    if st in by_st:
        return by_st[st]
    if by_st and len({e["label"] for e in by_st.values()}) == 1:
        return {**next(iter(by_st.values())), "stratum": st}
    return None


def _align(
    ann1: dict[str, dict[str, str]], ann2: dict[str, dict[str, str]], independent: bool = True
) -> tuple[dict[str, dict[str, str]], dict[str, dict[str, str]]]:
    """Đưa nhãn hai người về cùng khóa `tầng::instance_id` trên hợp các mục (tầng, ca)."""
    i1, i2 = _index_by_instance(ann1, independent), _index_by_instance(ann2, independent)
    items = dict.fromkeys((st, iid) for idx in (i2, i1) for iid, d in idx.items() for st in d)
    out1: dict[str, dict[str, str]] = {}
    out2: dict[str, dict[str, str]] = {}
    for st, iid in items:
        e1, e2 = _lookup(i1, iid, st), _lookup(i2, iid, st)
        if e1 and e2:
            out1[f"{st}::{iid}"], out2[f"{st}::{iid}"] = e1, e2
    return out1, out2


def bootstrap_kappa_ci(
    pairs: list[tuple[str, str]], n_boot: int = 10000, seed: int = 0
) -> tuple[float, float]:
    """CI 95% percentile cho κ, lấy mẫu lại theo ca."""
    rng = random.Random(seed)
    ks = sorted(
        cohens_kappa(*map(list, zip(*[rng.choice(pairs) for _ in pairs])))["kappa"]
        for _ in range(n_boot)
    )
    return ks[int(0.025 * n_boot)], ks[int(0.975 * n_boot)]


def cmd_score(args: argparse.Namespace) -> None:
    d1 = json.loads(pathlib.Path(args.a1).read_text(encoding="utf-8"))
    d2 = json.loads(pathlib.Path(args.a2).read_text(encoding="utf-8"))
    a1_name = d1.get("annotator", "Annotator1")
    a2_name = d2.get("annotator", "Annotator2")
    raw1: dict[str, dict[str, str]] = d1.get("annotations", {})
    raw2: dict[str, dict[str, str]] = d2.get("annotations", {})
    ann1, ann2 = _align(raw1, raw2)

    common_ids = list(ann1)
    if not common_ids:
        print("Không có ca nào được cả hai người chấm!", file=sys.stderr)
        sys.exit(1)

    y1 = [ann1[k]["label"] for k in common_ids]
    y2 = [ann2[k]["label"] for k in common_ids]
    overall = cohens_kappa(y1, y2)

    by_stratum: dict[str, list[str]] = defaultdict(list)
    for k in common_ids:
        by_stratum[ann1[k]["stratum"]].append(k)

    lines: list[str] = []
    lines.append("# Báo cáo Đọc tay (Manual Review & Inter-Rater Agreement)")
    lines.append("")
    lines.append(f"- **Người chấm 1:** {a1_name} ({len(raw1)} mục)")
    lines.append(f"- **Người chấm 2:** {a2_name} ({len(raw2)} mục)")
    lines.append(f"- **Số mục (tầng × ca) chấm chung:** {overall['n']}")
    lines.append(
        f"- **Đồng thuận thô:** {overall['agree']}/{overall['n']} ({overall['po']*100:.1f}%)"
    )
    lines.append(
        f"- **Cohen's κ toàn tập:** **{overall['kappa']:.3f}** ({interpret_kappa(overall['kappa'])})"
    )
    # Một ca nằm ở hai tầng chỉ được đếm một lần (nếu nhãn của mỗi người giống nhau ở cả hai tầng).
    per_case: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for k in common_ids:
        per_case[ann1[k]["instance_id"]].add((ann1[k]["label"], ann2[k]["label"]))
    if all(len(v) == 1 for v in per_case.values()):
        pairs = [next(iter(v)) for v in per_case.values()]
        uk = cohens_kappa([a for a, _ in pairs], [b for _, b in pairs])
        lo, hi = bootstrap_kappa_ci(pairs)
        lines.append(
            f"- **Theo ca duy nhất:** {uk['agree']}/{uk['n']} ({uk['po']*100:.1f}%), "
            f"p_e = {uk['pe']:.3f}, κ = **{uk['kappa']:.3f}** "
            f"(CI 95% bootstrap theo ca, 10000 lần, seed 0: {lo:.2f}–{hi:.2f})"
        )
        no_ro = [p for p in pairs if "KHÔNG_RÕ" not in p]
        if no_ro:
            nk = cohens_kappa([a for a, _ in no_ro], [b for _, b in no_ro])
            lines.append(
                f"- **Bỏ ca có KHÔNG_RÕ:** {nk['agree']}/{nk['n']} ({nk['po']*100:.1f}%), κ = {nk['kappa']:.3f}"
            )
        ec = [
            (ann1[k].get("error_class", "none"), ann2[k].get("error_class", "none"))
            for k in {ann1[k]["instance_id"]: k for k in common_ids}.values()
        ]
        ek = cohens_kappa([a for a, _ in ec], [b for _, b in ec])
        lines.append(
            f"- **Lớp lỗi (theo ca duy nhất):** {ek['agree']}/{ek['n']} ({ek['po']*100:.1f}%), κ = {ek['kappa']:.3f}"
        )
    lines.append("")
    lines.append("## 1. Thống kê theo tầng")
    lines.append("")
    lines.append("| Tầng | n chung | Đồng thuận | κ | HỢP_LÝ (A1) | HỢP_LÝ (A2) | Cả hai HỢP_LÝ |")
    lines.append("|---|---|---|---|---|---|---|")

    for strat, ids in by_stratum.items():
        sy1 = [ann1[k]["label"] for k in ids]
        sy2 = [ann2[k]["label"] for k in ids]
        sk = cohens_kappa(sy1, sy2)
        h1 = sum(1 for x in sy1 if x == "HỢP_LÝ")
        h2 = sum(1 for x in sy2 if x == "HỢP_LÝ")
        hb = sum(1 for a, b in zip(sy1, sy2) if a == "HỢP_LÝ" and b == "HỢP_LÝ")
        lines.append(
            f"| {strat} | {len(ids)} | {sk['agree']}/{len(ids)} ({sk['po']*100:.0f}%) "
            f"| {sk['kappa']:.3f} | {h1}/{len(ids)} | {h2}/{len(ids)} | {hb}/{len(ids)} |"
        )

    if "disagree_ok" in by_stratum:
        d_ids = by_stratum["disagree_ok"]
        n_d = len(d_ids)
        hb = sum(
            1 for k in d_ids if ann1[k]["label"] == "HỢP_LÝ" and ann2[k]["label"] == "HỢP_LÝ"
        )
        lo, hi = wilson_ci(hb, n_d)
        lines.append("")
        lines.append("## 2. Tỷ lệ HỢP_LÝ trên tầng `disagree_ok` (mục tiêu chính của đọc tay)")
        lines.append("")
        lines.append(
            f"- Cả hai người chấm đồng thuận `HỢP_LÝ`: **{hb}/{n_d} ({hb/n_d*100:.1f}%)** "
            f"(Wilson 95% CI: {lo*100:.1f}%–{hi*100:.1f}%)"
        )

    discordant = [k for k in common_ids if ann1[k]["label"] != ann2[k]["label"]]
    lines.append("")
    lines.append(f"## 3. Các ca bất đồng khi chấm độc lập ({len(discordant)} mục)")
    lines.append("")
    if discordant:
        lines.append(f"| Tầng | Instance ID | {a1_name} | {a2_name} |")
        lines.append("|---|---|---|---|")
        for k in discordant:
            lines.append(
                f"| {ann1[k]['stratum']} | `{ann1[k].get('instance_id', k)}` | {ann1[k]['label']} | {ann2[k]['label']} |"
            )
    else:
        lines.append("Không có ca bất đồng.")

    err_counts = Counter(
        ann1[k].get("error_class", "none")
        for k in common_ids
        if ann1[k].get("error_class", "none") != "none"
    )
    if err_counts:
        lines.append("")
        lines.append(f"## 4. Phân bố lớp lỗi (theo {a1_name})")
        lines.append("")
        for ec, cnt in err_counts.most_common():
            lines.append(f"- `{ec}`: {cnt}")

    # Sau đối chiếu: nhãn hiện tại (có thể đã đổi); κ ở trên vẫn tính trên nhãn độc lập.
    fin1, fin2 = _align(raw1, raw2, independent=False)
    changed = [
        (who, k, a[k]["label"], f[k]["label"])
        for who, a, f in ((a1_name, ann1, fin1), (a2_name, ann2, fin2))
        for k in common_ids
        if a[k]["label"] != f[k]["label"]
    ]
    if changed:
        still = [k for k in common_ids if fin1[k]["label"] != fin2[k]["label"]]
        lines.append("")
        lines.append("## 5. Sau đối chiếu (không dùng để tính κ)")
        lines.append("")
        lines.append("| Người chấm | Tầng | Instance ID | Nhãn độc lập | Nhãn sau đối chiếu |")
        lines.append("|---|---|---|---|---|")
        for who, k, old, new in changed:
            lines.append(f"| {who} | {fin1[k]['stratum']} | `{fin1[k]['instance_id']}` | {old} | {new} |")
        lines.append("")
        lines.append(f"- Còn bất đồng: {len(still)} mục" + (
            ": " + ", ".join(f"`{k}`" for k in still) if still else ""))
        lines.append("")
        lines.append("| Tầng | n | HỢP_LÝ (A1) | HỢP_LÝ (A2) | Cả hai HỢP_LÝ |")
        lines.append("|---|---|---|---|---|")
        for strat, ids in by_stratum.items():
            f1 = [fin1[k]["label"] for k in ids]
            f2 = [fin2[k]["label"] for k in ids]
            hb = sum(1 for a, b in zip(f1, f2) if a == b == "HỢP_LÝ")
            lines.append(
                f"| {strat} | {len(ids)} | {f1.count('HỢP_LÝ')}/{len(ids)} | {f2.count('HỢP_LÝ')}/{len(ids)} | {hb}/{len(ids)} |"
            )

    report_text = "\n".join(lines) + "\n"
    if args.output:
        out_p = pathlib.Path(args.output)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(report_text, encoding="utf-8")
        print(f"Đã xuất báo cáo đọc tay -> {out_p}")
    else:
        print(report_text)


def cmd_export_html(args: argparse.Namespace) -> None:
    cases = parse_manual_review(pathlib.Path(args.input))
    cases_json = json.dumps([{**asdict(c), "key": c.key} for c in cases], ensure_ascii=False)
    labels_json = json.dumps(list(LABELS), ensure_ascii=False)
    errors_json = json.dumps(list(ERROR_CLASSES), ensure_ascii=False)

    html_doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>ReStep — Công cụ Đọc tay (51 ca)</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 0; background: #f4f5f7; color: #1e293b; }}
  header {{ background: #0f172a; color: #f8fafc; padding: 16px 24px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; }}
  .controls {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }}
  input, select, button {{ padding: 6px 10px; border-radius: 6px; border: 1px solid #cbd5e1; font-size: 14px; }}
  button {{ cursor: pointer; background: #2563eb; color: #fff; border: none; font-weight: 600; }}
  button.secondary {{ background: #475569; }}
  main {{ max-width: 980px; margin: 20px auto; padding: 0 16px 60px; }}
  .progress {{ background: #fff; padding: 12px 16px; border-radius: 8px; margin-bottom: 16px; box-shadow: 0 1px 3px rgba(0,0,0,.08); display: flex; justify-content: space-between; }}
  .card {{ background: #fff; border-radius: 10px; padding: 18px 20px; margin-bottom: 16px; box-shadow: 0 1px 4px rgba(0,0,0,.08); border-left: 5px solid #94a3b8; }}
  .card.done {{ border-left-color: #16a34a; }}
  .card-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
  .badge {{ background: #e2e8f0; color: #0f172a; padding: 3px 8px; border-radius: 999px; font-size: 12px; font-weight: 600; }}
  pre.body {{ white-space: pre-wrap; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; background: #f8fafc; padding: 12px; border-radius: 6px; border: 1px solid #e2e8f0; }}
  .annotate-row {{ display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin-top: 12px; }}
  .label-btn {{ background: #e2e8f0; color: #0f172a; border: 1px solid #cbd5e1; }}
  .label-btn.active-ok {{ background: #16a34a; color: #fff; border-color: #15803d; }}
  .label-btn.active-bad {{ background: #dc2626; color: #fff; border-color: #b91c1c; }}
  .label-btn.active-unk {{ background: #d97706; color: #fff; border-color: #b45309; }}
</style>
</head>
<body>
<header>
  <div><strong>ReStep Đọc tay (MANUAL_REVIEW)</strong></div>
  <div class="controls">
    <label>Người chấm: <input id="annotator" value="Annotator_1" /></label>
    <select id="stratumFilter">
      <option value="ALL">Tất cả tầng (51)</option>
    </select>
    <button onclick="exportJson()">Xuất JSON</button>
    <button class="secondary" onclick="clearAll()">Xóa nháp</button>
  </div>
</header>
<main>
  <div class="progress">
    <span id="progText">Đã chấm: 0 / 51</span>
    <span>Lưu tự động trong trình duyệt (localStorage). Khi xong bấm <strong>Xuất JSON</strong>.</span>
  </div>
  <div id="list"></div>
</main>
<script>
const CASES = {cases_json};
const LABELS = {labels_json};
const ERRORS = {errors_json};
const STORAGE_KEY = "restep_manual_review_v2";

let state = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{{}}");

const filterEl = document.getElementById("stratumFilter");
const strata = [...new Set(CASES.map(c => c.stratum))];
strata.forEach(s => {{
  const opt = document.createElement("option");
  opt.value = s;
  opt.textContent = `${{s}} (${{CASES.filter(c => c.stratum === s).length}})`;
  filterEl.appendChild(opt);
}});
filterEl.addEventListener("change", render);

function save() {{
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  updateProgress();
}}

function updateProgress() {{
  const done = CASES.filter(c => state[c.key]?.label).length;
  document.getElementById("progText").textContent = `Đã chấm: ${{done}} / ${{CASES.length}}`;
}}

function setLabel(id, stratum, label) {{
  state[id] = state[id] || {{ stratum, instance_id: id.split("::").slice(1).join("::"), error_class: "none", note: "" }};
  state[id].label = label;
  save();
  render();
}}

function setField(id, stratum, field, val) {{
  state[id] = state[id] || {{ stratum, instance_id: id.split("::").slice(1).join("::"), label: "", error_class: "none", note: "" }};
  state[id][field] = val;
  save();
}}

function render() {{
  const f = filterEl.value;
  const list = document.getElementById("list");
  list.innerHTML = "";
  CASES.filter(c => f === "ALL" || c.stratum === f).forEach(c => {{
    const cur = state[c.key] || {{}};
    const card = document.createElement("div");
    card.className = "card" + (cur.label ? " done" : "");

    const btnClass = (lbl) => {{
      if (cur.label !== lbl) return "label-btn";
      if (lbl === "HỢP_LÝ") return "label-btn active-ok";
      if (lbl === "KHÔNG_HỢP_LÝ") return "label-btn active-bad";
      return "label-btn active-unk";
    }};

    card.innerHTML = `
      <div class="card-header">
        <strong>#${{c.index}} · <code>${{c.instance_id}}</code></strong>
        <span class="badge">${{c.stratum}}</span>
      </div>
      <pre class="body"></pre>
      <div class="annotate-row">
        ${{LABELS.map(l => `<button class="${{btnClass(l)}}" onclick="setLabel('${{c.key}}','${{c.stratum}}','${{l}}')">${{l}}</button>`).join("")}}
        <select onchange="setField('${{c.key}}','${{c.stratum}}','error_class',this.value)">
          ${{ERRORS.map(e => `<option value="${{e}}" ${{cur.error_class === e ? "selected" : ""}}>${{e}}</option>`).join("")}}
        </select>
        <input style="flex:1; min-width:200px" placeholder="Ghi chú..." value="${{(cur.note || "").replace(/"/g, "&quot;")}}"
               onchange="setField('${{c.key}}','${{c.stratum}}','note',this.value)" />
      </div>
    `;
    card.querySelector("pre.body").textContent = c.body_markdown;
    list.appendChild(card);
  }});
  updateProgress();
}}

function exportJson() {{
  const annotator = document.getElementById("annotator").value.trim() || "Annotator";
  const payload = {{ annotator, annotations: state }};
  const blob = new Blob([JSON.stringify(payload, null, 2)], {{ type: "application/json" }});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `manual_review_${{annotator}}.json`;
  a.click();
}}

function clearAll() {{
  if (confirm("Xóa toàn bộ nhãn đã lưu trên trình duyệt?")) {{
    state = {{}};
    save();
    render();
  }}
}}

render();
</script>
</body>
</html>
"""
    out = pathlib.Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_doc, encoding="utf-8")
    print(f"Đã tạo giao diện đọc tay offline -> {out} ({len(cases)} ca)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Công cụ hỗ trợ đọc tay ReStep")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_parse = sub.add_parser("parse", help="Xuất MANUAL_REVIEW.md thành JSON")
    p_parse.add_argument("--input", required=True)
    p_parse.add_argument("--output", required=True)

    p_html = sub.add_parser("export-html", help="Tạo trang HTML chấm offline")
    p_html.add_argument("--input", required=True)
    p_html.add_argument("--output", required=True)

    p_rev = sub.add_parser("review", help="Chấm trực tiếp trên CLI")
    p_rev.add_argument("--input", required=True)
    p_rev.add_argument("--output", required=True)
    p_rev.add_argument("--annotator", required=True)
    p_rev.add_argument("--stratum", default="")
    p_rev.add_argument("--overwrite", action="store_true")

    p_score = sub.add_parser("score", help="Tính Cohen's kappa và báo cáo tổng hợp")
    p_score.add_argument("--a1", required=True, help="JSON của người chấm 1")
    p_score.add_argument("--a2", required=True, help="JSON của người chấm 2")
    p_score.add_argument("--output", default="", help="File Markdown xuất ra")

    args = parser.parse_args()
    if args.cmd == "parse":
        cmd_parse(args)
    elif args.cmd == "export-html":
        cmd_export_html(args)
    elif args.cmd == "review":
        cmd_review(args)
    elif args.cmd == "score":
        cmd_score(args)


if __name__ == "__main__":
    main()
