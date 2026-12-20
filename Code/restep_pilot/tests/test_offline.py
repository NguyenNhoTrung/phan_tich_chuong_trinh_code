"""Kiểm thử không cần repo, không cần key:  python -m pytest restep_pilot/tests -q  (hoặc chạy trực tiếp)."""
import pytest

from restep_pilot import bench, config, engine, harness, jsrc, metrics
from restep_pilot import stats

SRC = """package com.a;

import java.util.List;
import static java.util.Objects.requireNonNull;

public class Foo<T> {
    private final int size;
    int count;
    public static final String NAME = "x";
    private List<T> items;

    /** Doc. */
    @Override
    public int compute(int k, String... rest) {
        int local = k + size;
        count++;
        requireNonNull(rest);
        return local + helper(k) + NAME.length() + this.count + items.size();
    }

    public int helper(int z) { return z; }
}
"""
METHOD = SRC[SRC.index("/** Doc. */"):SRC.index("    public int helper")].rstrip()
TARGET = """package com.b;

public class Bar {
    public void other() {}
}
"""

can_du_lieu = pytest.mark.skipif(not config.BENCH_JSON.exists(), reason="cần gói SWE-Refactor (SWEREF_PAPER)")


def _x(method=METHOD):
    return {"type": "Move Method", "sourceCodeBeforeForWhole": SRC, "sourceCodeBeforeRefactoring": method,
            "classNameBefore": "com.a.Foo", "methodNameBefore": "com.a.Foo#compute",
            "filePathBefore": "src/main/java/com/a/Foo.java", "filePathAfter": "src/main/java/com/b/Bar.java",
            "description": "Move Method\tpublic compute(k int) : int from class com.a.Foo to public compute(k int) : int from class com.b.Bar",
            "invokedMethodSet": [], "projectName": "p", "uniqueId": "u"}


def test_members():
    toks = jsrc.tokenize(SRC)
    td = jsrc.find_type(toks, "Foo")
    names = {(m.kind, m.name) for m in jsrc.members_of(toks, td)}
    assert ("field", "size") in names and ("field", "items") in names and ("method", "helper") in names
    assert td.type_params == ["T"]



def test_sd_move_write_inaccessible_fails():
    r = engine.sd_move(_x(), "src/main/java/com/b/Bar.java", TARGET)
    assert not r.ok and r.reason.startswith("inaccessible_field_write")


def test_sd_move_same_package_ok():
    tgt = TARGET.replace("package com.b;", "package com.a;")
    m2 = METHOD.replace("count++;", "")
    src2 = SRC.replace("count++;\n", "")
    x = _x(m2)
    x["sourceCodeBeforeForWhole"] = src2
    r = engine.sd_move(x, "src/main/java/com/a/Bar.java", tgt)
    assert r.ok, r.reason
    mc, dl = r.fields.moved_code, r.fields.refactored_code
    assert "public static <T> int compute(com.a.Foo<T> self, int k, int size, List<T> items, String... rest)" in mc, mc
    assert "self.count" in mc and "self.helper(k)" in mc and "com.a.Foo.NAME" in mc
    assert "+ size" in mc and "List<T> items" in mc  # private chỉ đọc -> tham số
    assert "@Override" not in mc
    assert "return com.a.Bar.compute(this, k, size, items, rest);" in dl, dl
    assert "import static java.util.Objects.requireNonNull;" in r.fields.extra_target_imports
    f, msg = harness.parse_output("Move Method", "#" * 26 + "\nsrc/main/java/com/a/Bar.java\n" + "#" * 26 + "\n" + mc
                                  + "\n" + "#" * 26 + "\n" + dl + "\n" + "#" * 26)
    assert f is not None, msg


def test_array_field_types():
    s = "class A { private static final byte[] BYTES = {1}; int[][] g; int c[] = null, d; String[] a, b; }"
    toks = jsrc.tokenize(s)
    got = {m.name: m.type_text for m in jsrc.members_of(toks, jsrc.find_type(toks, "A"))}
    assert got == {"BYTES": "byte[]", "g": "int[][]", "c": "int", "d": "int", "a": "String[]", "b": "String[]"}


HELPER_SRC = """package com.a;

public class FooTest {
    private static final byte[] BYTES = {1, 2};

    private java.io.InputStream newStream() {
        return new java.io.ByteArrayInputStream(BYTES);
    }

    private int twice(int v) { return 2 * v; }

    private void boom() throws java.io.IOException { }

    public void testRead() {
        final java.io.InputStream s = newStream();
        int n = twice(BYTES.length);
    }

    public void testBoom() throws Exception {
        boom();
    }
}
"""


def _xh(method_name):
    src_m = bench.find_method_in(HELPER_SRC, method_name)
    x = _x(src_m)
    x.update(sourceCodeBeforeForWhole=HELPER_SRC, classNameBefore="com.a.FooTest",
             filePathBefore="src/test/java/com/a/FooTest.java")
    return x


def test_sd_move_lifts_private_helper():
    r = engine.sd_move(_xh("testRead"), "src/test/java/com/b/Bar.java", TARGET)
    assert r.ok, r.reason
    assert "lifted_private_method" in r.flags
    mc, dl = r.fields.moved_code, r.fields.refactored_code
    assert ("public static void testRead(byte[] BYTES, java.util.function.Supplier<java.io.InputStream> newStream, "
            "java.util.function.Function<Integer, Integer> twice)") in mc, mc
    assert "newStream.get()" in mc and "twice.apply(BYTES.length)" in mc
    assert "com.b.Bar.testRead(BYTES, this::newStream, this::twice);" in dl, dl


def test_sd_move_no_lift_when_helper_throws():
    r = engine.sd_move(_xh("testBoom"), "src/test/java/com/b/Bar.java", TARGET)
    assert not r.ok and r.reason == "inaccessible_method"


@can_du_lieu
def test_parse_decision_real():
    x = next(x for x in bench.load_bench() if x["type"] == "Move And Rename Method")
    d = bench.parse_decision(x)
    assert d.target_class and d.new_name and d.target_path


@can_du_lieu
def test_decisions_coverage():
    miss = [x["type"] for x in bench.load_bench() if x["type"] in ("Move Method", "Move And Rename Method",
            "Extract And Move Method") and not bench.parse_decision(x).target_class]
    assert len(miss) == 0, miss[:5]
    ext = [x for x in bench.load_bench() if x["type"] == "Extract Method"]
    got = sum(bench.parse_decision(x).extracted_code is not None for x in ext)
    assert got / len(ext) > 0.9, got


def test_alignment_published_move():
    x = _x()
    f = harness.Fields("move", target_file_path="src/main/java/com/b/Bar.java")
    assert metrics.alignment(x, f)["target_match"] is True


def test_stats():
    assert abs(stats.mcnemar_exact(10, 2) - 0.0386) < 1e-3
    assert stats.prob_better(10, 2) > 0.98
    assert stats.required_n(0.1, 0.3) > 100
    rows = [{"stratum": "s", "base": False, "new": i % 2 == 0} for i in range(20)]
    p = stats.stratified_projection(rows, {"s": 100}, n_boot=500)
    assert 30 < p["delta_proj"] < 70
    assert stats.sequential_decision(30, 2, look=2, n=100)["verdict"] == "GO"


if __name__ == "__main__":
    import inspect, sys
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and inspect.isfunction(fn):
            try:
                fn(); print("ok  ", name)
            except Exception as e:
                fails += 1; print("FAIL", name, type(e).__name__, e)
    sys.exit(1 if fails else 0)
