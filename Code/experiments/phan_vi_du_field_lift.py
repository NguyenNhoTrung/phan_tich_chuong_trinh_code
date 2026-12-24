"""Hai phản ví dụ cho tính bảo toàn hành vi của engine Move, và số lời giải thật có thể gặp tình huống thứ nhất.

1. Nâng field, vi phạm điều kiện (ii) của Mệnh đề 3. Engine nâng field không truy cập được mà method chỉ đọc thành tham số; giá trị được đọc ở lời gọi delegate,
tức TRƯỚC khi thân method chạy. Nếu thân gọi một method khác làm đổi field đó rồi mới đọc, kết quả khác bản gốc.
2. Khởi tạo tĩnh, vi phạm điều kiện (v). Delegate gọi method static của lớp đích nên JVM khởi tạo lớp đó. Nếu khối
static của lớp đích có hiệu ứng phụ và lớp chưa được khởi tạo, chương trình có thêm hiệu ứng mà bản gốc không có.

  python experiments/phan_vi_du_field_lift.py            chạy hai phản ví dụ bằng javac/java (cần JDK >= 8; tự tìm ở JAVA_HOME, PATH, Homebrew)
  python experiments/phan_vi_du_field_lift.py --dem      đếm trên runs/ (cần dữ liệu SWE-Refactor, biến SWEREF_PAPER)
"""
import collections
import os
import pathlib
import shutil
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

METHOD_TINH = """public int twice(int x) {
        return 2 * x;
    }"""
SRC_TINH = """package com.a;

public class Counter {
    %s

    public static void main(String[] a) { System.out.println(new Counter().twice(21)); }
}
""" % METHOD_TINH
TARGET_TINH = """package com.b;

public class Target {
    static { System.out.println("Target init"); }
}
"""


def tim_jdk() -> tuple[str, str]:
    """Đường dẫn (javac, java) chạy được. Trên macOS, /usr/bin/javac có thể chỉ là lệnh giữ chỗ nên phải chạy thử."""
    thu_muc = [pathlib.Path(os.environ["JAVA_HOME"]) / "bin"] if os.environ.get("JAVA_HOME") else []
    if shutil.which("javac"):
        thu_muc.append(pathlib.Path(shutil.which("javac")).parent)
    for goc in ("/opt/homebrew/opt", "/usr/local/opt"):
        thu_muc += [p / "bin" for p in sorted(pathlib.Path(goc).glob("openjdk*"))]
    for d in thu_muc:
        lenh = str(d / "javac"), str(d / "java")
        try:
            if all(subprocess.run([x, "-version"], capture_output=True).returncode == 0 for x in lenh):
                return lenh
        except OSError:
            continue
    sys.exit("Không tìm thấy JDK (>= 8). Cài JDK rồi đặt JAVA_HOME hoặc thêm javac/java vào PATH; xem Code/INSTALL.md.")


def phan_vi_du(ten: str = "bump", METHOD: str = METHOD, SRC: str = SRC, TARGET: str = TARGET) -> tuple[str, str]:
    """Trả về (đầu ra trước refactoring, đầu ra sau refactoring)."""
    x = {"type": "Move Method", "sourceCodeBeforeForWhole": SRC, "sourceCodeBeforeRefactoring": METHOD,
         "classNameBefore": "com.a.Counter", "methodNameBefore": f"com.a.Counter#{ten}",
         "filePathBefore": "src/main/java/com/a/Counter.java", "filePathAfter": "src/main/java/com/b/Target.java",
         "description": "", "invokedMethodSet": [], "projectName": "p", "uniqueId": "u"}
    r = engine.sd_move(x, "src/main/java/com/b/Target.java", TARGET)
    assert r.ok, r.reason
    print("Engine chấp nhận. Method ở lớp đích:\n" + r.fields.moved_code)
    print("Method gốc sau refactoring:\n" + r.fields.refactored_code)
    javac, java = tim_jdk()
    out = []
    for src, tgt in ((SRC, TARGET),
                     (SRC.replace(METHOD, r.fields.refactored_code),
                      TARGET.rstrip()[:-1] + r.fields.moved_code + "\n}\n")):
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t)
            (d / "Counter.java").write_text(src, encoding="utf-8")
            (d / "Target.java").write_text(tgt, encoding="utf-8")
            subprocess.run([javac, "-d", str(d), str(d / "Counter.java"), str(d / "Target.java")], check=True)
            out.append(subprocess.run([java, "-cp", str(d), "com.a.Counter"], check=True,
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
        for tieu_de, ts, dung in (
                ("1. Nâng field", ("bump", METHOD, SRC, TARGET), ("1", "0")),
                ("2. Khởi tạo tĩnh của lớp đích", ("twice", METHOD_TINH, SRC_TINH, TARGET_TINH), ("42", "Target init\n42"))):
            print(f"\n== {tieu_de} ==")
            a, b = phan_vi_du(*ts)
            print(f"Trước refactoring in ra {' / '.join(a.splitlines())}; sau refactoring in ra {' / '.join(b.splitlines())}.")
            print("Hành vi ĐỔI" if a != b else "Hành vi giữ nguyên")
            assert (a, b) == dung, "kết quả khác với phản ví dụ mô tả trong bài"
