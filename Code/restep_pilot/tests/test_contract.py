"""Kiểm thử chế độ chấm extended (move sang kiểu lồng / kiểu bao ngoài trong cùng file) và các quy tắc công bằng.
Không cần repo, không cần key."""
from pathlib import Path

import pytest

from restep_pilot import config, engine, harness, jsrc, metrics, prompts

NESTED = """package com.g;

import java.util.List;

public class ListTest {
    private int base = 1;

    public static class BasicTests {
        private int k = 2;

        public void testSize() {
            int z = k + 1;
            System.out.println(z);
        }
    }

    static class Other {
        void other() {}
    }

    public void helper() {}
}
"""
METHOD = """        public void testSize() {
            int z = k + 1;
            System.out.println(z);
        }"""
PATH = "guava-tests/test/com/g/ListTest.java"

can_du_lieu = pytest.mark.skipif(not config.BENCH_JSON.exists(), reason="cần gói SWE-Refactor (SWEREF_PAPER)")


def _x():
    return {"type": "Move Method", "sourceCodeBeforeForWhole": NESTED, "sourceCodeBeforeRefactoring": METHOD,
            "classNameBefore": "com.g.ListTest.BasicTests", "methodNameBefore": "com.g.ListTest.BasicTests#testSize",
            "filePathBefore": PATH, "filePathAfter": PATH,
            "description": "Move Method\tpublic testSize() : void from class com.g.ListTest.BasicTests to "
                           "public testSize() : void from class com.g.ListTest",
            "invokedMethodSet": [], "projectName": "p", "uniqueId": "u"}


def test_qualified_names():
    toks = jsrc.tokenize(NESTED)
    td = jsrc.find_type_qualified(toks, "com.g.ListTest.BasicTests")
    assert td is not None and jsrc.qualified_name(toks, td) == "ListTest.BasicTests"
    assert jsrc.qualified_name(toks, jsrc.find_type_qualified(toks, "com.g.ListTest")) == "ListTest"
    assert jsrc.is_nested_static(toks, td)


def test_engine_inner_to_outer_same_file():
    # nguồn là lớp lồng, đích là lớp bao ngoài cùng file: k là private của lớp lồng -> truy cập được trong cùng file
    r = engine.sd_move(_x(), PATH, NESTED, target_type="com.g.ListTest")
    assert r.ok, r.reason
    assert "same_file" in r.flags
    assert r.fields.target_type == "ListTest"
    assert "public static void testSize(com.g.ListTest.BasicTests self)" in r.fields.moved_code
    assert "com.g.ListTest.testSize(this);" in r.fields.refactored_code
    assert r.fields.extra_target_imports == []


def test_engine_original_contract_targets_file_type():
    # giao ước gốc (không target_type): kiểu đích = kiểu cùng tên file, như harness gốc
    r = engine.sd_move(_x(), PATH, NESTED)
    assert r.ok and r.fields.target_type is None


def test_assemble_same_file(tmp_path: Path):
    (tmp_path / PATH).parent.mkdir(parents=True)
    (tmp_path / PATH).write_text(NESTED)
    x = _x()
    f = engine.sd_move(x, PATH, NESTED, target_type="com.g.ListTest").fields
    # original: từ chối như harness gốc
    a, msg = harness.assemble(x, f, tmp_path, "original")
    assert a is None and msg == "target file equals source file"
    # extended: một file, có delegate và method mới nằm trong ListTest (không nằm trong BasicTests)
    a, msg = harness.assemble(x, f, tmp_path, "extended")
    assert a is not None, msg
    out = a.files_for_build[PATH]
    assert jsrc.braces_balanced(out)
    toks = jsrc.tokenize(out)
    outer = jsrc.find_type(toks, "ListTest")
    inner = jsrc.find_type(toks, "BasicTests")
    pos = out.index("public static void testSize(")
    assert toks[outer.body_open].start < pos < toks[outer.body_close].start
    assert not (toks[inner.body_open].start < pos < toks[inner.body_close].start)
    assert a.rm_args[0] == "-scr"
    rm_after = Path(a.rm_args[3]).read_text()
    assert "com.g.ListTest.testSize(this)" not in rm_after  # bản cho RM: method gốc biến mất (move thật)


