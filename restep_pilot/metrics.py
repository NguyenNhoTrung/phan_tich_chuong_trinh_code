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
        if f.refactored_code:
            # đoạn được extract = câu lệnh có trong method gốc nhưng biến mất khỏi method sau refactor
            before = statements(_body(x["sourceCodeBeforeRefactoring"]))
            after_llm = statements(_body(_first_method(f.refactored_code, x)))
            removed = before - after_llm
            if d.extracted_code:  # v1 (đến 23/11): so với thân method mới của developer
                gold = statements(_body(d.extracted_code))
                r["fragment_jaccard_v1"] = jaccard(removed, gold & before) if (gold & before) else jaccard(removed, gold)
                r["aligned_v1"] = r["fragment_jaccard_v1"] >= 0.8
            # v2 (24/11): so với câu lệnh biến mất khỏi method gốc ở commit developer. Đối xứng hai phía; v1 hỏng
            # ở 210/441 bài vì developer đổi tên biến/tham số trong method mới nên giao với method gốc rỗng.
            dev = dev_extract_removed(x)
            if dev:
                r["fragment_jaccard"] = jaccard(removed, dev)
                r["aligned"] = bool(removed) and r["fragment_jaccard"] >= 0.8
            elif "aligned_v1" in r:
                r["fragment_jaccard"] = r["fragment_jaccard_v1"]
                r["aligned"] = bool(removed) and r["aligned_v1"]
    elif t == "Inline Method":
        # SiteMatch: quyết định của Inline là CHỖ GỌI nào được thay bằng thân method. So tập method gọi đã bị
        # inline (số lời gọi giảm) của đầu ra với tập đó ở commit developer, cùng so với mã trước refactor.
        if f.refactored_code:
            name = x["methodNameBefore"].split("#")[-1].split("(")[0]
            before = x["sourceCodeBeforeForWhole"]
            dev = inline_sites(before, x.get("sourceCodeAfterForWhole") or "", name)
            if not dev and d.inline_into and method_call_counts(before, name).get(d.inline_into):
                dev = {d.inline_into}  # developer đổi tên/cấu trúc method gọi: dùng mô tả của RefactoringMiner
            got = inline_sites(before, f.refactored_code, name)
            r["inline_sites"] = sorted(got)
            r["inline_sites_dev"] = sorted(dev)
            r["inline_into_hit"] = bool(d.inline_into) and d.inline_into in got
            if dev:
                r["site_jaccard"] = jaccard(got, dev)
                r["aligned"] = got == dev
            else:  # không xác định được chỗ inline của developer: để None (báo cáo riêng), AS tính là không khớp
                r["site_undetermined"] = True
    return r


_NOT_DECL = {"if", "for", "while", "switch", "catch", "synchronized", "try", "return", "new", "throw", "else", "do"}


def method_call_counts(src: str, callee: str) -> dict[str, int]:
    """{tên method khai báo trong `src`: số lời gọi `callee(` trong thân}. Lời gọi tính cho method khai báo gần
    nhất bao quanh nó (kể cả method trong lớp vô danh); overload gộp theo tên."""
    toks = jsrc.tokenize(src)
    n = len(toks)
    spans: list[tuple[int, int, str]] = []  # (mở thân, đóng thân, tên)
    for i in range(1, n - 1):
        t = toks[i]
        if (t.kind != "id" or t.text in _NOT_DECL or toks[i + 1].text != "("
                or toks[i - 1].text in (".", "@", "new", "=", "(", ",", "return", "->", "!", "?", ":", "+", "&&", "||")):
            continue
        close = jsrc.match_close(toks, i + 1)
        if close < 0:
            continue
        j = close + 1
        while j < n and toks[j].text not in ("{", ";", "}", "=", "(", ")"):
            j += 1
        if j < n and toks[j].text == "{":
            bclose = jsrc.match_close(toks, j)
            if bclose > j:
                spans.append((j, bclose, t.text))
    out = {name: 0 for _, _, name in spans}
    for q in range(1, n - 1):
        if toks[q].text == callee and toks[q + 1].text == "(" and toks[q - 1].text != "new":
            inner = [s for s in spans if s[0] < q < s[1]]
            if inner:
                name = max(inner, key=lambda s: s[0])[2]
                out[name] += 1
    return out


def inline_sites(before: str, after: str, callee: str) -> set[str]:
    """Tên các method mà số lời gọi `callee` giảm từ `before` sang `after` (= chỗ đã được inline)."""
    b = method_call_counts(before, callee)
    a = method_call_counts(after, callee) if after else {}
    return {m for m, c in b.items() if c > 0 and m in a and a[m] < c}


def dev_extract_removed(x: dict) -> set[str]:
    """Câu lệnh của method gốc biến mất ở commit developer (= đoạn developer đã tách)."""
    name = x["methodNameBefore"].split("#")[-1]
    after = bench.find_method_in(x.get("sourceCodeAfterForWhole") or "", name)
    if not after:
        return set()
    return statements(_body(x["sourceCodeBeforeRefactoring"])) - statements(_body(after))


def _body(code: str) -> str:
    # Bỏ qua javadoc/comment ({@link ...} trong javadoc làm lệch dấu '{' đầu tiên). Sửa 24/11.
    m = jsrc.parse_method(code)
    if m is not None and m.body_close == len(m.toks) - 1:
        return code[m.toks[m.body_open].end:m.toks[m.body_close].start]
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
