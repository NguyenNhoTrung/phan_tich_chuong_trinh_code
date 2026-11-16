"""Metric đồng thuận quyết định (C3). Tính được trên mọi đầu ra, kể cả đầu ra đã công bố, không cần LLM."""
from __future__ import annotations

import re

from . import jsrc
from . import bench
from . import harness


def _norm_stmt(s: str) -> str:
    return re.sub(r"\s+", "", s)


def statements(code: str) -> set[str]:
    """Tập câu lệnh (thô): tách theo ';' và '{' '}' ở mức token, bỏ khoảng trắng."""
    toks = jsrc.tokenize(code)
    out, cur = set(), []
    for t in toks:
        if t.text in (";", "{", "}"):
            if cur:
                out.add(_norm_stmt(" ".join(c.text for c in cur)))
            cur = []
        else:
            cur.append(t)
    if cur:
        out.add(_norm_stmt(" ".join(c.text for c in cur)))
    return {s for s in out if s}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if (a | b) else 1.0


def alignment(x: dict, f: harness.Fields | None) -> dict:
    """Trả về các metric khớp với quyết định của developer. 'aligned' là điều kiện cấu trúc chính."""
    d = bench.parse_decision(x)
    t = x["type"]
    r: dict = {"aligned": None}
    if f is None:
        return r
    if t in ("Move Method", "Move And Rename Method", "Move And Inline Method"):
        tp = (f.target_file_path or "").strip().lstrip("/")
        # Kiểu nhận method: f.target_type (Outer.Inner) hoặc kiểu cùng tên file. Phải khớp cả file lẫn kiểu,
        # vì 74% bài Move chuyển giữa các kiểu trong CÙNG một file (khớp đường dẫn là chưa đủ).
        chosen = f.target_type or tp.rsplit("/", 1)[-1][:-5]
        gold = d.target_class or ""
        type_ok = bool(chosen) and (gold == chosen or gold.endswith("." + chosen))
        r["target_file_match"] = tp == d.target_path
        r["target_match"] = r["target_file_match"] and type_ok
        r["target_match_pkg"] = tp.rsplit("/", 1)[0] == (d.target_path or "").rsplit("/", 1)[0]
        r["aligned"] = r["target_match"]
        if t == "Move And Rename Method" and f.moved_code:
            m = harness._STATIC_NAME.search(f.moved_code)
            r["name_exact"] = bool(m and m.group(1) == d.new_name)
    elif t == "Extract And Move Method":
        tp = (f.target_file_path or "").strip()
        gold_cls = (d.target_class or "").split(".")[-1]
        r["target_match"] = tp.rsplit("/", 1)[-1][:-5] == gold_cls if tp.endswith(".java") else False
        if d.extracted_code and f.moved_code:
            r["fragment_jaccard"] = jaccard(statements(_body(f.moved_code)), statements(_body(d.extracted_code)))
        r["aligned"] = bool(r["target_match"]) and r.get("fragment_jaccard", 0) >= 0.8
    elif t == "Extract Method":
        if d.extracted_code and f.refactored_code:
            # đoạn được extract = câu lệnh có trong method gốc nhưng biến mất khỏi method sau refactor
            before = statements(_body(x["sourceCodeBeforeRefactoring"]))
            after_llm = statements(_body(_first_method(f.refactored_code, x)))
            removed = before - after_llm
            gold = statements(_body(d.extracted_code))
            r["fragment_jaccard"] = jaccard(removed, gold & before) if (gold & before) else jaccard(removed, gold)
            r["aligned"] = r["fragment_jaccard"] >= 0.8
    return r


def _body(code: str) -> str:
    i, j = code.find("{"), code.rfind("}")
    return code[i + 1:j] if i >= 0 and j > i else code


def _first_method(code: str, x: dict) -> str:
    name = x["methodNameBefore"].split("#")[-1]
    return bench.find_method_in(code, name) or code


def name_subtoken_f1(a: str, b: str) -> float:
    sa = set(s.lower() for s in re.findall(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])", a or ""))
    sb = set(s.lower() for s in re.findall(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])", b or ""))
    if not sa or not sb:
        return 0.0
    p, r = len(sa & sb) / len(sa), len(sa & sb) / len(sb)
    return 2 * p * r / (p + r) if p + r else 0.0
