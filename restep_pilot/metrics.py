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
    elif t == "Inline Method":
        r.update(inline_alignment(x, d, f.refactored_code or ""))
    return r


_INLINE_DESC = re.compile(r"\b(?P<m>[\w$]+)\((?P<mp>[^)]*)\) : .*? inlined to (?:\w+ )?(?P<c>[\w$]+)\((?P<cp>[^)]*)\)")


def _arity(params: str) -> int:
    """Số tham số trong chữ ký dạng RefactoringMiner `a A, b B` (không đếm dấu phẩy trong generic)."""
    params = params.strip()
    if not params:
        return 0
    depth = n = 0
    for ch in params:
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth -= 1
        elif ch == "," and depth == 0:
            n += 1
    return n + 1


def _call_arity(toks: list, open_i: int) -> int:
    close = jsrc.match_close(toks, open_i)
    if close == open_i + 1:
        return 0
    depth = 0
    n = 1
    for t in toks[open_i + 1:close]:
        if t.text in "([{":
            depth += 1
        elif t.text in ")]}":
            depth -= 1
        elif t.text == "<" and False:
            pass
        elif t.text == "," and depth == 0:
            n += 1
    return n


def _calls(code: str | None, name: str, arity: int | None = None) -> int:
    """Số lời gọi `name(` không định danh hoặc qua `this.`, có số đối số = arity (nếu cho)."""
    if not code:
        return 0
    toks = jsrc.tokenize(code)
    n = 0
    for i in range(len(toks) - 1):
        if toks[i].text != name or toks[i + 1].text != "(":
            continue
        prev = toks[i - 1] if i else None
        if prev is not None and prev.text == "." and not (i >= 2 and toks[i - 2].text == "this"):
            continue
        if prev is not None and (prev.kind == "id" and prev.text not in ("return", "throw", "else", "yield")
                                 or prev.text in (">", "]", "@")):
            continue  # khai báo method (đứng sau kiểu trả về), new X(...), annotation
        if arity is not None and _call_arity(toks, i + 1) != arity:
            continue
        n += 1
    return n


def _methods(code: str | None, name: str, arity: int | None = None) -> list[str]:
    """Nguyên văn mọi method/constructor tên `name` có `arity` tham số, theo thứ tự xuất hiện."""
    if not code:
        return []
    toks = jsrc.tokenize(code)
    out = []
    for i in range(1, len(toks) - 1):
        if toks[i].text != name or toks[i + 1].text != "(" or toks[i - 1].text in (".", "new", "="):
            continue
        close = jsrc.match_close(toks, i + 1)
        if close < 0:
            continue
        j = close + 1
        while j < len(toks) and toks[j].text not in ("{", ";", "}", "=", "(", ")"):
            j += 1
        if j >= len(toks) or toks[j].text != "{":
            continue
        if arity is not None and len(jsrc.split_params(toks, i + 1, close)) != arity:
            continue
        k = i - 1
        while k >= 0 and toks[k].text not in (";", "}", "{"):
            k -= 1
        out.append(code[toks[k + 1].start:toks[jsrc.match_close(toks, j)].end])
    return out


def _find_method(code: str | None, name: str, arity: int | None = None, prefer: str = "") -> str | None:
    """Method `name`/`arity`; khi có nhiều overload cùng số tham số, chọn bản chứa chuỗi `prefer` (vd kiểu tham số)."""
    ms = _methods(code, name, arity)
    if prefer:
        hit = [m for m in ms if prefer in m.split("{", 1)[0]]
        if hit:
            return hit[0]
    return ms[0] if ms else None


def _first_param_type(params: str) -> str:
    """`m ASTMethodCallExpression, x String` -> `ASTMethodCallExpression` (kiểu tham số đầu theo cú pháp RM)."""
    p = params.split(",", 1)[0].strip().split(" ", 1)
    return p[1].strip() if len(p) == 2 else ""


def inline_alignment(x: dict, d: bench.DevDecision, out_class: str) -> dict:
    """AS cho Inline Method (SiteMatch). Quyết định của Inline là inline vào method nào: developer inline vào
    `d.inline_into`. Method được tìm theo tên và số tham số (lấy từ mô tả của RefactoringMiner) để phân biệt
    overload. Đầu ra khớp khi đủ ba điều kiện:
      (1) method bị inline (đúng số tham số) không còn được khai báo trong lớp đầu ra;
      (2) method nhận của developer có trong lớp đầu ra và không còn gọi method bị inline;
      (3) nếu ở commit trước method nhận không gọi trực tiếp method bị inline (method nhận mới tạo, hoặc gọi
          gián tiếp), thân method nhận ở đầu ra phải giống của developer: Jaccard câu lệnh >= 0,8.
    Kiểm trên chính lời giải của developer: 71/71 bài khớp; lớp chưa sửa: 0/71."""
    r: dict = {"inline_into": d.inline_into}
    m = _INLINE_DESC.search(x["description"].split("\t", 1)[-1])
    if not m or not d.inline_into:
        r["aligned"] = None
        return r
    name, ar = m.group("m"), _arity(m.group("mp"))
    cname, car = m.group("c"), _arity(m.group("cp"))
    before = x["sourceCodeBeforeForWhole"]
    dev_after = x.get("sourceCodeAfterForWhole", "")
    ptype = _first_param_type(m.group("cp"))  # phân biệt overload cùng tên, cùng số tham số
    cb = _find_method(before, cname, car, ptype)
    co = _find_method(out_class, cname, car, ptype)
    cd = _find_method(dev_after, cname, car, ptype) or x.get("sourceCodeAfterRefactoring")
    # (1) số khai báo `name`/`ar` giảm (đúng cả khi method nhận là overload cùng tên với method bị inline)
    r["inlined_method_removed"] = len(_methods(out_class, name, ar)) < len(_methods(before, name, ar))
    r["caller_present"] = co is not None
    n_before, n_out = _calls(cb, name, ar), _calls(co, name, ar)
    r["caller_called_before"] = n_before > 0
    # (2) số lời gọi trong method nhận giảm (còn lại có thể là lời gọi tới method khác cùng tên, vd assertEquals)
    r["site_match"] = co is not None and (n_out < n_before if n_before else True)
    if co and cd:
        r["caller_jaccard"] = jaccard(statements(_body(co)), statements(_body(cd)))
    ok = r["inlined_method_removed"] and r["site_match"]
    if ok and not r["caller_called_before"]:
        ok = r.get("caller_jaccard", 0) >= 0.8
    r["aligned"] = bool(ok)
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
