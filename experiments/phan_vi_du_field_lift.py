"""Phản ví dụ cho tính bảo toàn hành vi của engine Move, và số lời giải thật có thể gặp tình huống đó.

Engine nâng field không truy cập được mà method chỉ đọc thành tham số; giá trị được đọc ở lời gọi delegate,
tức TRƯỚC khi thân method chạy. Nếu thân gọi một method khác làm đổi field đó rồi mới đọc, kết quả khác bản gốc.

  python experiments/phan_vi_du_field_lift.py            chạy phản ví dụ bằng javac/java (cần JDK >= 8 trong PATH)
  python experiments/phan_vi_du_field_lift.py --dem      đếm trên runs/ (cần dữ liệu SWE-Refactor, biến SWEREF_PAPER)
"""
import collections
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "restep_work")]
from restep_pilot import engine, jsrc  # noqa: E402

METHOD = """public int bump() {
        inc();
        return n;
    }"""
SRC = """package com.a;

public class Counter {
    private int n;

    public void inc() { n++; }

    %s

    public static void main(String[] a) { System.out.println(new Counter().bump()); }
}
""" % METHOD
TARGET = """package com.b;

public class Target {
}
"""


def phan_vi_du() -> tuple[str, str]:
    """Trả về (đầu ra trước refactoring, đầu ra sau refactoring)."""
    x = {"type": "Move Method", "sourceCodeBeforeForWhole": SRC, "sourceCodeBeforeRefactoring": METHOD,
         "classNameBefore": "com.a.Counter", "methodNameBefore": "com.a.Counter#bump",
         "filePathBefore": "src/main/java/com/a/Counter.java", "filePathAfter": "src/main/java/com/b/Target.java",
         "description": "", "invokedMethodSet": [], "projectName": "p", "uniqueId": "u"}
    r = engine.sd_move(x, "src/main/java/com/b/Target.java", TARGET)
    assert r.ok, r.reason
    print("Engine chấp nhận. Method ở lớp đích:\n" + r.fields.moved_code)
    print("Method gốc sau refactoring:\n" + r.fields.refactored_code)
    out = []
    for src, tgt in ((SRC, TARGET),
                     (SRC.replace(METHOD, r.fields.refactored_code),
                      TARGET.rstrip()[:-1] + r.fields.moved_code + "\n}\n")):
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t)
            (d / "Counter.java").write_text(src, encoding="utf-8")
            (d / "Target.java").write_text(tgt, encoding="utf-8")
            subprocess.run(["javac", "-d", str(d), str(d / "Counter.java"), str(d / "Target.java")], check=True)
            out.append(subprocess.run(["java", "-cp", str(d), "com.a.Counter"], check=True,
                                      capture_output=True, text=True).stdout.strip())
    return out[0], out[1]


def dem() -> None:
    from cluster_bootstrap import MOVE, latest, official
    from restep_pilot import bench
    data = {bench.iid(x): x for x in bench.load_bench()}
    for run in ("full_original", "full_extended"):
        c = collections.Counter()
        for (i, arm), r in latest(run).items():
            if arm != "C" or r["type"] not in MOVE or r.get("route") != "engine" or not r.get("fields"):
                continue
            c["engine"] += 1
            ok = official(r) is True
            c["engine, đạt"] += ok
            x = data[i]
            m0 = jsrc.parse_method(x["sourceCodeBeforeRefactoring"])
            m1 = jsrc.parse_method(r["fields"]["moved_code"])
            p0 = {n for _, n, _ in m0.params}
            lifted = {n for _, n, _ in m1.params} - p0 - {"self"}
            ctx, _ = engine.build_source_ctx(x)
            mut = {n for n in lifted if ("field", n) in ctx.members
                   and "final" not in ctx.members[("field", n)].modifiers}
            if not {n for n in lifted if ("field", n) in ctx.members}:
                continue
            c["có field được nâng"] += 1
            c["có field được nâng, đạt"] += ok
            if mut:
                c["field được nâng không final"] += 1
                c["field được nâng không final, đạt"] += ok
        print(run, dict(c))


if __name__ == "__main__":
    if "--dem" in sys.argv:
        dem()
    else:
        a, b = phan_vi_du()
        print(f"Trước refactoring in ra {a}; sau refactoring in ra {b}.")
        print("Hành vi ĐỔI" if a != b else "Hành vi giữ nguyên")
