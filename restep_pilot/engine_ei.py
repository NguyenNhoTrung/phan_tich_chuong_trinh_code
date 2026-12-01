"""Engine tất định cho Extract Method và Inline Method (thêm 25/11/2026), cùng phong cách với engine Move.

Extract Method: quyết định = đoạn câu lệnh liên tiếp nào được tách + tên method mới; thực thi = tách đoạn đó
thành method `private` (thêm `static` nếu method gốc static) đặt ngay sau method gốc, chỗ cũ thay bằng lời gọi.
  - biến cục bộ/tham số khai báo trước đoạn và được dùng trong đoạn -> tham số của method mới;
  - tối đa một biến được gán/khai báo trong đoạn và dùng sau đoạn -> giá trị trả về;
  - đoạn chứa `return`, hoặc `break`/`continue` thoát khỏi đoạn, bị từ chối (precondition).
  Đầu ra theo đúng giao ước prompt của benchmark: khối cuối = method gốc đã sửa + method mới.

Inline Method: quyết định gần như không có (method cần inline đã cho trong đề, developer inline vào mọi chỗ gọi
rồi xóa method). Engine thay mọi lời gọi trong lớp bằng thân method rồi xóa khai báo. Hỗ trợ ba dạng thân:
  - `{ return EXPR; }`: thay lời gọi bằng `(EXPR)` ở bất kỳ ngữ cảnh biểu thức nào;
  - method void không có `return` giữa chừng: chỉ tại câu lệnh `m(args);`;
  - nhiều câu lệnh kết thúc bằng `return EXPR;` duy nhất: tại `T v = m(args);`, `v = m(args);`, `return m(args);`,
    `m(args);`.
  Đầu ra là cả lớp (giao ước Inline của benchmark).

Mọi chỗ không chắc trả về lý do từ chối hoặc cờ rủi ro; bước compile + test của harness quyết định cuối cùng.
"""
from __future__ import annotations

import re
import textwrap
from dataclasses import dataclass, field

from . import bench
from . import jsrc
from .engine import EngineResult, build_source_ctx
from .harness import Fields

BLOCK_KW = {"if", "for", "while", "do", "try", "switch", "synchronized"}
CONT_KW = {"else", "catch", "finally"}
TYPE_DECL_KW = {"class", "interface", "enum", "record"}


# --------------------------------------------------------------------------- tách câu lệnh

def _skip_group(toks, i: int) -> int:
    """toks[i] là ( [ hoặc {: trả về chỉ số token đóng."""
    j = jsrc.match_close(toks, i)
    return j if j >= 0 else len(toks) - 1


def block_statements(toks, open_i: int, close_i: int) -> list[tuple[int, int]]:
    """Các câu lệnh nằm trực tiếp trong khối {open_i ... close_i}: danh sách (token đầu, token cuối)."""
    out = []
    i = open_i + 1
    while i < close_i:
        a = i
        first = toks[i].text
        if first == ";":
            i += 1
            continue
        if first == "{":
            j = _skip_group(toks, i)
            out.append((a, j))
            i = j + 1
            continue
        compound = first in BLOCK_KW or (toks[i].kind == "id" and i + 1 < close_i and toks[i + 1].text == ":"
                                         and first not in jsrc.KEYWORDS)
        local_type = first in TYPE_DECL_KW
        j = i
        end = None
        while j < close_i:
            tx = toks[j].text
            if tx in ("(", "["):
                j = _skip_group(toks, j) + 1
                continue
            if tx == "{":
                k = _skip_group(toks, j)
                if compound or local_type:
                    nxt = toks[k + 1].text if k + 1 < close_i else ""
                    if local_type:
                        end = k
                        break
                    if nxt in CONT_KW or (first == "do" and nxt == "while"):
                        j = k + 1
                        continue
                    end = k
                    break
                j = k + 1
                continue
            if tx == ";":
                nxt = toks[j + 1].text if j + 1 < close_i else ""
                if compound and nxt == "else":
                    j += 1
                    continue
                end = j
                break
            j += 1
        if end is None:
            end = close_i - 1
        out.append((a, end))
        i = end + 1
    return out


def _nested_blocks(toks, a: int, b: int) -> list[tuple[int, int]]:
    """Khối thân của câu lệnh ghép (if/for/while/try/...): các '{' ở mức 0 trong câu lệnh. Bỏ switch (nhãn case)."""
    if toks[a].text == "switch":
        return []
    out = []
    j = a
    if toks[a].text == "{":
        return [(a, b)]
    while j <= b:
        tx = toks[j].text
        if tx in ("(", "["):
            j = _skip_group(toks, j) + 1
            continue
        if tx == "{":
            k = _skip_group(toks, j)
            out.append((j, k))
            j = k + 1
            continue
        j += 1
    return out


# --------------------------------------------------------------------------- khai báo biến và luồng dữ liệu

@dataclass
class Decl:
    name: str
    type: str
    idx: int  # token khai báo tên
    scope_end: int  # token cuối còn thấy biến
    is_param: bool = False


