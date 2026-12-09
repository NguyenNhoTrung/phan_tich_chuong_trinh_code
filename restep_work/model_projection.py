"""Ước tính số thành công khi đổi model, từ phân bố tầng trượt của gpt-4o-mini.

Mô hình: một đầu ra trượt ở tầng s được model khác "sửa" với xác suất r_s; đầu ra đã sửa phải qua các tầng sau
với tỷ lệ qua có điều kiện quan sát được của chính nhánh đó (cùng tập Move / ngoài Move).
Model yếu: mất một tỷ lệ L thành công hiện có của phần do LLM viết mã.
Chạy:  python -I restep_work/model_projection.py
Nhánh không gọi LLM (Z, D) giữ nguyên. C trên Move route engine: chỉ đổi theo lựa chọn ứng viên.
"""
import sys, collections
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else str(__import__("pathlib").Path(__file__).resolve().parent))
import budget_ablation as b

ORDER = ["parse", "struct", "rm", "build"]

def stage(r):
    p = r.get("passed") or {}
    for k in ORDER + ["test"]:
        if k in p and not p[k]:
            return "build" if k == "test" else k
    return "ok" if r.get("official") else "build"

def kind(r, s):
    if s != "struct":
        return s
    m = r.get("message") or ""
    if "equals source file" in m:
        return "same_file"       # giao ước gốc chặn; không sửa được ở giao ước gốc
    if "does not exist" in m:
        return "halluc"
    return "struct"

def cond_pass(rs):
    """P(qua hết | đã qua tầng s), cho từng s."""
    c = collections.Counter(stage(r) for r in rs)
    out = {}
    for i, s in enumerate(ORDER):
        later = sum(c[t] for t in ORDER[i + 1:]) + c["ok"]
        out[s] = c["ok"] / later if later else 0
    return out

SCEN = {
    # r: tỷ lệ sửa theo loại lỗi; low/high
    "Mạnh": {"low": dict(parse=.5, halluc=.4, struct=.2, same_file=0, rm=.15, build=.2),
             "high": dict(parse=.9, halluc=.8, struct=.4, same_file=0, rm=.35, build=.45)},
    "Suy luận": {"low": dict(parse=.6, halluc=.5, struct=.3, same_file=0, rm=.2, build=.3),
                 "high": dict(parse=.95, halluc=.9, struct=.5, same_file=0, rm=.45, build=.55)},
}
WEAK = {"low": .6, "high": .3}          # tỷ lệ mất thành công của phần LLM tự viết mã
WEAK_ENGINE = {"low": .15, "high": .0}  # C route engine: mất do chọn ứng viên kém hơn

# Phần lỗi build/test có thể sửa: tỷ lệ lời giải developer qua cổng theo loại (Bảng 0); Move lấy 0,5.
FIXABLE = {"Extract Method": .52, "Inline Method": .77, "Extract And Move Method": .04,
           "Move And Inline Method": 0.0, "Move And Rename Method": .41, "Move Method": .5}

def project(rs, rates, extended=False):
    cp = cond_pass(rs)
    ok = sum(1 for r in rs if r.get("official"))
    gain = 0.0
    for r in rs:
        s = stage(r)
        if s == "ok":
            continue
        k = kind(r, s)
        rate = rates.get(k, 0)
        if s == "build":
            rate *= FIXABLE.get(r["type"], .5)
        if k == "same_file" and extended:
            rate = rates["halluc"]
        gain += rate * cp[s]
    return ok + gain

def run():
    last, _ = b.load("full_original")
    arms = {}
    for (i, a, _), r in last.items():
        if b.usable(r):
            arms.setdefault(a, []).append(r)
    rows = []
    for arm in ["A", "Acand", "CFL", "C", "Z", "D"]:
        rs = arms[arm]
        for sub in ("move", "all"):
            s = [r for r in rs if sub == "all" or r["type"] in b.MOVE]
            if arm in ("Acand", "Z", "D") and sub == "all":
                continue
            base = sum(1 for r in s if r.get("official"))
            res = {"4o-mini": (base, base)}
            if arm in ("Z", "D"):
                for k in ("Yếu", "Mạnh", "Suy luận"):
                    res[k] = (base, base)
            elif arm == "C":
                eng = [r for r in s if r.get("route") == "engine"]
                llm = [r for r in s if r.get("route") != "engine"]
                e_ok = sum(1 for r in eng if r.get("official"))
                l_ok = sum(1 for r in llm if r.get("official"))
                res["Yếu"] = tuple(e_ok * (1 - WEAK_ENGINE[x]) + l_ok * (1 - WEAK[x]) for x in ("low", "high"))
                for sc in ("Mạnh", "Suy luận"):
                    res[sc] = tuple(e_ok + project(llm, SCEN[sc][x]) for x in ("low", "high"))
            else:
                res["Yếu"] = tuple(base * (1 - WEAK[x]) for x in ("low", "high"))
                for sc in ("Mạnh", "Suy luận"):
                    res[sc] = tuple(project(s, SCEN[sc][x]) for x in ("low", "high"))
            rows.append((arm, sub, len(s), res))
    for arm, sub, n, res in rows:
        cells = []
        for k in ("4o-mini", "Yếu", "Mạnh", "Suy luận"):
            lo, hi = res[k]
            cells.append(f"{round(lo)}" if round(lo) == round(hi) else f"{round(lo)}-{round(hi)}")
        print(arm, sub, n, *cells, sep=" | ")
    # giao ước mở rộng, Move: A và C
    ext, _ = b.load("full_extended")
    for arm in ("A", "C"):
        s = [r for (i, a, _), r in ext.items() if a == arm and b.usable(r) and r["type"] in b.MOVE]
        base = sum(1 for r in s if r.get("official"))
        out = [str(base)]
        if arm == "A":
            out.append("-".join(str(round(base * (1 - WEAK[x]))) for x in ("low", "high")))
            for sc in ("Mạnh", "Suy luận"):
                out.append("-".join(str(round(project(s, SCEN[sc][x], True))) for x in ("low", "high")))
        else:
            eng = [r for r in s if r.get("route") == "engine"]
            llm = [r for r in s if r.get("route") != "engine"]
            e_ok = sum(1 for r in eng if r.get("official")); l_ok = sum(1 for r in llm if r.get("official"))
            out.append("-".join(str(round(e_ok * (1 - WEAK_ENGINE[x]) + l_ok * (1 - WEAK[x]))) for x in ("low", "high")))
            for sc in ("Mạnh", "Suy luận"):
                out.append("-".join(str(round(e_ok + project(llm, SCEN[sc][x], True))) for x in ("low", "high")))
        print("EXT", arm, len(s), *out, sep=" | ")
    # tầng trượt
    for arm in ("A", "Acand", "CFL", "C"):
        for sub in ("move", "other"):
            s = [r for r in arms[arm] if (r["type"] in b.MOVE) == (sub == "move")]
            if not s:
                continue
            c = collections.Counter(kind(r, stage(r)) for r in s)
            print("STAGE", arm, sub, dict(c), {k: round(v, 2) for k, v in cond_pass(s).items()})

run()
