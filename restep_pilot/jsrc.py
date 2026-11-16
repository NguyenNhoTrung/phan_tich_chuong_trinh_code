"""Phân tích Java nhẹ, không phụ thuộc thư viện ngoài.

Không phải parser đầy đủ. Đủ cho: tách token (bỏ qua comment/chuỗi), tìm khai báo kiểu và thân của nó,
liệt kê thành viên (field/method/kiểu lồng), tách header/thân method, tìm tham chiếu không định danh.
Mọi chỗ không chắc đều trả về cờ rủi ro thay vì đoán im lặng.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_TOKEN_RE = re.compile(
    r'(?P<ws>\s+)'
    r'|(?P<comment>//[^\n]*|/\*.*?\*/)'
    r'|(?P<text>"""(?:\\.|[^\\])*?""")'
    r'|(?P<str>"(?:\\.|[^"\\\n])*")'
    r"|(?P<chr>'(?:\\.|[^'\\\n])+')"
    r'|(?P<num>\d[\w.]*|\.\d[\w]*)'
    r'|(?P<id>[A-Za-z_$][\w$]*)'
    r'|(?P<op>\.\.\.|::|->|>>>=|<<=|>>=|&&|\|\||==|!=|<=|>=|\+\+|--|\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<|[{}()\[\];,.@=<>!~?:+\-*/&|^%])',
    re.S,
)

KEYWORDS = set("""abstract assert boolean break byte case catch char class const continue default do double else enum
extends final finally float for goto if implements import instanceof int interface long native new package private
protected public return short static strictfp super switch synchronized this throw throws transient try void volatile
while true false null var record yield sealed permits non""".split())
MODIFIERS = {"public", "protected", "private", "static", "final", "abstract", "synchronized", "native",
             "transient", "volatile", "strictfp", "default", "sealed"}
ASSIGN_OPS = {"=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>=", ">>>="}


@dataclass
class Tok:
    kind: str
    text: str
    start: int
    end: int


def tokenize(src: str, keep_comments: bool = False) -> list[Tok]:
    out: list[Tok] = []
    pos = 0
    n = len(src)
    while pos < n:
        m = _TOKEN_RE.match(src, pos)
        if not m:  # ký tự lạ (unicode escape...), bỏ qua
            pos += 1
            continue
        kind = m.lastgroup
        if kind != "ws" and (kind != "comment" or keep_comments):
            out.append(Tok(kind, m.group(), m.start(), m.end()))
        pos = m.end()
    return out


def match_close(toks: list[Tok], i: int) -> int:
    """i trỏ vào '{', '(' hoặc '['; trả về chỉ số token đóng tương ứng, -1 nếu lệch."""
    pairs = {"{": "}", "(": ")", "[": "]"}
    o, c = toks[i].text, pairs[toks[i].text]
    d = 0
    for j in range(i, len(toks)):
        t = toks[j].text
        if t == o:
            d += 1
        elif t == c:
            d -= 1
            if d == 0:
                return j
    return -1


def braces_balanced(src: str) -> bool:
    d = {"{": 0, "(": 0, "[": 0}
    close = {"}": "{", ")": "(", "]": "["}
    for t in tokenize(src):
        if t.text in d:
            d[t.text] += 1
        elif t.text in close:
            d[close[t.text]] -= 1
            if d[close[t.text]] < 0:
                return False
    return all(v == 0 for v in d.values())


def skip_generic(toks: list[Tok], i: int) -> int:
    """toks[i] == '<'; trả về chỉ số sau '>' tương ứng."""
    d = 0
    for j in range(i, len(toks)):
        if toks[j].text == "<":
            d += 1
        elif toks[j].text == ">":
            d -= 1
            if d == 0:
                return j + 1
    return len(toks)


def skip_annotation(toks: list[Tok], i: int) -> int:
    """toks[i] == '@' (không phải @interface); trả về chỉ số sau annotation."""
    j = i + 1
    if j < len(toks) and toks[j].kind == "id":
        j += 1
    while j + 1 < len(toks) and toks[j].text == "." and toks[j + 1].kind == "id":
        j += 2
    if j < len(toks) and toks[j].text == "(":
        j = match_close(toks, j) + 1
    return j


# --------------------------------------------------------------------------- kiểu và thành viên

@dataclass
class TypeDecl:
    name: str
    kind: str  # class | interface | enum | record | @interface
    decl_start: int  # chỉ số token của từ khóa
    body_open: int
    body_close: int
    modifiers: set[str]
    type_params: list[str]
    extends: str | None


@dataclass
class Member:
    kind: str  # field | method | type | ctor
    name: str
    modifiers: set[str]
    type_text: str = ""  # field: kiểu; method: kiểu trả về
    arity: int = -1
    is_varargs: bool = False


def find_type_decls(toks: list[Tok]) -> list[TypeDecl]:
    out = []
    for i, t in enumerate(toks):
        if t.text not in ("class", "interface", "enum", "record") or i + 1 >= len(toks) or toks[i + 1].kind != "id":
            continue
        prev = toks[i - 1].text if i else ""
        if prev == "." or (t.text == "class" and prev in ("::",)):
            continue  # Foo.class
        kind = "@interface" if t.text == "interface" and prev == "@" else t.text
        name = toks[i + 1].text
        # modifier phía trước
        mods: set[str] = set()
        k = i - 1 - (1 if kind == "@interface" else 0)
        while k >= 0 and (toks[k].text in MODIFIERS or toks[k].kind == "id" and k > 0 and toks[k - 1].text == "@"):
            if toks[k].text in MODIFIERS:
                mods.add(toks[k].text)
            k -= 1
        j = i + 2
        tparams: list[str] = []
        if j < len(toks) and toks[j].text == "<":
            end = skip_generic(toks, j)
            depth = 0
            for q in range(j, end):
                tx = toks[q].text
                if tx == "<":
                    depth += 1
                elif tx == ">":
                    depth -= 1
                elif depth == 1 and toks[q].kind == "id" and toks[q - 1].text in ("<", ","):
                    tparams.append(tx)
            j = end
        extends = None
        while j < len(toks) and toks[j].text != "{":
            if toks[j].text == "extends" and kind == "class" and j + 1 < len(toks):
                extends = toks[j + 1].text
            if toks[j].text == "(":
                j = match_close(toks, j)
            if toks[j].text == ";":
                break
            j += 1
        if j >= len(toks) or toks[j].text != "{":
            continue
        close = match_close(toks, j)
        out.append(TypeDecl(name, kind, i, j, close, mods, tparams, extends))
    return out


def find_type(toks: list[Tok], simple_name: str) -> TypeDecl | None:
    for td in find_type_decls(toks):
        if td.name == simple_name:
            return td
    return None


def members_of(toks: list[Tok], td: TypeDecl) -> list[Member]:
    """Thành viên trực tiếp của kiểu (không đệ quy vào kiểu lồng)."""
    out: list[Member] = []
    i = td.body_open + 1
    end = td.body_close
    if td.kind == "enum":  # bỏ qua danh sách hằng enum tới ';' đầu tiên ở mức 0
        d = 0
        while i < end:
            tx = toks[i].text
            if tx in "({[":
                d += 1
            elif tx in ")}]":
                d -= 1
            elif d == 0 and tx == ";":
                i += 1
                break
            elif d == 0 and toks[i].kind == "id" and toks[i - 1].text in ("{", ","):
                out.append(Member("field", tx, {"public", "static", "final"}, td.name))
            i += 1
    seg_start = i
    while i < end:
        tx = toks[i].text
        if tx == "{":
            close = match_close(toks, i)
            out.extend(_classify_segment(toks, seg_start, i, has_body=True))
            i = close + 1
            seg_start = i
            continue
        if tx == ";":
            out.extend(_classify_segment(toks, seg_start, i, has_body=False))
            i += 1
            seg_start = i
            continue
        if tx == "(":
            i = match_close(toks, i) + 1
            continue
        i += 1
    return out


def _classify_segment(toks: list[Tok], a: int, b: int, has_body: bool) -> list[Member]:
    seg = toks[a:b]
    k = 0
    mods: set[str] = set()
    while k < len(seg):
        if seg[k].text == "@" and k + 1 < len(seg) and seg[k + 1].text != "interface":
            # chuyển chỉ số tương đối
            k = skip_annotation(seg, k)
            continue
        if seg[k].text in MODIFIERS:
            mods.add(seg[k].text)
            k += 1
            continue
        break
    rest = seg[k:]
    if not rest:
        return []
    texts = [t.text for t in rest]
    for kw in ("class", "interface", "enum", "record"):
        if kw in texts:
            idx = texts.index(kw)
            if idx + 1 < len(rest):
                return [Member("type", rest[idx + 1].text, mods)]
            return []
    # bỏ type params của method generic
    q = 0
    if texts and texts[0] == "<":
        q = skip_generic(rest, 0)
    # method / constructor: id '(' ở mức 0 trước '='
    depth = 0
    for p in range(q, len(rest)):
        tx = rest[p].text
        if tx == "=" and depth == 0:
            break
        if tx == "<":
            depth += 1
        elif tx == ">":
            depth -= 1
        elif tx == "(" and depth == 0 and p > q and rest[p - 1].kind == "id":
            name = rest[p - 1].text
            close = match_close(rest, p)
            params = split_params(rest, p, close)
            ret = " ".join(t.text for t in rest[q:p - 1])
            kind = "ctor" if not ret else "method"
            varargs = any(t.text == "..." for t in rest[p:close])
            return [Member(kind, name, mods, ret, len(params), varargs)]
    # field(s): khai báo ở mức 0, tách theo ','
    names: list[Member] = []
    depth = 0
    type_end = None
    expect_name = True
    p = q
    while p < len(rest):
        tx = rest[p].text
        if tx in "<([{":
            if tx == "<":
                depth += 1
            else:
                p = match_close(rest, p) if tx != "<" else p
        elif tx == ">":
            depth -= 1
        elif depth == 0 and tx == "=":
            expect_name = False
        elif depth == 0 and tx == ",":
            expect_name = True
        elif depth == 0 and rest[p].kind == "id" and expect_name and p + 1 <= len(rest):
            nxt = rest[p + 1].text if p + 1 < len(rest) else ";"
            if nxt == "[":
                # `byte[] BYTES` (mảng thuộc kiểu) khác `int x[]` (mảng kiểu C, theo sau là = , ;)
                r = p + 1
                while r + 1 < len(rest) and rest[r].text == "[" and rest[r + 1].text == "]":
                    r += 2
                if r < len(rest) and rest[r].kind == "id":
                    p += 1
                    continue
            if nxt in ("=", ",", ";", "[") or p + 1 == len(rest):
                if type_end is None:
                    type_end = p
                tt = _join(rest[q:type_end])
                names.append(Member("field", rest[p].text, mods, tt))
                expect_name = False
        p += 1
    return names


def split_params(toks: list[Tok], open_i: int, close_i: int) -> list[tuple[str, str, bool]]:
    """Trả về [(type_text, name, is_varargs)] cho danh sách tham số giữa '(' và ')'."""
    out = []
    cur: list[Tok] = []
    depth = 0
    for t in toks[open_i + 1:close_i]:
        if t.text in "<([":
            depth += 1
        elif t.text in ">)]":
            depth -= 1
        if t.text == "," and depth == 0:
            out.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        out.append(cur)
    res = []
    for p in out:
        # bỏ annotation và final
        k = 0
        while k < len(p) and (p[k].text in ("final",) or p[k].text == "@"):
            k = skip_annotation(p, k) if p[k].text == "@" else k + 1
        p = p[k:]
        if not p:
            continue
        name = p[-1].text
        varargs = any(t.text == "..." for t in p)
        ty = _join(p[:-1])
        res.append((ty, name, varargs))
    return res


def _join(toks: list[Tok]) -> str:
    s = ""
    for i, t in enumerate(toks):
        if i and toks[i - 1].kind == "id" and t.kind == "id":
            s += " "
        s += t.text
    return s


# --------------------------------------------------------------------------- method

@dataclass
class MethodInfo:
    src: str
    toks: list[Tok]
    name: str
    name_idx: int
    modifiers: set[str]
    annotations: list[str]
    type_params: str  # "<T>" hoặc ""
    return_type: str
    params: list[tuple[str, str, bool]]
    throws: str
    header_start: int  # offset ký tự bắt đầu modifier/annotation đầu tiên (sau javadoc)
    body_open: int  # chỉ số token '{'
    body_close: int
    javadoc: str = ""
    flags: set[str] = field(default_factory=set)

    @property
    def is_static(self) -> bool:
        return "static" in self.modifiers

    @property
    def body_text(self) -> str:
        return self.src[self.toks[self.body_open].start:self.toks[self.body_close].end]


def parse_method(src: str) -> MethodInfo | None:
    toks = tokenize(src)
    if not toks:
        return None
    lead = re.match(r"\s*(/\*\*.*?\*/)?\s*", src, re.S)
    javadoc = lead.group(1) or "" if lead else ""
    i = 0
    mods: set[str] = set()
    annos: list[str] = []
    while i < len(toks):
        if toks[i].text == "@":
            j = skip_annotation(toks, i)
            annos.append(src[toks[i].start:toks[j - 1].end])
            i = j
            continue
        if toks[i].text in MODIFIERS:
            mods.add(toks[i].text)
            i += 1
            continue
        break
    tparams = ""
    if i < len(toks) and toks[i].text == "<":
        j = skip_generic(toks, i)
        tparams = src[toks[i].start:toks[j - 1].end]
        i = j
    # tìm '(' đầu tiên ở mức 0 có id đứng trước
    p = i
    depth = 0
    while p < len(toks):
        tx = toks[p].text
        if tx == "<":
            depth += 1
        elif tx == ">":
            depth -= 1
        elif tx == "(" and depth == 0 and p > i and toks[p - 1].kind == "id":
            break
        p += 1
    if p >= len(toks):
        return None
    name_idx = p - 1
    ret = src[toks[i].start:toks[name_idx - 1].end] if name_idx > i else ""
    close = match_close(toks, p)
    if close < 0:
        return None
    params = split_params(toks, p, close)
    q = close + 1
    throws = ""
    while q < len(toks) and toks[q].text != "{":
        if toks[q].text == ";":
            return None  # abstract / interface
        q += 1
    if q >= len(toks):
        return None
    if close + 1 < q:
        throws = src[toks[close + 1].start:toks[q - 1].end]
    bclose = match_close(toks, q)
    if bclose < 0:
        return None
    hstart = toks[0].start
    return MethodInfo(src, toks, toks[name_idx].text, name_idx, mods, annos, tparams, ret.strip(), params,
                      throws.strip(), hstart, q, bclose, javadoc)


def local_names(m: MethodInfo) -> set[str]:
    """Tên biến cục bộ, tham số, tham số lambda, biến catch. Bỏ qua phạm vi (gần đúng, thiên về an toàn)."""
    names = {p[1] for p in m.params}
    t = m.toks
    for i in range(m.body_open + 1, m.body_close):
        if t[i].kind != "id" or t[i].text in KEYWORDS:
            continue
        prev = t[i - 1]
        nxt = t[i + 1].text if i + 1 < len(t) else ""
        if (prev.kind == "id" and prev.text not in ("return", "new", "throw", "case", "instanceof", "else", "yield")
                or prev.text in (">", "]")) and nxt in ("=", ";", ",", ":", ")"):
            names.add(t[i].text)
        elif nxt == "->":
            names.add(t[i].text)
        elif prev.text in ("(", ",") and nxt in (",", ")"):
            # (a, b) -> ...
            k = i
            while k < m.body_close and t[k].text != ")":
                k += 1
            if k + 1 < len(t) and t[k + 1].text == "->":
                names.add(t[i].text)
        elif prev.kind == "id" and prev.text == "instanceof" and False:
            pass
    # pattern matching: x instanceof Foo f
    for i in range(m.body_open + 1, m.body_close - 2):
        if t[i].text == "instanceof" and t[i + 1].kind == "id":
            k = i + 1
            while k < m.body_close and (t[k].kind == "id" or t[k].text in ".<>[]?,"):
                k += 1
            if t[k - 1].kind == "id" and k - 1 > i + 1 and t[k - 2].kind == "id":
                names.add(t[k - 1].text)
    return names


@dataclass
class Ref:
    idx: int  # chỉ số token
    name: str
    is_call: bool
    is_write: bool


def unqualified_refs(m: MethodInfo) -> list[Ref]:
    """Tham chiếu tên không định danh trong thân method (ứng viên là thành viên của lớp)."""
    t = m.toks
    locals_ = local_names(m)
    out = []
    for i in range(m.body_open + 1, m.body_close):
        tk = t[i]
        if tk.kind != "id" or tk.text in KEYWORDS or tk.text in locals_:
            continue
        prev = t[i - 1].text
        nxt = t[i + 1].text if i + 1 < len(t) else ""
        if prev in (".", "@", "::", "new") or nxt in ("->",):
            continue
        if nxt == ":" and prev in (";", "{", "}"):  # nhãn
            continue
        # tên kiểu khai báo: Foo x =  (Foo theo sau bởi id)
        if i + 1 < len(t) and t[i + 1].kind == "id" and t[i + 1].text not in KEYWORDS | {"instanceof"}:
            continue
        if nxt == "<" and tk.text[:1].isupper():
            continue
        is_call = nxt == "("
        is_write = (nxt in ASSIGN_OPS and not (nxt == "=" and i + 2 < len(t) and t[i + 2].text == "="))
        is_write |= nxt in ("++", "--") or prev in ("++", "--")
        out.append(Ref(i, tk.text, is_call, is_write))
    return out


def has_anonymous_class(m: MethodInfo) -> bool:
    t = m.toks
    for i in range(m.body_open + 1, m.body_close):
        if t[i].text == "new":
            j = i + 1
            while j < m.body_close and t[j].text != "(" and t[j].text not in (";", "{", "["):
                j += 1
            if j < m.body_close and t[j].text == "(":
                c = match_close(t, j)
                if c + 1 < len(t) and t[c + 1].text == "{":
                    return True
    return False


def body_uses(m: MethodInfo, word: str) -> list[int]:
    return [i for i in range(m.body_open + 1, m.body_close) if m.toks[i].text == word]


def package_of(src: str) -> str:
    mm = re.search(r"^\s*package\s+([\w.]+)\s*;", src, re.M)
    return mm.group(1) if mm else ""


def imports_of(src: str) -> tuple[list[str], list[str]]:
    normal = re.findall(r"^\s*import\s+(?!static)([\w.]+(?:\.\*)?)\s*;", src, re.M)
    static = re.findall(r"^\s*import\s+static\s+([\w.]+(?:\.\*)?)\s*;", src, re.M)
    return normal, static


def type_names_used(src_fragment: str) -> set[str]:
    return {t.text for t in tokenize(src_fragment) if t.kind == "id" and t.text[:1].isupper()}


def normalize_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\r\n", "\n")).strip()


# --------------------------------------------------------------------------- kiểu lồng (chế độ extended)

def enclosing_chain(toks: list[Tok], td: TypeDecl) -> list[TypeDecl]:
    """Các kiểu bao ngoài `td`, từ ngoài vào trong (không gồm `td`)."""
    outs = [o for o in find_type_decls(toks)
            if o.body_open < td.decl_start and td.body_close <= o.body_close and o is not td]
    return sorted(outs, key=lambda o: o.body_open)


def qualified_name(toks: list[Tok], td: TypeDecl) -> str:
    """Tên kiểu tính từ kiểu cấp cao nhất của file: Outer.Inner (không gồm package)."""
    return ".".join([o.name for o in enclosing_chain(toks, td)] + [td.name])


def find_type_qualified(toks: list[Tok], name: str) -> TypeDecl | None:
    """Tìm kiểu theo tên đơn, tên lồng (Outer.Inner) hoặc FQN (pkg.Outer.Inner). Chọn khớp dài nhất."""
    best, best_len = None, -1
    for td in find_type_decls(toks):
        q = qualified_name(toks, td)
        if name == q or name.endswith("." + q) or ("." not in name and td.name == name):
            if len(q) > best_len:
                best, best_len = td, len(q)
    return best


def is_nested_static(toks: list[Tok], td: TypeDecl) -> bool:
    """Kiểu lồng có được phép chứa method static ở mọi phiên bản Java không (static nested, interface, enum, record)."""
    return not enclosing_chain(toks, td) or "static" in td.modifiers or td.kind in ("interface", "enum", "record")