def _enclosing_close(toks, i: int, lo: int, hi: int) -> int:
    """'}' của khối nhỏ nhất (trong [lo, hi]) chứa token i."""
    d = 0
    for j in range(i, hi + 1):
        if toks[j].text == "{":
            d += 1
        elif toks[j].text == "}":
            if d == 0:
                return j
            d -= 1
    return hi


def _parse_type_at(toks, i: int, hi: int) -> int:
    """Từ token i, đọc một kiểu (Foo, a.b.Foo<X>, int[], Map<K,V>[]); trả về chỉ số sau kiểu, hoặc -1."""
    if i > hi or toks[i].kind != "id" or toks[i].text in jsrc.KEYWORDS - {"int", "long", "short", "byte", "char",
                                                                          "boolean", "float", "double", "var"}:
        return -1
    j = i + 1
    while j + 1 <= hi and toks[j].text == "." and toks[j + 1].kind == "id":
        j += 2
    if j <= hi and toks[j].text == "<":
        j = jsrc.skip_generic(toks, j)
    while j + 1 <= hi and toks[j].text == "[" and toks[j + 1].text == "]":
        j += 2
    return j


def collect_decls(m: jsrc.MethodInfo) -> list[Decl]:
    t = m.toks
    lo, hi = m.body_open, m.body_close
    decls = [Decl(nm, ty.replace("...", "[]"), lo, hi, True) for ty, nm, _ in m.params]  # varargs -> mảng
    i = lo + 1
    while i < hi:
        prev = t[i - 1].text
        # khai báo ở đầu câu lệnh, trong header for(...), catch(...), try(...)
        if prev in ("{", "}", ";", "(") or prev == ")" and False:
            k = i
            while k < hi and (t[k].text in ("final",) or t[k].text == "@"):
                k = jsrc.skip_annotation(t, k) if t[k].text == "@" else k + 1
            j = _parse_type_at(t, k, hi)
            if j > 0 and j < hi and t[j].kind == "id" and t[j].text not in jsrc.KEYWORDS \
                    and j + 1 <= hi and t[j + 1].text in ("=", ";", ",", ":", ")"):
                ty = jsrc._join(t[k:j])
                in_header = prev == "("
                scope = _enclosing_close(t, j, lo, hi)
                if in_header:  # for (T x : ...) / catch (T e) / try (T r = ...): tới hết câu lệnh ghép
                    op = i - 1
                    cl = jsrc.match_close(t, op)
                    nb = cl + 1
                    if nb < hi and t[nb].text == "{":
                        scope = _skip_group(t, nb)
                decls.append(Decl(t[j].text, ty, j, scope))
                # nhiều biến trên một dòng: int a = 1, b = 2;
                q = j + 1
                while q < hi and not in_header:
                    tx = t[q].text
                    if tx in ("(", "[", "{"):
                        q = _skip_group(t, q) + 1
                        continue
                    if tx == ";":
                        break
                    if tx == "," and q + 1 < hi and t[q + 1].kind == "id" and q + 2 < hi \
                            and t[q + 2].text in ("=", ";", ","):
                        decls.append(Decl(t[q + 1].text, ty, q + 1, scope))
                    q += 1
        # tham số lambda: x -> ..., (a, b) -> ...
        if t[i].text == "->":
            if t[i - 1].kind == "id":
                decls.append(Decl(t[i - 1].text, "var", i - 1, _lambda_end(t, i, hi)))
            elif t[i - 1].text == ")":
                op = _open_of(t, i - 1)
                for q in range(op + 1, i - 1):
                    if t[q].kind == "id" and t[q + 1].text in (",", ")"):
                        decls.append(Decl(t[q].text, "var", q, _lambda_end(t, i, hi)))
        # pattern matching: x instanceof Foo f
        if t[i].text == "instanceof":
            j = _parse_type_at(t, i + 1, hi)
            if j > 0 and j < hi and t[j].kind == "id" and t[j].text not in jsrc.KEYWORDS:
                decls.append(Decl(t[j].text, jsrc._join(t[i + 1:j]), j, _enclosing_close(t, j, lo, hi)))
        i += 1
    return decls


def _open_of(t, close_i: int) -> int:
    d = 0
    for j in range(close_i, -1, -1):
        if t[j].text == ")":
            d += 1
        elif t[j].text == "(":
            d -= 1
            if d == 0:
                return j
    return 0


def _lambda_end(t, arrow: int, hi: int) -> int:
    j = arrow + 1
    if j < hi and t[j].text == "{":
        return _skip_group(t, j)
    d = 0
    while j < hi:
        tx = t[j].text
        if tx in "([{":
            d += 1
        elif tx in ")]}":
            if d == 0:
                return j - 1
            d -= 1
        elif tx in (",", ";") and d == 0:
            return j - 1
        j += 1
    return hi


def _resolve(decls: list[Decl], name: str, idx: int) -> Decl | None:
    best = None
    for d in decls:
        if d.name == name and d.idx <= idx <= d.scope_end and (best is None or d.idx > best.idx):
            best = d
    return best


