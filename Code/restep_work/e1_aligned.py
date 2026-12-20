"""E1 (đề xuất mục 6, 8.3): Aligned Success trên đầu ra ĐÃ CÔNG BỐ của các baseline. Không gọi LLM, không build.

official = cờ thành công đã công bố (RM ∧ compile & test, bench.published_success).
aligned  = quyết định cấu trúc khớp developer (metrics.alignment) trên đầu ra công bố, parse theo giao ước gốc.
AS       = official ∧ aligned.
Chạy: .venv-linux/bin/python restep_work/e1_aligned.py > restep_work/reports/E1_aligned_published.md
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from restep_pilot import bench, harness, metrics  # noqa: E402

import glob
import re

from restep_pilot import config  # noqa: E402

_TFP = re.compile(r'\\*"target_file_path\\*"\s*:\s*\\*"([^"\\]+?\.java)')
_CODE = re.compile(r'\\*"(?:extract(?:ed)?_method_code|moved_method_code)\\*"\s*:\s*\\*"(.*?)(?<!\\)\\*"\s*[,}]', re.S)


def chat_logs(arm: str) -> dict[str, str]:
    """iid -> agentChatLog (RAG / multi-agent / agent trả cả lớp, quyết định nằm trong lời gọi công cụ)."""
    bid = bench.bench_by_id()
    out = {}
    for f in sorted(glob.glob(str(config.RESULTS_DIR / bench.PUBLISHED[arm]))):
        for r in json.loads(Path(f).read_text(encoding="utf-8")):
            if isinstance(r, dict) and r.get("uniqueId") in bid and r.get("agentChatLog"):
                out.setdefault(bench.iid(bid[r["uniqueId"]]), str(r["agentChatLog"]))
    return out


def fields_from_log(x: dict, log: str):
    """Quyết định cuối cùng của agent: target_file_path cuối cùng trong log (+ mã method chuyển đi nếu có)."""
    tps = _TFP.findall(log)
    if not tps:
        return None
    code = _CODE.findall(log)
    moved = code[-1].encode().decode("unicode_escape", errors="ignore") if code else None
    kind = "extract_move" if x["type"] == "Extract And Move Method" else "move"
    return harness.Fields(kind, target_file_path=tps[-1].strip(), target_type=None, moved_code=moved,
                          refactored_code=None, extra_target_imports=[])


TYPES = ["Move Method", "Move And Rename Method", "Extract And Move Method", "Extract Method", "Inline Method",
         "Move And Inline Method"]


def main():
    by = {bench.iid(x): x for x in bench.load_bench()}
    rows = []
    out = ["# E1: Aligned Success trên đầu ra đã công bố", "",
           "official = cờ công bố (RM ∧ compile & test). aligned = quyết định khớp developer (Move: file + kiểu đích; "
           "Extract: Jaccard câu lệnh ≥ 0,8; Extract & Move: lớp đích + Jaccard). AS = official ∧ aligned. "
           "Đầu ra không theo định dạng 3 khối (RAG / multi-agent / agent trả cả lớp): lấy target_file_path cuối cùng "
           "agent gửi cho công cụ trong agentChatLog. `không đo được` = không có quyết định nào đọc được, hoặc loại chưa "
           "có metric (Inline: SiteMatch chưa cài) -> báo cáo riêng, không tính là không khớp.", ""]
    for arm in bench.PUBLISHED:
        pub = bench.load_published(arm)
        logs = chat_logs(arm)
        agg = collections.defaultdict(collections.Counter)
        for i, p in pub.items():
            x = by.get(i)
            if not x:
                continue
            t = x["type"]
            c = agg[t]
            c["n"] += 1
            off = bool(p["success"])
            c["official"] += off
            al = None
            if p["code"]:
                try:
                    f, _ = harness.parse_output(t, p["code"], "original")
                    al = metrics.alignment(x, f).get("aligned") if f is not None else None
                except Exception:  # đầu ra lạ: coi như không parse được
                    al = None
            if al is None and t != "Inline Method" and i in logs and "Move" in t:
                fl = fields_from_log(x, logs[i])
                if fl is not None:
                    al = metrics.alignment(x, fl).get("aligned")
                    c["from_log"] += 1
            if al is None:
                c["unparsed"] += 1
                c["official_unparsed"] += off
            else:
                c["aligned"] += bool(al)
                c["AS"] += bool(al) and off
            rows.append({"arm": arm, "iid": i, "type": t, "official": off, "aligned": al})
        out += [f"## {arm}", "", "| Loại | n | official | không đo được (trong đó official) | lấy từ log agent | aligned | **AS** | AS / official |",
                "|---|---|---|---|---|---|---|---|"]
        tot = collections.Counter()
        for t in TYPES + ["TẤT CẢ"]:
            c = tot if t == "TẤT CẢ" else agg.get(t, collections.Counter())
            if t != "TẤT CẢ":
                tot.update(c)
            if not c["n"]:
                continue
            ratio = f"{c['AS'] / c['official']:.0%}" if c["official"] else "-"
            name = f"**{t}**" if t == "TẤT CẢ" else t
            out.append(f"| {name} | {c['n']} | {c['official']} | {c['unparsed']} ({c['official_unparsed']}) | "
                       f"{c['from_log']} | {c['aligned']} | **{c['AS']}** | {ratio} |")
        out.append("")
    (ROOT / "restep_work" / "reports" / "E1_aligned_published.jsonl").write_text(
        "\n".join(json.dumps(r) for r in rows))
    print("\n".join(out))


if __name__ == "__main__":
    main()