def test_parse_output_extended_reads_target_type():
    out = ("##########################\n" + PATH + "\n##########################\n"
           "class ListTest {\n public static void testSize(ListTest.BasicTests self) { }\n}\n"
           "##########################\n public void testSize() { ListTest.testSize(this); }\n"
           "##########################\n")
    f, msg = harness.parse_output("Move Method", out, "extended")
    assert f is not None, msg
    assert f.target_type == "ListTest"
    f0, _ = harness.parse_output("Move Method", out, "original")
    assert f0.target_type is None


def test_alignment_checks_type_not_only_file():
    x = _x()
    good = harness.Fields("move", target_file_path=PATH, moved_code="x", refactored_code="y", target_type="ListTest")
    bad = harness.Fields("move", target_file_path=PATH, moved_code="x", refactored_code="y",
                         target_type="ListTest.Other")
    assert metrics.alignment(x, good)["target_match"] is True
    assert metrics.alignment(x, bad)["target_match"] is False
    assert metrics.alignment(x, bad)["target_file_match"] is True


def test_same_file_candidates_only_extended():
    x = _x()
    orig = engine.enumerate_candidates(x, [PATH, "guava-tests/test/com/g/Foo.java",
                                           "guava-tests/test/com/zz/Far.java"], contract="original")
    assert all(c.type_name is None for c in orig)
    ext = engine.enumerate_candidates(x, [PATH], contract="extended")
    names = {c.type_name for c in ext}
    assert "ListTest" in names and "ListTest.Other" in names and "ListTest.BasicTests" not in names
    rk = engine.recall_at_k(ext, PATH, gold_type="com.g.ListTest")
    assert rk["rank"] is not None


def test_candidate_text_identical_for_C_and_Acand():
    x = _x()
    cands = engine.enumerate_candidates(x, [PATH], contract="extended")
    block = prompts.candidates_block(cands, 5)
    dp = prompts.decide_prompt(x, cands, 5, False)
    for ln in prompts.candidate_lines(cands, 5):
        assert ln in block and ln in dp


def test_extended_prompt_note_only_for_move():
    x = _x()
    p = "Task...\nInstructions:\n1. do\n2. If refactoring is performed, output..."
    assert prompts.EXTENDED_NOTE in prompts.extend_prompt(p, x, "extended")
    assert prompts.extend_prompt(p, x, "original") == p
    assert prompts.extend_prompt(p, {**x, "type": "Extract Method"}, "extended") == p


def test_infra_reason():
    assert harness.infra_reason("[ERROR] Could not acquire lock(s)").startswith("lock")
    assert harness.infra_reason("Timeout waiting to lock journal cache").startswith("lock")
    assert harness.infra_reason("The forked VM terminated without properly saying goodbye").startswith("fork")
    assert harness.infra_reason("Not in GZIP format").startswith("cache")
    # lỗi compile thật không bị đổ cho hạ tầng
    assert harness.infra_reason("[ERROR] /a/B.java:[19,35] cannot find symbol\nCOMPILATION ERROR\n"
                                "Could not acquire lock") is None


def test_official_counts_early_failures_as_false():
    v = harness.Verdict("", {"parse": False})
    assert v.official is False  # LLM sai định dạng = thất bại, không bị loại khỏi mẫu số
    assert harness.Verdict("parse", {"parse": True, "struct": False}).official is False
    assert harness.Verdict("struct", {"parse": True, "struct": True, "rm": False}).official is False
    assert harness.Verdict("rm", {"parse": True, "struct": True, "rm": True}).official is None
    assert harness.Verdict("build", {"parse": True, "struct": True, "rm": True, "build": True}).official is True