def _var_tokens(t, a: int, b: int):
    """Token tên biến (không phải sau '.', '::', không phải lời gọi method, không phải kiểu khai báo)."""
    for i in range(a, b + 1):
        tk = t[i]
        if tk.kind != "id" or tk.text in jsrc.KEYWORDS:
            continue
        prev = t[i - 1].text if i else ""
        nxt = t[i + 1].text if i + 1 < len(t) else ""
        if prev in (".", "::", "@") or nxt == "(":
            continue
        yield i


def _is_write(t, i: int) -> bool:
    nxt = t[i + 1].text if i + 1 < len(t) else ""
    prev = t[i - 1].text if i else ""
    if nxt in jsrc.ASSIGN_OPS and not (nxt == "=" and i + 2 < len(t) and t[i + 2].text == "="):
        return True
    return nxt in ("++", "--") or prev in ("++", "--")


def _special_braces(t, a: int, b: int) -> list[tuple[int, int]]:
    """Khoảng token của thân lambda và lớp vô danh trong [a, b] (return/break bên trong không thoát đoạn)."""
    out = []
    for j in range(a, b + 1):
        if t[j].text != "{":
            continue
        prev = t[j - 1].text
        if prev == "->":
            out.append((j, _skip_group(t, j)))
        elif prev == ")":
            op = _open_of(t, j - 1)
            k = op - 1
            while k > a and (t[k].kind == "id" or t[k].text in (".", "<", ">", ",")):
                k -= 1
            if t[k + 1].text == "new" or t[k].text == "new":
                out.append((j, _skip_group(t, j)))
    return out


# --------------------------------------------------------------------------- Extract Method

@dataclass
class Fragment:
    """Một đoạn câu lệnh liên tiếp trong cùng khối. Chỉ số token tính trong MethodInfo.toks."""
    a: int
    b: int
    n_stmts: int
    inputs: list = field(default_factory=list)  # [(name, type)]
    output: tuple | None = None  # (name, type, declared_inside)
    reason: str = ""  # lý do không khả thi ("" = khả thi)
    tail: bool = False  # đoạn kết thúc thân method: được chứa return, lời gọi thành `return m(...)`
    score: float = 0.0
    text: str = ""
    lines: tuple = (0, 0)  # dòng đầu/cuối (1-based) trong method gốc
    leading_comment: str = ""

    @property
    def ok(self) -> bool:
        return not self.reason


def _analyze(m: jsrc.MethodInfo, decls: list[Decl], a: int, b: int, tail: bool = False) -> Fragment:
    t = m.toks
    fr = Fragment(a, b, 0, tail=tail)
    special = _special_braces(t, a, b)
    in_special = lambda i: any(s <= i <= e for s, e in special)  # noqa: E731
    texts = [tk.text for tk in t[a:b + 1]]
    for i in range(a, b + 1):
        tx = t[i].text
        if tx == "return" and not in_special(i) and not tail:
            fr.reason = "contains_return"
            return fr
        if tx in ("break", "continue") and not in_special(i):
            if not any(k in texts for k in ("for", "while", "do", "switch")):
                fr.reason = f"contains_{tx}"
                return fr
        if tx in ("this", "super") and i + 1 < len(t) and t[i + 1].text == "(":
            fr.reason = "ctor_call"
            return fr
        if tx == "yield":
            fr.reason = "contains_yield"
            return fr
    if not tail:
        # câu lệnh cuối của đoạn là `throw ...;`: sau khi tách, chỗ gọi lại "chạy tiếp được" -> đổi luồng điều khiển
        k = b - 1
        while k > a and t[k].text not in (";", "{", "}"):
            k -= 1
        if t[k + 1 if k > a else a].text == "throw":
            fr.reason = "ends_with_throw"
            return fr
    inputs: dict[str, str] = {}
    written_outside: set[str] = set()
    for i in _var_tokens(t, a, b):
        d = _resolve(decls, t[i].text, i)
        if d is None:
            continue  # field, hằng, tên kiểu
        if d.idx < a or d.idx > b:
            if d.idx < a:
                inputs.setdefault(d.name, d.type)
                if _is_write(t, i):
                    written_outside.add(d.name)
    outs = []
    hi = m.body_close
    for d in decls:
        declared_in = a <= d.idx <= b
        if not declared_in and d.name not in written_outside:
            continue
        if not declared_in and not (d.idx < a <= d.scope_end):
            continue
        used_after = any(t[i].text == d.name and _resolve(decls, d.name, i) is d for i in _var_tokens(t, b + 1, min(d.scope_end, hi)))
        if used_after:
            outs.append((d.name, d.type, declared_in))
    if tail:
        outs = []  # không còn gì sau đoạn
    if len(outs) > 1:
        fr.reason = "multiple_outputs"
        return fr
    for nm, ty in inputs.items():
        if ty == "var":
            fr.reason = "input_type_unknown"
            return fr
    if outs and outs[0][1] == "var":
        fr.reason = "output_type_unknown"
        return fr
    fr.inputs = list(inputs.items())
    fr.output = outs[0] if outs else None
    return fr


