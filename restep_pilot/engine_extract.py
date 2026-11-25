"""Engine tất định cho Extract Method (v5, 24/11).

Quyết định  = đoạn câu lệnh liên tiếp (cùng một khối) cần tách, cộng tên method mới.
Thực thi    = engine: tính tham số vào (biến cục bộ/tham số khai báo ngoài đoạn, được dùng trong đoạn), tối đa một
              giá trị ra (biến khai báo/gán trong đoạn và còn dùng sau đoạn), sinh method `private [static]` mới
              ngay sau method gốc và thay đoạn bằng lời gọi.
Precondition (không thỏa -> đoạn bị loại khỏi danh sách ứng viên):
  * không có return / break / continue / yield thoát ra khỏi đoạn (trừ khi đoạn là ĐUÔI của thân method: khi đó
    return được giữ nguyên và lời gọi thành `return m(...)`);
  * tối đa 1 giá trị ra; biến vào phải biết kiểu (không `var`, không tham số lambda không khai kiểu, không catch hợp);
  * biến ra khai báo ngoài đoạn phải đã có giá trị khởi tạo.
Đầu ra là đúng trường `refactored_code` của giao ước prompt Extract (method gốc đã sửa, theo sau là method mới),
nên được chấm bằng cùng harness với nhánh LLM.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import jsrc
from .harness import Fields

_CTRL = {"if", "for", "while", "do", "switch", "synchronized", "try"}


@dataclass
class Stmt:
    a: int  # token đầu
    b: int  # token cuối (bao gồm)
    kind: str  # simple | block | if | loop | switch | try | sync | decl | return | label
    children: list = field(default_factory=list)  # danh sách khối con: list[list[Stmt]]


@dataclass
class Decl:
    name: str
    type: str | None  # None = không biết kiểu (var, lambda...)
    idx: int  # token tên
    scope: tuple[int, int]  # khoảng token mà biến còn hiệu lực
    has_init: bool = True


@dataclass
class Fragment:
    block_id: int
    i: int  # chỉ số câu lệnh đầu trong khối
    j: int  # chỉ số câu lệnh cuối (bao gồm)
    a: int  # token đầu
    b: int  # token cuối
    params: list = field(default_factory=list)  # [(type, name)]
    out: tuple | None = None  # (type, name, declared_inside)
    tail_return: bool = False
    n_stmts: int = 0
    n_tokens: int = 0
    score: float = 0.0
    line_from: int = 0
    line_to: int = 0
    text: str = ""


@dataclass
class ExtractResult:
    ok: bool
    fields: Fields | None = None
    reason: str = ""
    code: str = ""


# --------------------------------------------------------------------------- phân tích câu lệnh

def _parse_block(t, open_i: int, blocks: list) -> list[Stmt]:
    """Phân tích các câu lệnh giữa t[open_i] == '{' và dấu '}' tương ứng. Ghi mọi danh sách câu lệnh vào `blocks`."""
    close = jsrc.match_close(t, open_i)
    out: list[Stmt] = []
    blocks.append(out)
    i = open_i + 1
    while 0 <= i < close:
        s = _parse_stmt(t, i, close, blocks)
        if s is None or s.b < i:
            break
        out.append(s)
        i = s.b + 1
    return out


def _sub(t, i, end, blocks, holder: Stmt):
    """Câu lệnh con (thân if/for/...). Nếu là khối {...} thì ghi khối con."""
    if i >= end:
        return i
    if t[i].text == "{":
        holder.children.append(_parse_block(t, i, blocks))
        return jsrc.match_close(t, i)
    s = _parse_stmt(t, i, end, blocks)
    if s is None:
        return end
    holder.children.extend(s.children)
    return s.b


def _parse_stmt(t, i: int, end: int, blocks: list) -> Stmt | None:
    tx = t[i].text
    if tx == ";":
        return Stmt(i, i, "simple")
    if tx == "{":
        s = Stmt(i, jsrc.match_close(t, i), "block")
        s.children.append(_parse_block(t, i, blocks))
        return s
    if t[i].kind == "id" and i + 1 < end and t[i + 1].text == ":" and tx not in ("default", "case"):
        s = Stmt(i, i, "label")
        s.b = _sub(t, i + 2, end, blocks, s)
        return s
    if tx in ("if", "while", "for", "switch", "synchronized"):
        p = i + 1
        if p >= end or t[p].text != "(":
            return None
        c = jsrc.match_close(t, p)
        kind = {"if": "if", "while": "loop", "for": "loop", "switch": "switch", "synchronized": "sync"}[tx]
        s = Stmt(i, c, kind)
        if tx == "switch":
            if c + 1 < end and t[c + 1].text == "{":
                s.b = jsrc.match_close(t, c + 1)
                return s  # không tách bên trong switch
            return None
        s.b = _sub(t, c + 1, end, blocks, s)
        if tx == "if" and s.b + 1 < end and t[s.b + 1].text == "else":
            s.b = _sub(t, s.b + 2, end, blocks, s)
        return s
    if tx == "do":
        s = Stmt(i, i, "loop")
        b = _sub(t, i + 1, end, blocks, s)
        # while ( ... ) ;
        k = b + 1
        if k < end and t[k].text == "while" and t[k + 1].text == "(":
            c = jsrc.match_close(t, k + 1)
            s.b = c + 1 if c + 1 < end and t[c + 1].text == ";" else c
            return s
        return None
    if tx == "try":
        s = Stmt(i, i, "try")
        k = i + 1
        if t[k].text == "(":
            k = jsrc.match_close(t, k) + 1
        if t[k].text != "{":
            return None
        s.children.append(_parse_block(t, k, blocks))
        k = jsrc.match_close(t, k)
        while k + 1 < end and t[k + 1].text in ("catch", "finally"):
            k += 1
            if t[k].text == "catch":
                k = jsrc.match_close(t, k + 1) + 1
            else:
                k += 1
            if t[k].text != "{":
                return None
            s.children.append(_parse_block(t, k, blocks))
            k = jsrc.match_close(t, k)
        s.b = k
        return s
    if tx in ("class", "interface", "enum", "record") or (tx in ("final", "abstract", "static") and
                                                           t[i + 1].text in ("class", "interface")):
        k = i
        while k < end and t[k].text != "{":
            k += 1
        return Stmt(i, jsrc.match_close(t, k), "simple") if k < end else None
    # câu lệnh thường: tới ';' ở mức 0
    k = i
    while k < end:
        if t[k].text in ("(", "[", "{"):
            c = jsrc.match_close(t, k)
            if c < 0:
                return None
            k = c + 1
            continue
        if t[k].text == ";":
            break
        k += 1
    if k >= end:
        return None
    kind = "return" if tx in ("return", "throw") else "simple"
    return Stmt(i, k, kind)


# --------------------------------------------------------------------------- khai báo biến

_TYPE_TOK = re.compile(r"^[\w$]+$")


def _type_before(t, name_i: int, lo: int) -> tuple[str | None, int]:
    """Đọc kiểu đứng ngay trước tên biến tại name_i (lùi qua Generic<>, [], dấu chấm). Trả về (kiểu, chỉ số đầu)."""
    k = name_i - 1
    depth = 0
    while k >= lo:
        tx = t[k].text
        if tx in (">", ">>", ">>>"):
            depth += len(tx)
        elif tx == "<":
            depth -= 1
        elif depth > 0:
            pass
        elif tx in ("]", "[", ".", "?") or (t[k].kind == "id" and _TYPE_TOK.match(tx)):
            if t[k].kind == "id" and k - 1 >= lo and t[k - 1].kind == "id" and t[k - 1].text not in (
                    "extends", "super") and t[k - 1].text != ".":
                break  # id id: từ bên trái không còn thuộc kiểu
        else:
            k += 1
            break
        k -= 1
    k = max(k, lo)
    while k < name_i and t[k].text in jsrc.MODIFIERS | {"final"}:
        k += 1
    if k >= name_i:
        return None, name_i
    # bỏ annotation
    while t[k].text == "@":
        k = jsrc.skip_annotation(t, k)
    src = " ".join(x.text for x in t[k:name_i])
    src = re.sub(r"\s*([<>\[\].,?])\s*", r"\1", src).replace(",", ", ")
    if not src or src in jsrc.KEYWORDS - {"int", "long", "short", "byte", "char", "boolean", "float", "double"}:
        return None, name_i
    if src == "var":
        return None, k
    return src, k


def collect_decls(m: jsrc.MethodInfo, stmts_by_block: list[list[Stmt]], block_range: dict) -> list[Decl]:
    t = m.toks
    out: list[Decl] = []
    body = (m.body_open, m.body_close)
    for ty, nm, va in m.params:
        out.append(Decl(nm, (ty + "[]") if va and not ty.endswith("...") else ty.replace("...", "[]"), -1, body))
    # khai báo cấp câu lệnh trong mọi khối
    for bid, stmts in enumerate(stmts_by_block):
        lo, hi = block_range[bid]
        for s in stmts:
            if s.kind != "simple":
                continue
            # dạng: [final] Type name (= ... )? (, name (= ...)?)* ;
            k = s.a
            while t[k].text == "@" or t[k].text == "final":
                k = jsrc.skip_annotation(t, k) if t[k].text == "@" else k + 1
            # tìm id đầu ở mức 0 theo sau bởi = ; , [  sau một kiểu
            q = k
            depth = 0
            while q < s.b:
                tx = t[q].text
                if tx == "<":
                    depth += 1
                elif tx in (">", ">>", ">>>"):
                    depth -= len(tx)
                elif depth == 0 and t[q].kind == "id" and q > k and t[q + 1].text in ("=", ";", ",") \
                        and (t[q - 1].kind == "id" or t[q - 1].text in (">", ">>", ">>>", "]")) \
                        and t[q - 1].text not in ("return", "new", "throw", "assert", "else", "case", "yield"):
                    ty, _ = _type_before(t, q, k)
                    if ty is not None or t[q - 1].text == "var":
                        # các declarator: cách nhau bởi ',' ở mức 0
                        r = q
                        while r <= s.b:
                            if t[r].kind == "id" and t[r + 1].text in ("=", ";", ","):
                                has_init = t[r + 1].text == "="
                                out.append(Decl(t[r].text, ty, r, (r, hi), has_init))
                                r += 1
                                d2 = 0
                                while r <= s.b:
                                    x = t[r].text
                                    if x in ("(", "[", "{"):
                                        r = jsrc.match_close(t, r)
                                    elif x == "," and d2 == 0:
                                        r += 1
                                        break
                                    elif x == ";":
                                        r = s.b + 1
                                        break
                                    r += 1
                                continue
                            break
                    break
                elif tx in ("=", "(", ".") and depth == 0:
                    break
                q += 1
    # biến của for / for-each, catch, try-resource, lambda, pattern: kiểu có thể không biết
    for i in range(m.body_open + 1, m.body_close):
        tx = t[i].text
        if tx in ("for", "catch") and t[i + 1].text == "(":
            c = jsrc.match_close(t, i + 1)
            # phạm vi: tới hết câu lệnh / khối catch theo sau
            k = c + 1
            scope_end = jsrc.match_close(t, k) if t[k].text == "{" else _stmt_end(t, k)
            j = i + 2
            while j < c:
                if t[j].kind == "id" and t[j + 1].text in ("=", ":", ")", ",", ";") and j > i + 2 \
                        and t[j - 1].text not in (".", "=", "(", ",", "<", "!", "+", "-", "*", "/"):
                    if tx == "for" or t[j + 1].text == ")":
                        ty, _ = _type_before(t, j, i + 2)
                        if tx == "catch" and any(t[q].text == "|" for q in range(i + 2, j)):
                            ty = None
                        out.append(Decl(t[j].text, ty, j, (j, scope_end)))
                        if tx == "catch" or t[j + 1].text == ":":
                            break
                if t[j].text == ";":
                    break  # chỉ phần khởi tạo của for
                j += 1
        elif tx == "try" and t[i + 1].text == "(":
            c = jsrc.match_close(t, i + 1)
            blk_end = jsrc.match_close(t, c + 1) if t[c + 1].text == "{" else c
            for j in range(i + 2, c):
                if t[j].kind == "id" and t[j + 1].text == "=" and t[j - 1].kind == "id":
                    ty, _ = _type_before(t, j, i + 2)
                    out.append(Decl(t[j].text, ty, j, (j, blk_end)))
        elif tx == "->":
            # tham số lambda: x -> ...  hoặc (a, b) -> ...
            end = _lambda_end(t, i, m.body_close)
            if t[i - 1].kind == "id":
                out.append(Decl(t[i - 1].text, None, i - 1, (i, end)))
            elif t[i - 1].text == ")":
                o = _match_open(t, i - 1)
                for j in range(o + 1, i - 1):
                    if t[j].kind == "id" and t[j + 1].text in (",", ")"):
                        ty, _ = _type_before(t, j, o + 1)
                        out.append(Decl(t[j].text, ty, j, (i, end)))
        elif tx == "instanceof" and t[i + 1].kind == "id":
            k = i + 1
            while k < m.body_close and (t[k].kind == "id" or t[k].text in ".<>[]?,"):
                k += 1
            if k - 1 > i + 1 and t[k - 1].kind == "id" and t[k - 2].kind == "id":
                ty, _ = _type_before(t, k - 1, i + 1)
                out.append(Decl(t[k - 1].text, ty, k - 1, (k - 1, m.body_close)))
    return out


def _stmt_end(t, k):
    if t[k].text == "{":
        return jsrc.match_close(t, k)
    d = 0
    while k < len(t):
        if t[k].text in ("(", "[", "{"):
            k = jsrc.match_close(t, k)
        elif t[k].text == ";":
            return k
        k += 1
    return k


def _match_open(t, close_i):
    d = 0
    for k in range(close_i, -1, -1):
        if t[k].text == ")":
            d += 1
        elif t[k].text == "(":
            d -= 1
            if d == 0:
                return k
    return close_i


def _lambda_end(t, arrow_i, limit):
    k = arrow_i + 1
    if t[k].text == "{":
        return jsrc.match_close(t, k)
    d = 0
    while k < limit:
        x = t[k].text
        if x in ("(", "[", "{"):
            k = jsrc.match_close(t, k)
        elif x in (")", "]", "}", ";", ",") and d == 0:
            return k - 1
        k += 1
    return limit


def _nested_fn_regions(t, lo, hi) -> list[tuple[int, int]]:
    """Thân lambda khối và lớp vô danh: return/break bên trong không thoát khỏi đoạn."""
    out = []
    for i in range(lo, hi):
        if t[i].text == "->" and t[i + 1].text == "{":
            out.append((i + 1, jsrc.match_close(t, i + 1)))
        elif t[i].text == "new":
            j = i + 1
            while j < hi and t[j].text not in ("(", ";", "{", "["):
                j += 1
            if j < hi and t[j].text == "(":
                c = jsrc.match_close(t, j)
                if c + 1 < len(t) and t[c + 1].text == "{":
                    out.append((c + 1, jsrc.match_close(t, c + 1)))
    return out


# --------------------------------------------------------------------------- phân tích một đoạn

class Analyzer:
    def __init__(self, method_src: str):
        self.m = jsrc.parse_method(method_src)
        if self.m is None:
            raise ValueError("cannot parse method")
        t = self.m.toks
        self.t = t
        self.blocks: list[list[Stmt]] = []
        _parse_block(t, self.m.body_open, self.blocks)
        self.block_range = {}
        # khoảng token của từng khối: tìm '{' bao quanh câu lệnh đầu
        for bid, stmts in enumerate(self.blocks):
            if not stmts:
                self.block_range[bid] = (0, 0)
                continue
            o = self._enclosing_open(stmts[0].a)
            self.block_range[bid] = (o, jsrc.match_close(t, o))
        self.decls = collect_decls(self.m, self.blocks, self.block_range)
        self.loops = []  # khoảng của vòng lặp / switch (đích hợp lệ của break/continue)
        for stmts in self.blocks:
            for s in stmts:
                pass
        for i in range(self.m.body_open + 1, self.m.body_close):
            tx = t[i].text
            if tx in ("for", "while", "switch") and t[i + 1].text == "(":
                c = jsrc.match_close(t, i + 1)
                self.loops.append((i, _stmt_end(t, c + 1)))
            elif tx == "do":
                k = _stmt_end(t, i + 1)
                self.loops.append((i, _stmt_end(t, k + 1)))
        self.nested = _nested_fn_regions(t, self.m.body_open, self.m.body_close)

    def _enclosing_open(self, idx):
        d = 0
        for k in range(idx - 1, -1, -1):
            x = self.t[k].text
            if x == "}":
                d += 1
            elif x == "{":
                if d == 0:
                    return k
                d -= 1
        return self.m.body_open

    def _in_nested(self, k):
        return any(a < k < b for a, b in self.nested)

    def _decl_for(self, name, at) -> Decl | None:
        best = None
        for d in self.decls:
            if d.name == name and d.scope[0] <= at <= d.scope[1] and (d.idx < at or d.idx == -1):
                if best is None or d.idx > best.idx:
                    best = d
        return best

    def _var_refs(self, lo, hi):
        """Tham chiếu biến (không phải truy cập thành viên, không phải lời gọi) trong [lo, hi]."""
        t = self.t
        for k in range(lo, hi + 1):
            if t[k].kind != "id" or t[k].text in jsrc.KEYWORDS:
                continue
            if t[k - 1].text in (".", "::", "@") or t[k + 1].text == "(":
                continue
            yield k

    def analyze(self, bid: int, i: int, j: int) -> tuple[Fragment | None, str]:
        stmts = self.blocks[bid]
        a, b = stmts[i].a, stmts[j].b
        t = self.t
        top = bid == 0
        tail = top and j == len(stmts) - 1
        f = Fragment(bid, i, j, a, b, n_stmts=j - i + 1, n_tokens=b - a + 1)
        # 1) luồng điều khiển thoát khỏi đoạn
        has_return = False
        for k in range(a, b + 1):
            x = t[k].text
            if self._in_nested(k):
                continue
            if x == "return":
                has_return = True
            elif x in ("break", "continue"):
                lab = t[k + 1].kind == "id"
                inside = any(a <= lo and hi <= b and lo < k < hi for lo, hi in self.loops)
                if lab or not inside:
                    return None, "break/continue escapes"
            elif x == "yield" and t[k + 1].text != "(":
                return None, "yield"
        if has_return and not tail:
            return None, "return in non-tail fragment"
        f.tail_return = has_return or (tail and self.m.return_type not in ("void", ""))
        if tail and self.m.return_type not in ("void", "") and stmts[j].kind != "return" and not has_return:
            return None, "tail without return"
        # 2) biến vào / ra
        params, seen = [], set()
        outs = []
        for k in self._var_refs(a, b):
            nm = t[k].text
            d = self._decl_for(nm, k)
            if d is None:
                continue  # field / hằng / tên kiểu
            if a <= d.idx <= b:
                continue  # khai báo bên trong đoạn
            if nm in seen:
                continue
            seen.add(nm)
            if d.type is None:
                return None, f"unknown type of {nm}"
            params.append((d.type, nm, d))
        if f.tail_return:
            f.params = [(ty, nm) for ty, nm, _ in params]
            return f, ""
        after_lo, after_hi = b + 1, self.m.body_close - 1
        # biến khai báo ở cấp cao nhất của đoạn và còn dùng sau đoạn
        for d in self.decls:
            if a <= d.idx <= b and self._enclosing_open(d.idx) == self.block_range[bid][0]:
                if any(t[k].text == d.name and self._decl_for(d.name, k) is d
                       for k in self._var_refs(after_lo, min(after_hi, d.scope[1]))):
                    if d.type is None:
                        return None, f"unknown type of output {d.name}"
                    outs.append((d.type, d.name, True))
        # biến khai báo ngoài, bị gán trong đoạn, còn dùng sau đoạn
        for ty, nm, d in params:
            written = any(t[k].text == nm and (t[k + 1].text in jsrc.ASSIGN_OPS and not
                          (t[k + 1].text == "=" and t[k + 2].text == "=") or t[k + 1].text in ("++", "--")
                          or t[k - 1].text in ("++", "--")) for k in self._var_refs(a, b))
            if written and any(t[k].text == nm and self._decl_for(nm, k) is d
                               for k in self._var_refs(after_lo, min(after_hi, d.scope[1]))):
                if not d.has_init:
                    return None, f"output {nm} not initialised before fragment"
                outs.append((ty, nm, False))
        # tham số được khai báo nhưng chưa khởi tạo trước đoạn -> không truyền được
        for ty, nm, d in params:
            if not d.has_init and not any(o[1] == nm for o in outs):
                # được gán trước khi đọc trong đoạn? đơn giản: từ chối
                return None, f"{nm} may be unassigned"
        if len(outs) > 1:
            return None, "more than one output"
        f.params = [(ty, nm) for ty, nm, _ in params]
        f.out = outs[0] if outs else None
        return f, ""

    def fragments(self, max_stmts: int = 60):
        """Mọi đoạn khả thi (mọi khối, mọi dãy liên tiếp), trừ đoạn bằng toàn bộ thân method."""
        out = []
        for bid, stmts in enumerate(self.blocks):
            n = len(stmts)
            for i in range(n):
                for j in range(i, min(n, i + max_stmts)):
                    if bid == 0 and i == 0 and j == n - 1:
                        continue
                    f, _ = self.analyze(bid, i, j)
                    if f is not None:
                        out.append(f)
        return out


# --------------------------------------------------------------------------- xếp hạng (heuristic, nhánh Z)

def score(an: Analyzer, f: Fragment) -> float:
    total = max(1, an.m.body_close - an.m.body_open - 1)
    frac = f.n_tokens / total
    s = 0.0
    s += min(frac, 0.6) * 4 - max(0.0, frac - 0.6) * 6  # đoạn vừa phải, không quá lớn
    s -= 0.35 * len(f.params)
    s += 0.5 if f.out is None else 0.2
    s += 0.6 if f.n_stmts >= 2 else (0.4 if an.t[f.a].text in _CTRL else -0.8)
    s += 0.4 if f.block_id != 0 and f.i == 0 and f.j == len(an.blocks[f.block_id]) - 1 else 0.0  # cả thân khối con
    s -= 0.3 if f.tail_return else 0.0
    return round(s, 3)


def ranked_fragments(method_src: str, k: int | None = None) -> tuple[Analyzer | None, list[Fragment]]:
    try:
        an = Analyzer(method_src)
    except ValueError:
        return None, []
    frs = an.fragments()
    lines = method_src.split("\n")
    pos = _line_index(method_src)
    for f in frs:
        f.score = score(an, f)
        f.line_from = pos(an.t[f.a].start)
        f.line_to = pos(an.t[f.b].end - 1)
        f.text = method_src[_line_start(method_src, an.t[f.a].start):an.t[f.b].end]
    frs.sort(key=lambda f: (-f.score, f.a, f.b))
    return an, (frs[:k] if k else frs)


def _line_index(src):
    starts = [0] + [i + 1 for i, c in enumerate(src) if c == "\n"]
    import bisect
    return lambda off: bisect.bisect_right(starts, off)  # dòng đánh số từ 1


def _line_start(src, off):
    return src.rfind("\n", 0, off) + 1


# --------------------------------------------------------------------------- thực thi

def _indent_of(line: str) -> str:
    return line[:len(line) - len(line.lstrip())]


def apply(x: dict, an: Analyzer, f: Fragment, new_name: str) -> ExtractResult:
    m, t = an.m, an.t
    src = m.src
    if not re.match(r"^[A-Za-z_$][\w$]*$", new_name or ""):
        return ExtractResult(False, reason="bad name")
    # tránh trùng tên với thành viên của lớp
    whole = x.get("sourceCodeBeforeForWhole", "")
    base, n = new_name, 2
    while re.search(r"\b" + re.escape(new_name) + r"\s*\(", whole) or new_name == m.name:
        new_name = f"{base}{n}"
        n += 1
    # thụt lề
    line0 = src[:_line_start(src, t[f.a].start)]
    frag_start = _line_start(src, t[f.a].start)
    stmt_indent = _indent_of(src[frag_start:t[f.a].start] + "x")
    whole_pos = whole.find(src)
    m_indent = _indent_of(whole[_line_start(whole, whole_pos):whole_pos] + "x") if whole_pos >= 0 else "    "
    unit = "\t" if m_indent.startswith("\t") else "    "
    body_indent = m_indent + unit
    # thân method mới: các dòng của đoạn, bỏ thụt lề chung rồi thụt theo body_indent
    frag = src[frag_start:t[f.b].end]
    lines = frag.split("\n")
    common = min((len(_indent_of(ln)) for ln in lines if ln.strip()), default=0)
    body = "\n".join((body_indent + ln[common:]) if ln.strip() else "" for ln in lines)
    args = ", ".join(nm for _, nm in f.params)
    ps = ", ".join(f"{ty} {nm}" for ty, nm in f.params)
    if f.tail_return:
        ret = m.return_type if m.return_type else "void"
    elif f.out:
        ret = f.out[0]
        body += f"\n{body_indent}return {f.out[1]};"
    else:
        ret = "void"
    mods = "private static" if m.is_static else "private"
    tparams = (m.type_params + " ") if m.type_params else ""
    throws = (" " + m.throws) if m.throws else ""
    new_m = f"{m_indent}{mods} {tparams}{ret} {new_name}({ps}){throws} {{\n{body}\n{m_indent}}}"
    call = f"{new_name}({args})"
    if f.tail_return:
        call_stmt = (f"return {call};" if ret != "void" else f"{call};")
    elif f.out and f.out[2]:
        call_stmt = f"{f.out[0]} {f.out[1]} = {call};"
    elif f.out:
        call_stmt = f"{f.out[1]} = {call};"
    else:
        call_stmt = f"{call};"
    refactored = src[:t[f.a].start] + call_stmt + src[t[f.b].end:]
    code = refactored.rstrip() + "\n\n" + new_m
    return ExtractResult(True, Fields("extract", refactored_code=code), code=code)


def best_match(an: Analyzer, frs: list[Fragment], gold_code: str) -> Fragment | None:
    """Đoạn khả thi khớp nhất với đoạn developer đã extract (Jaccard câu lệnh) - dùng cho nhánh D."""
    from . import metrics
    gold = metrics.statements(metrics._body(gold_code)) & metrics.statements(metrics._body(an.m.src))
    if not gold:
        return None
    best, bs = None, 0.0
    for f in frs:
        j = metrics.jaccard(metrics.statements(an.m.src[an.t[f.a].start:an.t[f.b].end]), gold)
        if j > bs:
            best, bs = f, j
    return best if bs >= 0.5 else None


def suggest_name(an: Analyzer, f: Fragment) -> str:
    """Tên cho nhánh Z / D-không-tên: động từ + danh từ từ lời gọi đầu tiên trong đoạn."""
    t = an.t
    for k in range(f.a, f.b + 1):
        if t[k].kind == "id" and t[k + 1].text == "(" and t[k].text not in jsrc.KEYWORDS:
            w = t[k].text
            return "do" + w[:1].upper() + w[1:]
    return "extracted"