@can_du_lieu
def test_rendered_prompt_matches_majority_stored_format():
    """Prompt dựng lại phải trùng prompt đã lưu (dạng đa số) trừ phần project structure."""
    import re
    from restep_pilot import bench
    sp = prompts.stored_prompts()
    by = bench.bench_by_id()
    byi = {bench.iid(x): x for x in by.values()}
    norm = lambda s: re.sub(r"Project Structure:\n\[.*?\]\n", "", s, flags=re.S).strip()  # noqa: E731
    checked = matched = 0
    for i, st in sp.items():
        x = byi[i]
        if "No need to refactor" in st or x["type"] == "Move And Inline Method":
            continue
        checked += 1
        matched += norm(st) == norm(prompts._render(x, []))
        if checked >= 200:
            break
    assert checked > 50 and matched / checked > 0.95, (matched, checked)


# --------------------------------------------------------------------------- SiteMatch cho Inline Method
INL_BEFORE = """class K {
    private int helper(int a) { return a + 1; }
    int f(int x) { return helper(x) * 2; }
    int g(int x) { Runnable r = new Runnable() { public void run() { helper(x); } }; return helper(x); }
}
"""
INL_DEV = INL_BEFORE.replace("return helper(x) * 2;", "return (x + 1) * 2;")


def _inl_x():
    return {"type": "Inline Method", "description": "Inline Method\tprivate helper(a int) : int inlined to f(x int) : int in class K",
            "classNameBefore": "K", "methodNameBefore": "K#helper", "sourceCodeBeforeForWhole": INL_BEFORE,
            "sourceCodeAfterForWhole": INL_DEV}


def test_inline_sitematch():
    x = _inl_x()
    assert metrics.inline_sites(INL_BEFORE, INL_DEV, "helper") == {"f"}
    assert metrics.alignment(x, harness.Fields("inline", refactored_code=INL_DEV))["aligned"] is True
    # inline nhầm chỗ (g) -> không khớp; lời gọi trong lớp vô danh tính cho method run(), không phải g
    wrong = INL_BEFORE.replace("return helper(x);", "return x + 1;")
    r = metrics.alignment(x, harness.Fields("inline", refactored_code=wrong))
    assert r["aligned"] is False and r["inline_sites"] == ["g"]
    # không đổi gì -> không khớp
    assert metrics.alignment(x, harness.Fields("inline", refactored_code=INL_BEFORE))["aligned"] is False


# --------------------------------------------------------------------------- engine Extract (v5)
EXT_M = """    public int total(List<Integer> xs, int k) {
        int s = 0;
        for (int v : xs) {
            s += v * k;
        }
        int bonus = s > 100 ? 10 : 0;
        System.out.println(s);
        return s + bonus;
    }"""


def test_extract_engine_output_and_preconditions():
    from restep_pilot import engine_extract as E
    an, frs = E.ranked_fragments(EXT_M)
    assert an is not None and frs
    # đoạn [int s = 0; for ...] : biến ra s (khai báo bên trong đoạn), tham số xs, k
    f, why = an.analyze(0, 0, 1)
    assert f is not None, why
    assert f.out[:2] == ("int", "s") and [n for _, n in f.params] == ["xs", "k"]
    x = {"sourceCodeBeforeForWhole": "class Q {\n" + EXT_M + "\n}\n", "type": "Extract Method"}
    r = E.apply(x, an, f, "sumScaled")
    assert r.ok and "int s = sumScaled(xs, k);" in r.code
    assert "private int sumScaled(List<Integer> xs, int k) {" in r.code and "return s;" in r.code
    # hai biến ra (s và bonus đều dùng sau) -> không khả thi
    f2, why2 = an.analyze(0, 0, 2)
    assert f2 is None and "output" in why2
    # đuôi có return -> giữ return, lời gọi thành `return m(...)`
    f3, _ = an.analyze(0, 3, 4)
    assert f3 is not None and f3.tail_return
    assert "return report(s, bonus);" in E.apply(x, an, f3, "report").code