def extract_candidates(x: dict, max_window: int = 25, max_frags: int = 4000) -> list[Fragment]:
    """Mọi đoạn câu lệnh liên tiếp (trong thân method và các khối lồng), đã phân tích và xếp hạng heuristic.
    Đoạn khả thi xếp trước. Không gồm toàn bộ thân method."""
    m = jsrc.parse_method(x["sourceCodeBeforeRefactoring"])
    if m is None:
        return []
    t = m.toks
    decls = collect_decls(m)
    body_tokens = max(1, m.body_close - m.body_open - 1)
    blocks = [(m.body_open, m.body_close)]
    frags: list[Fragment] = []
    k = 0
    while k < len(blocks):
        oa, ob = blocks[k]
        k += 1
        stmts = block_statements(t, oa, ob)
        for sa, sb in stmts:
            if t[sa].text in BLOCK_KW or t[sa].text == "{":  # không đi vào lambda / lớp vô danh / khởi tạo mảng
                blocks.extend(_nested_blocks(t, sa, sb))
        for i in range(len(stmts)):
            for j in range(i, min(len(stmts), i + max_window)):
                if (oa, ob) == (m.body_open, m.body_close) and i == 0 and j == len(stmts) - 1:
                    continue  # toàn bộ thân
                a, b = stmts[i][0], stmts[j][1]
                if b - a + 1 < 6:
                    continue
                is_body = (oa, ob) == (m.body_open, m.body_close)
                fr = _analyze(m, decls, a, b, tail=is_body and j == len(stmts) - 1)
                fr.n_stmts = j - i + 1
                frags.append(fr)
                if len(frags) >= max_frags:
                    break
    src = m.src
    for fr in frags:
        fr.text = src[t[fr.a].start:t[fr.b].end]
        fr.lines = (src.count("\n", 0, t[fr.a].start) + 1, src.count("\n", 0, t[fr.b].end) + 1)
        gap = src[t[fr.a - 1].end:t[fr.a].start]
        cm = re.search(r"(//[^\n]*|/\*.*?\*/)\s*$", gap, re.S)
        fr.leading_comment = cm.group(1) if cm else ""
        frac = (fr.b - fr.a + 1) / body_tokens
        size = 1 - min(1.0, abs(frac - 0.35) * 2)
        single = 1.0 if fr.n_stmts == 1 and t[fr.a].text in BLOCK_KW else 0.0
        fr.score = (2.0 * bool(fr.leading_comment) + 1.5 * single + 2.0 * size - 0.4 * len(fr.inputs)
                    + 0.5 * (fr.output is not None) + (0.0 if fr.ok else -100.0))
    frags.sort(key=lambda f: (-f.score, f.a, -f.b))
    return frags


def gold_fragment(x: dict, frags: list[Fragment], d: bench.DevDecision) -> tuple[Fragment | None, float]:
    """Đoạn ứng viên gần nhất với đoạn developer đã tách (Jaccard câu lệnh như metrics.alignment)."""
    from . import metrics
    if not d.extracted_code:
        return None, 0.0
    body = metrics.statements(metrics._body(x["sourceCodeBeforeRefactoring"]))
    gold = metrics.statements(metrics._body(d.extracted_code)) & body
    if not gold:
        return None, 0.0
    best, bj = None, 0.0
    for fr in frags:
        j = metrics.jaccard(metrics.statements(fr.text), gold)
        if j > bj or (j == bj and best is not None and fr.ok and not best.ok):
            best, bj = fr, j
    return best, bj


def _camel(words: list[str]) -> str:
    w = [re.sub(r"[^A-Za-z0-9]", "", s) for s in words]
    w = [s for s in w if s]
    if not w:
        return ""
    s = w[0].lower() + "".join(p[:1].upper() + p[1:].lower() for p in w[1:])
    return s if s[:1].isalpha() else "extracted" + s[:1].upper() + s[1:]


def heuristic_name(fr: Fragment) -> str:
    if fr.leading_comment:
        words = re.findall(r"[A-Za-z]+", fr.leading_comment)[:4]
        nm = _camel(words)
        if nm and nm not in jsrc.KEYWORDS:
            return nm
    calls = re.findall(r"\b([a-z]\w*)\s*\(", fr.text)
    calls = [c for c in calls if c not in jsrc.KEYWORDS]
    return "extracted" + (calls[0][:1].upper() + calls[0][1:] if calls else "Block")


def _unique_name(x: dict, name: str, arity: int) -> str:
    ctx, _ = build_source_ctx(x)
    taken = set()
    if ctx is not None:
        for mb in jsrc.members_of(ctx.toks, ctx.td):
            if mb.kind == "method":
                taken.add((mb.name, mb.arity))
    base, k = name, 1
    while (name, arity) in taken or name in jsrc.KEYWORDS:
        k += 1
        name = f"{base}{k}"
    return name


