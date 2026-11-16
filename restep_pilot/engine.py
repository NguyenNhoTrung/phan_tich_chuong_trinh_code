"""Engine tất định cho Move Method theo giao ước static-delegate (SD) của prompt benchmark,
cộng bộ liệt kê và xếp hạng lớp đích.

SD-Move A.m -> B:
  - chép m vào B thành `public static`; nếu m dùng thành viên instance của A thì thêm tham số đầu `A self`
    và viết lại `this`/tham chiếu không định danh thành `self.x`; thành viên static của A thành `A.x`;
  - field không truy cập được từ B (private, hoặc package-private khác package) mà chỉ được đọc -> nâng thành
    tham số bổ sung, truyền vào tại lời gọi delegate;
  - thân A.m thay bằng lời gọi `pkg.B.m(...)` (FQN để khỏi phải sửa import của A).
Precondition không thỏa -> trả về lý do (đếm được, phục vụ P3 "trần khả thi").

Đầu ra là đúng 3 trường của định dạng prompt (target path, moved code, refactored method), nên được chấm bằng
cùng harness với nhánh LLM. Đó là điều kiện để phép hoán đổi (A/B/C/D/Z) công bằng.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import jsrc
from . import bench
from .harness import Fields

KEEP_ANNOTATIONS = ("@SuppressWarnings", "@SafeVarargs", "@Deprecated", "@CheckReturnValue", "@Nullable",
                    "@CanIgnoreReturnValue")


@dataclass
class EngineResult:
    ok: bool
    fields: Fields | None = None
    reason: str = ""
    flags: set[str] = field(default_factory=set)


@dataclass
class SourceCtx:
    x: dict
    file_src: str
    toks: list
    td: jsrc.TypeDecl
    members: dict  # name -> Member (field/method; method tên trùng -> giữ bản đầu)
    nested_types: set
    pkg: str
    static_imports: list
    fqn: str
    method: jsrc.MethodInfo


def build_source_ctx(x: dict) -> tuple[SourceCtx | None, str]:
    src = x["sourceCodeBeforeForWhole"]
    toks = jsrc.tokenize(src)
    simple = x["classNameBefore"].split(".")[-1]
    td = jsrc.find_type(toks, simple)
    if td is None:
        return None, "source class not found"
    mems = {}
    nested = set()
    for mb in jsrc.members_of(toks, td):
        if mb.kind == "type":
            nested.add(mb.name)
        elif mb.kind in ("field", "method"):
            mems.setdefault((mb.kind, mb.name), mb)
    m = jsrc.parse_method(x["sourceCodeBeforeRefactoring"])
    if m is None:
        return None, "cannot parse source method"
    _, st = jsrc.imports_of(src)
    return SourceCtx(x, src, toks, td, mems, nested, jsrc.package_of(src), st, x["classNameBefore"], m), ""


_BOX = {"int": "Integer", "long": "Long", "short": "Short", "byte": "Byte", "char": "Character",
        "boolean": "Boolean", "float": "Float", "double": "Double"}


def _lift_method(ctx: SourceCtx, name: str) -> tuple[str, str] | None:
    """Helper không truy cập được từ B -> (kiểu functional interface, tên phương thức gọi), hoặc None.

    Chỉ nhận helper không overload, không generic, không `throws`, tối đa 2 tham số, không varargs:
    khi đó `helper(a, b)` trong B tương đương `fn.apply(a, b)` với `fn = this::helper` truyền từ A
    (method reference tới private của A hợp lệ vì được tạo bên trong A)."""
    if sum(1 for mb in jsrc.members_of(ctx.toks, ctx.td) if mb.kind == "method" and mb.name == name) != 1:
        return None
    hsrc = bench.find_method_in(ctx.file_src, name)
    hm = jsrc.parse_method(hsrc) if hsrc else None
    if hm is None or hm.name != name or hm.throws or hm.type_params or len(hm.params) > 2 \
            or any(va for _, _, va in hm.params):
        return None
    box = lambda ty: _BOX.get(ty.strip(), ty.strip())  # noqa: E731
    ps = [box(ty) for ty, _, _ in hm.params]
    void = hm.return_type.strip() == "void"
    r = box(hm.return_type)
    fi = "java.util.function."
    if len(ps) == 0:
        return ("Runnable", "run") if void else (f"{fi}Supplier<{r}>", "get")
    if len(ps) == 1:
        return (f"{fi}Consumer<{ps[0]}>", "accept") if void else (f"{fi}Function<{ps[0]}, {r}>", "apply")
    return (f"{fi}BiConsumer<{ps[0]}, {ps[1]}>", "accept") if void \
        else (f"{fi}BiFunction<{ps[0]}, {ps[1]}, {r}>", "apply")


def _accessible(mb: jsrc.Member, same_pkg: bool) -> bool:
    if "private" in mb.modifiers:
        return False
    if "public" in mb.modifiers:
        return True
    return same_pkg  # package-private / protected (bỏ qua trường hợp B là lớp con)


def sd_move(x: dict, target_rel: str, target_src: str, new_name: str | None = None,
            relax_private: bool = False, target_type: str | None = None) -> EngineResult:
    """target_type: kiểu nhận method (tên đơn hoặc Outer.Inner); None = kiểu cùng tên file (giao ước gốc).
    Khi đích nằm cùng file với nguồn (chỉ ở chế độ extended), mọi thành viên private đều truy cập được vì
    Java cho phép truy cập private giữa các kiểu lồng trong cùng một kiểu cấp cao nhất."""
    ctx, why = build_source_ctx(x)
    if ctx is None:
        return EngineResult(False, reason=why)
    m = ctx.method
    flags: set[str] = set()
    name = new_name or m.name

    # ---- precondition phía nguồn
    if m.name == ctx.td.name:
        return EngineResult(False, reason="constructor")
    if "abstract" in m.modifiers:
        return EngineResult(False, reason="abstract")
    if jsrc.body_uses(m, "super"):
        return EngineResult(False, reason="uses_super")
    if ctx.td.kind == "interface" and "static" not in m.modifiers and "default" not in m.modifiers:
        return EngineResult(False, reason="interface_abstract")
    if any(a.startswith("@Override") for a in m.annotations):
        flags.add("was_override")  # delegate giữ @Override ở A nên vẫn hợp lệ

    # ---- phía đích
    t_toks = jsrc.tokenize(target_src)
    t_simple = target_rel.rsplit("/", 1)[-1][:-5]
    t_td = jsrc.find_type_qualified(t_toks, target_type) if target_type else jsrc.find_type(t_toks, t_simple)
    if t_td is None:
        return EngineResult(False, reason="target type not found")
    t_qual = jsrc.qualified_name(t_toks, t_td)
    same_file = target_rel == x["filePathBefore"]
    if same_file:
        relax_private = True
        flags.add("same_file")
    if not jsrc.is_nested_static(t_toks, t_td):
        flags.add("static_in_inner_class")  # chỉ hợp lệ từ Java 16; để compile quyết định
    if t_td.kind == "@interface":
        return EngineResult(False, reason="target_is_annotation")
    t_pkg = jsrc.package_of(target_src)
    same_pkg = t_pkg == ctx.pkg or same_file
    if bench.source_set(target_rel) == "test" and bench.source_set(x["filePathBefore"]) == "main":
        return EngineResult(False, reason="main_to_test")
    if bench.module_root(target_rel) != bench.module_root(x["filePathBefore"]):
        flags.add("cross_module")
    arity_new = len(m.params)
    for mb in jsrc.members_of(t_toks, t_td):
        if mb.kind == "method" and mb.name == name and mb.arity in (arity_new, arity_new + 1):
            return EngineResult(False, reason="name_clash_in_target")
    if (t_pkg + "." if t_pkg else "") + t_qual == ctx.fqn:
        return EngineResult(False, reason="same_class")

    # ---- phân tích tham chiếu
    refs = jsrc.unqualified_refs(m)
    t = m.toks
    edits: list[tuple[int, int, str]] = []  # (start_char, end_char, replacement) trong m.src
    needs_self = False
    lifted: dict[str, str] = {}  # field name -> type
    lifted_fns: dict[str, tuple[str, str]] = {}  # helper name -> (functional type, đối số tại delegate)
    taken_names = jsrc.local_names(m) | {nm for _, nm, _ in m.params}
    inherited_guess = False
    static_imported = {s.split(".")[-1] for s in ctx.static_imports}
    wild_static = any(s.endswith(".*") for s in ctx.static_imports)
    a_type = ctx.fqn + (f"<{', '.join(ctx.td.type_params)}>" if ctx.td.type_params else "")
    writes = {r.name for r in refs if r.is_write}

    for r in refs:
        key = ("method" if r.is_call else "field", r.name)
        mb = ctx.members.get(key)
        tok = t[r.idx]
        if mb is None:
            if r.is_call and r.name == m.name:
                mb = jsrc.Member("method", m.name, m.modifiers)
            elif r.name in static_imported:
                continue
            elif r.name in ctx.nested_types or r.name[:1].isupper() and not r.is_call:
                continue  # tên kiểu / hằng kiểu ENUM của lớp khác: để import xử lý
            elif ctx.td.extends or ctx.td.kind == "enum" or wild_static:
                inherited_guess = True
                if r.name[:1].isupper() and not r.is_call:
                    continue
                if m.is_static:
                    edits.append((tok.start, tok.start, f"{ctx.fqn}."))
                else:
                    needs_self = True
                    edits.append((tok.start, tok.start, "self."))
                continue
            else:
                continue  # không rõ (biến cục bộ bỏ sót, hằng từ interface...) -> để compile báo
        acc = _accessible(mb, same_pkg) or relax_private
        static_mb = "static" in mb.modifiers or ctx.td.kind == "interface" and mb.kind == "field"
        if not acc:
            if mb.kind == "field" and r.name not in writes and mb.type_text:
                if static_mb or not m.is_static:
                    lifted[r.name] = mb.type_text
                    continue
            if mb.kind == "method" and r.is_call and r.name != m.name and r.name not in taken_names \
                    and (static_mb or not m.is_static):
                fn = _lift_method(ctx, r.name)
                if fn:
                    recv = f"{ctx.fqn}::" if static_mb else "this::"
                    lifted_fns[r.name] = (fn[0], recv + r.name)
                    edits.append((tok.end, tok.end, "." + fn[1]))
                    flags.add("lifted_private_method")
                    continue
            return EngineResult(False, reason=f"inaccessible_{mb.kind}" + ("_write" if r.name in writes else ""),
                                flags=flags)
        if static_mb:
            edits.append((tok.start, tok.start, f"{ctx.fqn}."))
        else:
            needs_self = True
            edits.append((tok.start, tok.start, "self."))

    for i in jsrc.body_uses(m, "this"):
        needs_self = True
        nxt = t[i + 1].text if i + 1 < len(t) else ""
        if nxt == "(":
            return EngineResult(False, reason="this_ctor_call")
        edits.append((t[i].start, t[i].end, "self"))
    # class type params dùng trong method
    used_ids = {tk.text for tk in t}
    cls_tparams = [p for p in ctx.td.type_params if p in used_ids]
    if needs_self and m.is_static:
        return EngineResult(False, reason="static_uses_instance")
    if needs_self and jsrc.has_anonymous_class(m):
        return EngineResult(False, reason="anonymous_class_with_self")
    if needs_self and not ("public" in ctx.td.modifiers or same_pkg):
        return EngineResult(False, reason="source_class_not_visible")
    if "synchronized" in m.modifiers:
        flags.add("dropped_synchronized")
    if inherited_guess:
        flags.add("inherited_member_guess")

    # ---- dựng method chuyển đi
    body = m.src[t[m.body_open].start:t[m.body_close].end]
    off = t[m.body_open].start
    for s, e, rep in sorted(edits, key=lambda z: z[0], reverse=True):
        if s < off:
            continue
        body = body[:s - off] + rep + body[e - off:]
    # thứ tự tham số: self, tham số gốc (trừ varargs), field được nâng, varargs (phải đứng cuối)
    params, args = [], []
    if needs_self:
        params.append(f"{a_type} self")
        args.append("this")
    va_param = None
    for ty, nm, va in m.params:
        if va:
            va_param = (f"{ty.replace('...', '')}... {nm}", nm)
            continue
        params.append(f"{ty} {nm}")
        args.append(nm)
    for fname, fty in lifted.items():
        params.append(f"{fty} {fname}")
        args.append(fname)
    for hname, (fty, arg) in lifted_fns.items():
        params.append(f"{fty} {hname}")
        args.append(arg)
    if va_param:
        params.append(va_param[0])
        args.append(va_param[1])
    used_ids |= {tk.text for fty in [*lifted.values(), *(v[0] for v in lifted_fns.values())]
                 for tk in jsrc.tokenize(fty)}
    cls_tparams = list(ctx.td.type_params) if needs_self else [p for p in ctx.td.type_params if p in used_ids]
    tps = [p.strip() for p in m.type_params.strip("<>").split(",") if p.strip()] if m.type_params else []
    for p in cls_tparams:
        if p not in tps:
            tps.append(p)
    tparam_s = f"<{', '.join(tps)}> " if tps else ""
    annos = [a for a in m.annotations if a.startswith(KEEP_ANNOTATIONS)]
    throws = f" {m.throws}" if m.throws else ""
    moved = ""
    if m.javadoc:
        moved += m.javadoc + "\n"
    moved += "".join(a + "\n" for a in annos)
    moved += f"public static {tparam_s}{m.return_type} {name}({', '.join(params)}){throws} {body}"

    # ---- delegate trong A
    t_fqn = (t_pkg + "." if t_pkg else "") + t_qual
    call = f"{t_fqn}.{name}({', '.join(args)});"
    ret = "" if m.return_type == "void" else "return "
    header = m.src[:t[m.body_open].start].rstrip()
    delegate = f"{header} {{\n        {ret}{call}\n    }}"

    extra = []
    for nt in ctx.nested_types:
        if re.search(rf"\b{re.escape(nt)}\b", moved):
            extra.append(f"import {ctx.fqn}.{nt};")
    for s in ctx.static_imports:
        last = s.split(".")[-1]
        if last == "*" or re.search(rf"\b{re.escape(last)}\b", moved):
            extra.append(f"import static {s};")
    if same_file:
        extra = []  # cùng file: không thêm import
    return EngineResult(True, Fields("move", target_file_path=target_rel, moved_code=moved,
                                     refactored_code=delegate, extra_target_imports=extra,
                                     target_type=t_qual if (target_type or t_qual != t_simple) else None),
                        flags=flags)


# --------------------------------------------------------------------------- ứng viên lớp đích

@dataclass
class Candidate:
    path: str
    simple: str
    score: float
    feats: dict
    type_name: str | None = None  # None = kiểu cấp cao nhất của file; khác None = kiểu lồng (Outer.Inner)

    @property
    def key(self) -> tuple[str, str | None]:
        return (self.path, self.type_name)


DEFAULT_WEIGHTS = {"body_mentions": 1.0, "param_type": 2.0, "field_type": 1.5, "invoked_class": 2.5,
                   "same_package": 0.7, "return_type": 0.8, "util_name": 0.6, "test_pair": 0.5,
                   "test_of_mentioned": 3.0, "superclass": 2.0, "subclass": 1.5,
                   # chỉ dùng ở chế độ extended. Trọng số tiên nghiệm, CHƯA chỉnh (không chỉnh trên benchmark).
                   "same_file_enclosing": 1.0, "same_file_nested": 1.0}
INCLUDE_IF = ("body_mentions", "param_type", "field_type", "invoked_class", "same_package", "return_type",
              "test_of_mentioned", "superclass", "subclass", "same_file_enclosing", "same_file_nested")
_GENERIC_WORDS = {"Test", "Tests", "Abstract", "Base", "Impl", "Default"}


def same_file_candidates(x: dict, w: dict, body_ids: list[str]) -> list[Candidate]:
    """Chế độ extended: các kiểu khác trong cùng file với lớp nguồn (bao ngoài, lồng bên trong, anh em)."""
    src = x["sourceCodeBeforeForWhole"]
    toks = jsrc.tokenize(src)
    src_fqn = "." + x["classNameBefore"] + "."
    out = []
    for td in jsrc.find_type_decls(toks):
        if td.kind == "@interface":
            continue
        q = jsrc.qualified_name(toks, td)
        if src_fqn.endswith("." + q + "."):
            continue  # chính lớp nguồn
        enclosing = ("." + q + ".") in src_fqn  # Outer khi nguồn là Outer.Inner
        f = {k: 0 for k in w}
        f["body_mentions"] = min(5, body_ids.count(td.name))
        f["same_file_enclosing" if enclosing else "same_file_nested"] = 1
        score = sum(w[k] * v for k, v in f.items())
        out.append(Candidate(x["filePathBefore"], td.name, score, f, type_name=q))
    return out


def enumerate_candidates(x: dict, java_files: list[str], weights: dict | None = None,
                         subclasses: set[str] | None = None, contract: str = "original") -> list[Candidate]:
    """Lớp tồn tại trong cùng module, được method/ lớp nguồn nhắc tới, hoặc cùng package."""
    w = {**DEFAULT_WEIGHTS, **(weights or {})}
    src_path = x["filePathBefore"]
    mroot = bench.module_root(src_path)
    sset = bench.source_set(src_path)
    pkg_dir = src_path.rsplit("/", 1)[0]
    m = jsrc.parse_method(x["sourceCodeBeforeRefactoring"])
    body_ids = [tk.text for tk in jsrc.tokenize(x["sourceCodeBeforeRefactoring"]) if tk.kind == "id"]
    param_types = set()
    ret_types = set()
    if m:
        for ty, _, _ in m.params:
            param_types |= jsrc.type_names_used(ty)
        ret_types = jsrc.type_names_used(m.return_type)
    ctx, _ = build_source_ctx(x)
    field_types = set()
    if ctx:
        used = set(body_ids)
        for (k, nm), mb in ctx.members.items():
            if k == "field" and nm in used:
                field_types |= jsrc.type_names_used(mb.type_text)
    invoked = set()
    for s in x.get("invokedMethodSet") or []:
        mm = re.search(r"methodSignature:\s*([\w.$]+)#", s)
        if mm:
            invoked.add(mm.group(1).split(".")[-1])
    src_simple = src_path.rsplit("/", 1)[-1][:-5]
    mentioned = set(body_ids) | param_types | ret_types | invoked
    superclass = ctx.td.extends if ctx else None
    src_words = set(re.findall(r"[A-Z][a-z]+", src_simple)) - _GENERIC_WORDS
    subclasses = subclasses or set()
    out = []
    for p in java_files:
        if p == src_path or bench.module_root(p) != mroot:
            continue
        if sset == "main" and bench.source_set(p) == "test":
            continue
        if p.endswith("package-info.java") or p.endswith("module-info.java"):
            continue
        simple = p.rsplit("/", 1)[-1][:-5]
        same_pkg = p.rsplit("/", 1)[0] == pkg_dir
        f = {
            "body_mentions": min(5, body_ids.count(simple)),
            "param_type": int(simple in param_types),
            "field_type": int(simple in field_types),
            "invoked_class": int(simple in invoked),
            "same_package": int(same_pkg),
            "return_type": int(simple in ret_types),
            "util_name": int(bool(re.search(r"(Utils?|Helper|Support|Tests?Util)$", simple))),
            "test_pair": int(sset == "test" and simple.endswith("Test") and simple != src_simple
                             and bool(set(re.findall(r"[A-Z][a-z]+", simple)) & src_words)),
            # lớp test của một lớp được method nhắc tới: Uncheck -> UncheckTest
            "test_of_mentioned": int(sset == "test" and bool(re.sub(r"Tests?$", "", simple) in mentioned)
                                     and simple.endswith(("Test", "Tests"))),
            "superclass": int(simple == superclass),
            "subclass": int(simple in subclasses),
        }
        if not any(f.get(k) for k in INCLUDE_IF):
            continue
        score = sum(w[k] * v for k, v in f.items())
        out.append(Candidate(p, simple, score, f))
    if contract == "extended":
        out.extend(same_file_candidates(x, w, body_ids))
    out.sort(key=lambda c: (-c.score, c.path, c.type_name or ""))
    return out


def recall_at_k(rank: list[Candidate], gold_path: str, ks=(1, 3, 5, 10), gold_type: str | None = None) -> dict:
    """gold_type (tên đầy đủ của lớp đích, có package) chỉ dùng khi xếp hạng có kiểu lồng (chế độ extended)."""
    def hit(c):
        if c.path != gold_path:
            return False
        if c.type_name is None or gold_type is None:
            return c.type_name is None or gold_type is None
        return gold_type.endswith("." + c.type_name) or gold_type == c.type_name
    paths = [c.path for c in rank]
    pos = next((i + 1 for i, c in enumerate(rank) if hit(c)), None)
    return {f"R@{k}": int(pos is not None and pos <= k) for k in ks} | {"rank": pos, "n_cand": len(paths)}