def sd_extract(x: dict, fr: Fragment, name: str) -> EngineResult:
    if not fr.ok:
        return EngineResult(False, reason=fr.reason)
    if not re.fullmatch(r"[A-Za-z_$][\w$]*", name or "") or name in jsrc.KEYWORDS:
        return EngineResult(False, reason="invalid_name")
    m = jsrc.parse_method(x["sourceCodeBeforeRefactoring"])
    if m is None:
        return EngineResult(False, reason="cannot parse source method")
    t = m.toks
    flags: set[str] = set()
    if m.name == x["classNameBefore"].split(".")[-1].split("$")[-1]:
        flags.add("in_constructor")
    name = _unique_name(x, name, len(fr.inputs))
    src = m.src
    line_start = src.rfind("\n", 0, t[fr.a].start) + 1
    indent = re.match(r"[ \t]*", src[line_start:]).group(0)
    hdr_line = src.rfind("\n", 0, t[m.name_idx].start) + 1
    m_indent = re.match(r"[ \t]*", src[hdr_line:]).group(0) or "    "
    args = ", ".join(nm for nm, _ in fr.inputs)
    params = ", ".join(f"{ty} {nm}" for nm, ty in fr.inputs)
    out = fr.output
    call = f"{name}({args})"
    if fr.tail:
        call_stmt = f"{call};" if m.return_type == "void" else f"return {call};"
        ret_ty = m.return_type
        ret_stmt = ""
    elif out is None:
        call_stmt = f"{call};"
        ret_ty = "void"
        ret_stmt = ""
    elif out[2]:  # khai báo trong đoạn, dùng sau đoạn
        call_stmt = f"{out[1]} {out[0]} = {call};"
        ret_ty = out[1]
        ret_stmt = f"\n{indent}return {out[0]};"
    else:
        call_stmt = f"{out[0]} = {call};"
        ret_ty = out[1]
        ret_stmt = f"\n{indent}return {out[0]};"
        if out[0] not in dict(fr.inputs):
            flags.add("output_not_read")
    used = {tk.text for tk in t[fr.a:fr.b + 1]} | {tk.text for _, ty in fr.inputs for tk in jsrc.tokenize(ty)}
    tps = ""
    if m.type_params:
        names = [p.strip().split()[0] for p in m.type_params.strip("<>").split(",") if p.strip()]
        if any(n in used for n in names):
            tps = m.type_params + " "
    if any(tx in ("try",) for tx in (tk.text for tk in t[m.body_open:fr.a])):
        flags.add("maybe_inside_try")
    static = "static " if m.is_static else ""
    throws = f" {m.throws}" if m.throws else ""
    new_method = (f"{m_indent}private {static}{tps}{ret_ty} {name}({params}){throws} {{\n"
                  f"{indent}{fr.text}{ret_stmt}\n{m_indent}}}")
    refactored = src[:t[fr.a].start] + call_stmt + src[t[fr.b].end:]
    code = refactored.rstrip() + "\n\n" + new_method
    return EngineResult(True, Fields("extract", refactored_code=code), flags=flags)


# --------------------------------------------------------------------------- Inline Method

@dataclass
class _Body:
    form: str  # expr | void | tail
    stmts_text: str  # các câu lệnh trước return cuối (tail) hoặc toàn bộ (void)
    expr: str  # biểu thức trả về (expr/tail)


def _inline_body(m: jsrc.MethodInfo) -> tuple[_Body | None, str]:
    t = m.toks
    a, b = m.body_open, m.body_close
    special = _special_braces(t, a + 1, b - 1)
    in_special = lambda i: any(s <= i <= e for s, e in special)  # noqa: E731
    rets = [i for i in range(a + 1, b) if t[i].text == "return" and not in_special(i)]
    stmts = block_statements(t, a, b)
    src = m.src
    if m.return_type == "void":
        if rets and not (len(rets) == 1 and stmts and stmts[-1][0] == rets[0] and t[rets[0] + 1].text == ";"):
            return None, "void_with_return"
        last = stmts[-1][0] - 1 if rets else b - 1
        body = src[t[a].end:t[last].end] if last > a else ""
        return _Body("void", body.strip("\n").rstrip(), ""), ""
    if len(rets) != 1 or not stmts or stmts[-1][0] != rets[0]:
        return None, "complex_returns"
    r = rets[0]
    expr = src[t[r + 1].start:t[stmts[-1][1] - 1].end]
    before = src[t[a].end:t[r - 1].end] if r - 1 > a else ""
    if len(stmts) == 1:
        return _Body("expr", "", expr), ""
    return _Body("tail", before.strip("\n").rstrip(), expr), ""


def _replace_ids(text: str, mapping: dict[str, str]) -> str:
    if not mapping:
        return text
    toks = jsrc.tokenize(text)
    out = text
    for tk in reversed(toks):
        if tk.kind == "id" and tk.text in mapping:
            prev_i = toks.index(tk) - 1
            if prev_i >= 0 and toks[prev_i].text in (".", "::"):
                continue
            nxt_i = prev_i + 2
            if nxt_i < len(toks) and toks[nxt_i].text == "(":
                continue  # lời gọi method trùng tên biến
            out = out[:tk.start] + mapping[tk.text] + out[tk.end:]
    return out


_SIMPLE_ARG = re.compile(r"\s*(?:[A-Za-z_$][\w$]*(?:\s*\.\s*[A-Za-z_$][\w$]*)*|\d[\w.]*|\"(?:\\.|[^\"\\])*\"|'[^']+'"
                         r"|true|false|null)\s*")


def sd_inline(x: dict) -> EngineResult:
    cls = x["sourceCodeBeforeForWhole"]
    msrc = x["sourceCodeBeforeRefactoring"]
    pos = cls.find(msrc)
    if pos < 0:
        return EngineResult(False, reason="method text not found in class")
    m = jsrc.parse_method(msrc)
    if m is None:
        return EngineResult(False, reason="cannot parse method")
    flags: set[str] = set()
    if any(an.startswith("@Override") for an in m.annotations):
        return EngineResult(False, reason="overrides")
    if {"abstract", "native"} & m.modifiers:
        return EngineResult(False, reason="abstract")
    if any(va for _, _, va in m.params):
        return EngineResult(False, reason="varargs")
    if m.type_params:
        return EngineResult(False, reason="generic_method")
    name, arity = m.name, len(m.params)
    if any(tk.text == name and i + 1 < len(m.toks) and m.toks[i + 1].text == "(" for i, tk in
           enumerate(m.toks[m.body_open:], m.body_open)):
        return EngineResult(False, reason="recursive")
    body, why = _inline_body(m)
    if body is None:
        return EngineResult(False, reason=why)
    if "private" not in m.modifiers:
        flags.add("non_private_removed")
    from .metrics import _call_arity
    ct = jsrc.tokenize(cls)
    m_lo, m_hi = pos, pos + len(msrc)
    sites = []
    for i in range(1, len(ct) - 1):
        tk = ct[i]
        if tk.text != name or ct[i + 1].text != "(" or m_lo <= tk.start < m_hi:
            continue
        prev = ct[i - 1]
        if prev.text == "::":
            return EngineResult(False, reason="method_reference")
        if prev.text == "." and not (ct[i - 2].text == "this"):
            continue  # gọi trên đối tượng khác (có thể là method khác cùng tên)
        if prev.kind == "id" and prev.text not in ("return", "throw", "else", "yield") or prev.text in (">", "]", "@"):
            continue  # khai báo method khác cùng tên
        if _call_arity(ct, i + 1) != arity:
            continue
        sites.append(i)
    # Tên có thể trùng method khác (lớp có extends, static import tên này, hoặc overload cùng số tham số trong lớp):
    # chỉ giữ chỗ gọi mà kiểu đối số đoán được không mâu thuẫn với kiểu tham số (vd assertEquals của JUnit).
    overloads = sum(1 for k in range(1, len(ct) - 1) if ct[k].text == name and ct[k + 1].text == "("
                    and (ct[k - 1].kind == "id" and ct[k - 1].text not in ("return", "throw", "else", "new")
                         or ct[k - 1].text in (">", "]"))
                    and _call_arity(ct, k + 1) == arity)
    ambiguous = (overloads > 1 or re.search(rf"import\s+static\s+[\w.]+\.(?:{re.escape(name)}|\*)\s*;", cls)
                 or re.search(r"\bclass\s+\w+(?:<[^{]*?>)?\s+extends\b", cls))
    if ambiguous:
        flags.add("name_ambiguous")
        ptys = [ty for ty, _, _ in m.params]
        kept = []
        for i in sites:
            op = i + 1
            spans = _arg_spans(ct, op, jsrc.match_close(ct, op))
            argt = [_arg_type(cls[ct[a].start:ct[b].end], cls, ct[i].start) for a, b in spans]
            if all(_compatible(at, pt) for at, pt in zip(argt, ptys)):
                kept.append(i)
        sites = kept
    # lời gọi lồng trong đối số của lời gọi khác: không hỗ trợ
    ranges = [(i, jsrc.match_close(ct, i + 1)) for i in sites]
    if any(a < i <= b for i in sites for a, b in ranges if a != i):
        return EngineResult(False, reason="nested_calls", flags=flags)
    if any(ct[i - 1].text == "::" and ct[i].text == name for i in range(1, len(ct))):
        return EngineResult(False, reason="method_reference")
    if not sites:
        return EngineResult(False, reason="no_call_site")
    pnames = [nm for _, nm, _ in m.params]
    ptypes = [ty for ty, _, _ in m.params]
    btoks = m.toks[m.body_open:m.body_close + 1]
    written = {tk.text for k, tk in enumerate(btoks) if tk.kind == "id" and _is_write(btoks, k)}
    # tên cục bộ của thân bị inline trùng với bất kỳ định danh nào khác trong lớp -> đổi tên
    m_locals = jsrc.local_names(m) - set(pnames)
    class_ids = {tk.text for tk in ct if not (m_lo <= tk.start < m_hi) and tk.kind == "id"}
    rename = {}
    for nm in m_locals:
        if nm in class_ids:
            k, new = 1, f"{nm}Inlined"
            while new in class_ids or new in m_locals:
                k += 1
                new = f"{nm}Inlined{k}"
            rename[nm] = new
    edits: list[tuple[int, int, str]] = []
    for i in sites:
        op = i + 1
        cl = jsrc.match_close(ct, op)
        arg_spans = _arg_spans(ct, op, cl)
        args = [cls[ct[s].start:ct[e].end] if s <= e else "" for s, e in arg_spans]
        call_start = ct[i - 2].start if ct[i - 1].text == "." else ct[i].start
        call_end = ct[cl].end
        st, st_kind, lhs = _statement_of(ct, i, cl, cls)
        mapping = dict(rename)
        decls = []
        ok_simple = True
        for p, ty, a in zip(pnames, ptypes, args):
            if _SIMPLE_ARG.fullmatch(a) and p not in written:
                mapping[p] = a.strip()
            else:
                ok_simple = False
                if body.form == "expr" and st_kind is None:
                    uses = sum(1 for tk in btoks if tk.kind == "id" and tk.text == p)
                    if uses <= 1 and p not in written:
                        mapping[p] = f"({a.strip()})"
                        continue
                    return EngineResult(False, reason="complex_arg_in_expression", flags=flags)
                pn = p if p not in class_ids else f"{p}Inlined"
                mapping[p] = pn
                decls.append(f"{ty} {pn} = {a.strip()};")
        expr = _replace_ids(body.expr, mapping) if body.expr else ""
        if body.form == "expr" and not decls:
            edits.append((call_start, call_end, f"({expr.strip()})" if not _SIMPLE_ARG.fullmatch(expr) else expr.strip()))
            continue
        if st_kind is None:
            return EngineResult(False, reason="call_not_in_statement", flags=flags)
        if body.form == "void" and st_kind != "expr_stmt":
            return EngineResult(False, reason="void_in_expression", flags=flags)
        s_tok, e_tok = st
        line_start = cls.rfind("\n", 0, ct[s_tok].start) + 1
        indent = re.match(r"[ \t]*", cls[line_start:]).group(0)
        inner = indent + "    "
        stmts_txt = _replace_ids(body.stmts_text, mapping) if body.stmts_text else ""
        lines = [inner + d for d in decls]
        if stmts_txt.strip():
            ded = textwrap.dedent(stmts_txt.strip("\n"))
            lines += [inner + ln if ln.strip() else "" for ln in ded.split("\n")]
        # Có câu lệnh/biến tạm đi kèm -> bọc trong khối riêng để nhiều lần inline vào cùng method không trùng tên biến.
        wrap = bool(lines)
        head = ""
        if body.form in ("expr", "tail"):
            ex = expr.strip()
            if st_kind == "expr_stmt":
                if ex.endswith(")") or "=" in ex:
                    lines.append(inner + ex + ";")
            elif st_kind == "return":
                lines.append(inner + f"return {ex};")
            elif st_kind == "assign":
                lines.append(inner + f"{lhs} = {ex};")
            elif st_kind == "decl":
                if wrap:  # khai báo ở ngoài khối để còn thấy sau đó; gán trong khối (hợp lệ cả với final)
                    head = f"{lhs};\n{indent}"
                    lines.append(inner + f"{_last_id(lhs)} = {ex};")
                else:
                    lines.append(inner + f"{lhs} = {ex};")
        braceless = ct[s_tok - 1].text in (")", "else", "->")
        if wrap or braceless:
            text = head + "{\n" + "\n".join(lines) + "\n" + indent + "}"
            if braceless and head:
                return EngineResult(False, reason="decl_in_braceless_context", flags=flags)
        else:
            text = "\n".join(ln.strip() for ln in lines)
        edits.append((ct[s_tok].start, ct[e_tok].end, text))
    out = cls
    for s, e, rep in sorted(edits, key=lambda z: z[0], reverse=True):
        out = out[:s] + rep + out[e:]
    # xóa khai báo method (kèm javadoc/annotation trong sourceCodeBeforeRefactoring) và dòng trống thừa
    p2 = out.find(msrc)
    if p2 < 0:
        return EngineResult(False, reason="method text changed during inline", flags=flags)
    ls = out.rfind("\n", 0, p2) + 1
    if out[ls:p2].strip() == "":
        p2 = ls
    end = p2 + len(msrc) if p2 != ls else out.find(msrc, ls) + len(msrc)
    while end < len(out) and out[end] in " \t":
        end += 1
    if end < len(out) and out[end] == "\n":
        end += 1
    out = out[:p2] + out[end:]
    out = re.sub(r"\n[ \t]*\n[ \t]*\n+", "\n\n", out)
    if len(sites) > 1:
        flags.add(f"sites_{len(sites)}")
    return EngineResult(True, Fields("inline", refactored_code=out), flags=flags)


_PRIM = {"int": "Integer", "long": "Long", "short": "Short", "byte": "Byte", "char": "Character",
         "boolean": "Boolean", "float": "Float", "double": "Double"}


def _norm_type(ty: str) -> str:
    ty = re.sub(r"<.*>", "", ty or "").replace(" ", "").replace("final", "")
    arr = ty.count("[]")
    base = ty.replace("[]", "").split(".")[-1]
    return base + "[]" * arr


def _arg_type(arg: str, cls: str, pos: int) -> str | None:
    """Kiểu của đối số nếu đoán chắc được (literal, new T, biến khai báo gần nhất trước vị trí gọi), không thì None."""
    a = arg.strip()
    cast = re.match(r"\(\s*([A-Za-z_$][\w$.]*(?:<[^()]*>)?(?:\[\])*)\s*\)\s*[\w$\"'(]", a)
    if cast:
        return cast.group(1)
    if re.fullmatch(r"-?\d+[lL]", a):
        return "long"
    if re.fullmatch(r"-?\d+", a):
        return "int"
    if re.fullmatch(r"-?\d*\.\d+[dD]?|-?\d+[dD]", a):
        return "double"
    if re.fullmatch(r"-?[\d.]+[fF]", a):
        return "float"
    if a.startswith('"'):
        return "String"
    if re.fullmatch(r"'.+'", a):
        return "char"
    if a in ("true", "false"):
        return "boolean"
    m = re.fullmatch(r"new\s+([\w.]+)\s*(?:<[^>]*>)?\s*(\[)?.*", a, re.S)
    if m:
        return m.group(1) + ("[]" if m.group(2) else "")
    if re.fullmatch(r"[A-Za-z_$][\w$]*", a):
        decls = list(re.finditer(rf"([\w$.]+(?:<[^;(){{}}]*?>)?(?:\[\])*)\s+{re.escape(a)}\s*[=;,:)]", cls[:pos]))
        if decls:
            ty = decls[-1].group(1)
            if ty not in ("return", "new", "throw", "else", "case"):
                return ty
    return None


def _compatible(arg_t: str | None, param_t: str) -> bool:
    if arg_t is None:
        return True
    a, p = _norm_type(arg_t), _norm_type(param_t)
    if a == p or p in ("Object", "T", "E", "K", "V") or len(p) == 1:
        return True
    if _PRIM.get(a) == p or _PRIM.get(p) == a:
        return True
    widen = {"int": {"long", "float", "double", "Long", "Double"}, "char": {"int", "long"}, "float": {"double"},
             "long": {"float", "double"}, "short": {"int", "long"}, "byte": {"short", "int", "long"}}
    if p in widen.get(a, ()):
        return True
    if a.endswith("[]") != p.endswith("[]"):
        return False
    if a in _PRIM or p in _PRIM:
        return False
    return True  # hai kiểu tham chiếu khác tên: có thể là lớp con, không loại


def _arg_spans(t, op: int, cl: int) -> list[tuple[int, int]]:
    if cl == op + 1:
        return []
    spans, s, d = [], op + 1, 0
    for j in range(op + 1, cl):
        tx = t[j].text
        if tx in "([{":
            d += 1
        elif tx in ")]}":
            d -= 1
        elif tx == "," and d == 0:
            spans.append((s, j - 1))
            s = j + 1
    spans.append((s, cl - 1))
    return spans


def _statement_of(t, i: int, cl: int, src: str = ""):
    """Câu lệnh chứa lời gọi tại token i nếu nó có một trong các dạng hỗ trợ.
    Trả về ((token đầu, token ';'), kiểu, vế trái) hoặc (None, None, None)."""
    if cl + 1 >= len(t) or t[cl + 1].text != ";":
        return None, None, None
    call_first = i - 2 if t[i - 1].text == "." else i
    k = call_first - 1
    while k >= 0 and t[k].text not in (";", "{", "}") and not (t[k].text == ")" and _ctrl_paren(t, k)) \
            and t[k].text not in ("else", "->"):
        k -= 1
    s = k + 1
    head = t[s:call_first]
    if not head:
        return (s, cl + 1), "expr_stmt", ""
    if len(head) == 1 and head[0].text == "return":
        return (s, cl + 1), "return", ""
    if head[-1].text == "=":
        lhs_toks = head[:-1]
        if not lhs_toks:
            return None, None, None
        lhs = src[lhs_toks[0].start:lhs_toks[-1].end]
        is_decl = (len(lhs_toks) >= 2 and lhs_toks[-1].kind == "id" and lhs_toks[-2].text not in (".", "]")
                   and (lhs_toks[-2].kind == "id" or lhs_toks[-2].text in (">", "]")))
        if lhs_toks[-1].kind == "id" and lhs_toks[-2:-1] and lhs_toks[-2].text == "]" and \
                len(lhs_toks) >= 3 and lhs_toks[-3].text == "[":
            is_decl = True  # int[] a = ...
        if is_decl:
            return (s, cl + 1), "decl", lhs
        return (s, cl + 1), "assign", lhs  # x = ..., this.f = ..., a[i] = ...
    return None, None, None


def _last_id(lhs: str) -> str:
    ids = re.findall(r"[A-Za-z_$][\w$]*", lhs)
    return ids[-1] if ids else lhs


def _ctrl_paren(t, k: int) -> bool:
    """t[k] == ')' đóng header của if/for/while (câu lệnh không ngoặc nhọn đứng sau)."""
    op = _open_of(t, k)
    return op > 0 and t[op - 1].text in ("if", "for", "while")
