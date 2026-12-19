"""Thang kiểm tra (verification ladder), đi từ rẻ tới đắt; dừng ở tầng đầu tiên thất bại.

L0 parse    : tách được các khối theo định dạng prompt, mã cân ngoặc          (~0 s)
L1 struct   : file đích tồn tại, method public static, có gọi method mới, ...  (~0 s, cần repo)
L2 rm       : RefactoringMiner phát hiện đúng loại (đúng lệnh -scr/-spr gốc)   (~5–30 s, không build)
L3 build    : build + test bằng compileCommand của benchmark                  (phút)

Cổng chính thức = L2 ∧ L3. Phần ghép mã (assemble_*) chép theo logic của llm_refactoring.py để chấm
giống harness gốc; khác biệt duy nhất có chủ đích: tên lớp đích lấy group(2) (bản gốc group(1) cho ra
`import pkg.class;`). P4 (`cli.py audit-harness`) đo mức khớp với số đã công bố.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import repo
from . import bench
from . import config
from . import jsrc

LEVELS = ("parse", "struct", "rm", "build")
# original: đúng giao ước prompt + harness gốc (file đích phải khác file nguồn, chèn vào kiểu cấp cao nhất).
# extended: cho phép move sang kiểu lồng / kiểu bao ngoài, kể cả trong cùng file (74% bài Move của benchmark).
CONTRACTS = ("original", "extended")
_TYPE_WRAPPER = re.compile(r"\b(?:class|interface|enum|record)\s+(\w+)")
SEP = re.compile(r"#{26}")


@dataclass
class Fields:
    kind: str  # move | extract | inline | extract_move | none
    target_file_path: str | None = None
    moved_code: str | None = None  # moved/extracted method (đặt vào lớp đích)
    refactored_code: str | None = None  # method gốc sau refactor, hoặc cả lớp (inline)
    extra_target_imports: list[str] = field(default_factory=list)
    # Chế độ extended: kiểu nhận method (tên đơn hoặc Outer.Inner). None = kiểu cấp cao nhất của file đích,
    # đúng như harness gốc (chèn trước dấu '}' cuối file).
    target_type: str | None = None


@dataclass
class Verdict:
    level_reached: str  # tầng cao nhất đã QUA ("" nếu trượt parse)
    passed: dict = field(default_factory=dict)  # level -> bool
    message: str = ""
    seconds: dict = field(default_factory=dict)
    infra: bool = False  # thất bại do hạ tầng (khóa, mạng, cache hỏng...), không phải do đầu ra -> phải chạy lại

    @property
    def rm(self) -> bool | None:
        return self.passed.get("rm")

    @property
    def official(self) -> bool | None:
        if "build" not in self.passed:
            # Trượt ở bất kỳ tầng nào trước build (parse, cấu trúc, RM) là THẤT BẠI, không phải "chưa biết":
            # để None sẽ loại các ca LLM sai định dạng khỏi mẫu số và thổi phồng tỷ lệ thành công.
            if any(self.passed.get(lv) is False for lv in ("parse", "struct", "rm")):
                return False
            return None  # mọi tầng đã chạy đều qua nhưng chưa build (vd chấm ở level rm)
        return bool(self.passed.get("rm")) and bool(self.passed.get("build"))


# --------------------------------------------------------------------------- L0: tách đầu ra LLM (port)

def cleaned_blocks(s: str) -> list[str]:
    blocks = []
    for b in SEP.split(s.strip()):
        c = b.strip()
        if c.startswith("```java"):
            c = c[7:].strip()
        elif c.startswith("```"):
            c = c[3:].strip()
        if c.endswith("```"):
            c = c[:-3].strip()
        blocks.append(c)
    if blocks and not _is_java(blocks[-1]):
        blocks = blocks[:-1]
    return [b for b in blocks if b != ""] if len(blocks) > 1 else blocks


def _is_java(code: str) -> bool:
    kws = ['public', 'private', 'protected', 'class', 'interface', 'void', 'int', 'String', 'new', 'return',
           'System.out']
    return sum(k in code for k in kws) >= 2 and any(x in code for x in [';', '{', '}', '()'])


def _class_body(code: str) -> str:
    m = re.search(r'class\s+\w+\s*{(.*)}\s*$', code, re.S)
    return m.group(1).strip() if m else code


_STATIC_NAME = re.compile(r"public\s+static\s+(?:<[^>]+>\s*)?[\w\[\]<>.,? ]+?\s+(\w+)\s*\(")


def parse_output(rtype: str, text: str, contract: str = "original") -> tuple[Fields | None, str]:
    if not text or not text.strip():
        return None, "empty output"
    bl = cleaned_blocks(text)
    if rtype in ("Extract Method", "Inline Method"):
        if not bl:
            return None, "no block"
        return Fields("extract" if rtype == "Extract Method" else "inline", refactored_code=bl[-1]), ""
    if rtype in ("Move Method", "Move And Rename Method", "Extract And Move Method"):
        if len(bl) < 3:
            return None, f"expected 3 blocks, got {len(bl)}"
        path, moved, ref = bl[-3], bl[-2], bl[-1]
        ttype = None
        if contract == "extended":  # tên kiểu đích lấy từ vỏ `class X { ... }` của khối moved_class_code
            mw = _TYPE_WRAPPER.search(moved.split("{", 1)[0]) if "{" in moved else None
            ttype = mw.group(1) if mw else None
        if rtype != "Extract And Move Method":
            moved = _class_body(moved)
        if not path.endswith(".java"):
            return None, f"invalid target path: {path[:80]}"
        if "public static" not in moved:
            return None, "moved/extracted method must be public static"
        m = _STATIC_NAME.search(moved)
        if not m:
            return None, "cannot find moved method name"
        if m.group(1) not in ref:
            return None, f"refactored code does not call {m.group(1)}"
        kind = "extract_move" if rtype == "Extract And Move Method" else "move"
        return Fields(kind, target_file_path=path.strip(), moved_code=moved, refactored_code=ref,
                      target_type=ttype), ""
    return None, f"type {rtype} not supported by official harness (always fails)"


# --------------------------------------------------------------------------- ghép mã (port)

def _target_imports(moved_code: str, origin_code: str, target_code: str, origin_pkg: str,
                    origin_abs: Path) -> list[str]:
    origin_imports = re.findall(r'import\s+([\w.]+);', origin_code)
    origin_static = re.findall(r'import\s+static\s+([\w.]+);', origin_code)
    tgt_imports = set(re.findall(r'import\s+([\w.]+);', target_code))
    tgt_static = set(re.findall(r'import\s+static\s+([\w.]+);', target_code))
    used_types = set(re.findall(r'\b([A-Z][a-zA-Z0-9_]*)\b', moved_code))
    used_methods = set(re.findall(r'\b([a-z][a-zA-Z0-9_]*)\s*\(', moved_code))
    cand = {imp.split(".")[-1]: imp for imp in origin_imports}
    s = str(origin_abs)
    root = s[:s.find("src/")] if "src/" in s else str(origin_abs.parent)
    rel_pkg = os.path.join(*origin_pkg.split(".")) if origin_pkg else ""
    for src_root in ("src/main/java", "src/test/java"):
        d = os.path.join(root, src_root, rel_pkg)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith(".java") and f[:-5] not in cand:
                    cand[f[:-5]] = f"{origin_pkg}.{f[:-5]}"
    out = [f"import static {si};" for si in origin_static if si.split(".")[-1] in used_methods and si not in tgt_static]
    out += [f"import {cand[c]};" for c in sorted(used_types) if c in cand and cand[c] not in tgt_imports]
    return out


def _insert_after_package(code: str, lines: list[str]) -> str:
    if not lines:
        return code
    m = re.search(r'package\s+[^\n]+;', code)
    pos = m.end() if m else 0
    return code[:pos] + "\n" + "\n".join(lines) + "\n" + code[pos:]


@dataclass
class Assembled:
    files_for_build: dict[str, str]  # rel path -> nội dung
    rm_args: list[str] | None  # tham số RefactoringMiner (đã có đường dẫn tạm)
    tmp: tempfile.TemporaryDirectory | None = None


def _insert_into_type(code: str, type_name: str | None) -> tuple[int, str] | None:
    """Vị trí ký tự của dấu '}' đóng thân kiểu `type_name` (None -> '}' cuối file, như harness gốc)."""
    if not type_name:
        i = code.rfind("}")
        return (i, "") if i >= 0 else None
    toks = jsrc.tokenize(code)
    td = jsrc.find_type_qualified(toks, type_name)
    if td is None:
        return None
    return toks[td.body_close].start, jsrc.qualified_name(toks, td)


def _assemble_same_file(x: dict, f: Fields, repo_dir: Path, T: Path, tmp) -> tuple["Assembled | None", str]:
    """Chế độ extended, move trong cùng file: một file sau refactor chứa cả delegate và method đã chuyển."""
    origin_rel = x["filePathBefore"]
    origin_abs = repo_dir / origin_rel
    code = origin_abs.read_text(encoding="utf-8", errors="replace")
    src_m = x["sourceCodeBeforeRefactoring"]
    i = code.find(src_m)
    if i < 0:
        return None, "source method text not found in origin file (commit mismatch)"
    tgt = _insert_into_type(code, f.target_type)
    if tgt is None:
        return None, f"target type {f.target_type} not found in file"
    close, qn = tgt
    src_simple = x["classNameBefore"].split(".")[-1]
    if qn and qn.split(".")[-1] == src_simple:
        return None, "target type equals source type"
    if i <= close < i + len(src_m):
        return None, "target type is inside the moved method"

    def build(method_repl: str) -> str:
        edits = sorted([(i, i + len(src_m), method_repl), (close, close, "\n\n" + f.moved_code + "\n")],
                       key=lambda e: e[0], reverse=True)
        out = code
        for a, b, r in edits:
            out = out[:a] + r + out[b:]
        return out

    after_build = build(f.refactored_code)  # delegate ở lại nguồn (giao ước static-delegate)
    after_rm = build("")  # cho RefactoringMiner: method gốc biến mất (như harness gốc với Move)
    (T / "before.txt").write_text(code, encoding="utf-8")
    (T / "after.txt").write_text(after_rm, encoding="utf-8")
    args = ["-scr", str(origin_abs), str(T / "before.txt"), str(T / "after.txt"), x["type"]]
    return Assembled({origin_rel: after_build}, args, tmp), ""


def assemble(x: dict, f: Fields, repo_dir: Path, contract: str = "original") -> tuple[Assembled | None, str]:
    """Ghép mã đúng như harness gốc. Repo phải đang ở commit trước refactoring."""
    rtype = x["type"]
    origin_rel = x["filePathBefore"]
    origin_abs = repo_dir / origin_rel
    tmp = tempfile.TemporaryDirectory(prefix="restep_rm_")
    T = Path(tmp.name)
    if f.kind in ("extract", "inline"):
        before = x["sourceCodeBeforeForWhole"]
        if f.kind == "extract":
            after = before.replace(x["sourceCodeBeforeRefactoring"], f.refactored_code)
        else:
            after = f.refactored_code  # inline: LLM trả cả lớp
        (T / "before.txt").write_text(before, encoding="utf-8")
        (T / "after.txt").write_text(after, encoding="utf-8")
        args = ["-scr", str(origin_abs), str(T / "before.txt"), str(T / "after.txt"), rtype]
        return Assembled({origin_rel: after}, args, tmp), ""

    tgt_rel = f.target_file_path.lstrip("/")
    tgt_abs = repo_dir / tgt_rel
    if not tgt_abs.exists():
        return None, "target file does not exist"
    if tgt_rel == origin_rel:
        if contract == "extended" and f.kind == "move":
            return _assemble_same_file(x, f, repo_dir, T, tmp)
        return None, "target file equals source file"
    origin_code = origin_abs.read_text(encoding="utf-8", errors="replace")
    target_code = tgt_abs.read_text(encoding="utf-8", errors="replace")
    o_cls = re.search(r'(?:public\s+)?(?:final\s+|abstract\s+)?(class|interface)\s+(\w+)', origin_code)
    t_cls = re.search(r'(?:public\s+)?(?:final\s+|abstract\s+)?(class|interface|enum)\s+(\w+)', target_code)
    if not o_cls or not t_cls:
        return None, "cannot extract class name"
    t_name = t_cls.group(2)
    t_pkg = jsrc.package_of(target_code)
    o_pkg = jsrc.package_of(origin_code)
    if x["sourceCodeBeforeRefactoring"] not in origin_code:
        return None, "source method text not found in origin file (commit mismatch)"
    origin_ref = origin_code.replace(x["sourceCodeBeforeRefactoring"], f.refactored_code)
    imp = f"import {t_pkg}.{t_name};" if t_pkg else f"import {t_name};"
    if imp not in origin_ref:  # như bản gốc: thêm cả khi cùng package (hợp lệ trong Java)
        origin_ref = _insert_after_package(origin_ref, [imp])
    ins = _insert_into_type(target_code, f.target_type if contract == "extended" else None)
    if ins is None:
        return None, ("no closing brace in target" if not f.target_type else
                      f"target type {f.target_type} not found in target file")
    close = ins[0]
    target_ref = target_code[:close] + "\n\n" + f.moved_code + "\n" + target_code[close:]
    imps = _target_imports(f.moved_code, origin_code, target_code, o_pkg, origin_abs)
    imps += [i for i in f.extra_target_imports if i not in imps and i not in target_code]
    target_ref = _insert_after_package(target_ref, imps)
    if f.kind == "move":
        origin_for_rm = origin_code.replace(x["sourceCodeBeforeRefactoring"], "")
    else:
        origin_for_rm = origin_ref
    (T / "origin_after.txt").write_text(origin_for_rm, encoding="utf-8")
    (T / "target_after.txt").write_text(target_ref, encoding="utf-8")
    args = ["-spr", str(origin_abs), str(T / "origin_after.txt"), str(tgt_abs), str(T / "target_after.txt"), rtype]
    return Assembled({origin_rel: origin_ref, tgt_rel: target_ref}, args, tmp), ""


# --------------------------------------------------------------------------- L1 cấu trúc

def struct_check(x: dict, f: Fields, a: Assembled) -> tuple[bool, str]:
    for rel, code in a.files_for_build.items():
        if not jsrc.braces_balanced(code):
            return False, f"unbalanced braces in {rel}"
    if f.kind in ("move", "extract_move"):
        if f.moved_code and not jsrc.braces_balanced(f.moved_code):
            return False, "unbalanced moved code"
        if bench.source_set(f.target_file_path) == "test" and bench.source_set(x["filePathBefore"]) == "main":
            return False, "main code moved into test source set"
    return True, ""


# --------------------------------------------------------------------------- L2 RefactoringMiner

def run_rm(args: list[str]) -> tuple[bool, str, float]:
    env = dict(os.environ, JAVA_HOME=config.RM_JAVA_HOME,
               PATH=f"{config.RM_JAVA_HOME}/bin:" + os.environ.get("PATH", ""))
    t0 = time.time()
    try:
        r = subprocess.run([str(config.RM_BIN), *args], capture_output=True, text=True,
                           timeout=config.RM_TIMEOUT_S, env=env, cwd=str(config.RM_BIN.parent.parent))
    except subprocess.TimeoutExpired:
        return False, "RM timeout", time.time() - t0
    dt = time.time() - t0
    if r.returncode != 0:
        return False, "RM error: " + r.stderr[-400:], dt
    lines = r.stdout.strip().split("\n")
    ok = bool(lines) and lines[-1].split()[:1] == ["true"]
    return ok, ("RM detected " if ok else "RM did not detect ") + args[-1], dt


# --------------------------------------------------------------------------- L3 build + test

def fix_command(cmd: str) -> str:
    """Benchmark có lệnh build thiếu dấu nháy đóng (cả 93 lệnh commons-io: `-Dtest='!A,!B` không có `'`),
    khiến shell báo lỗi cú pháp trước khi kịp build. Đóng nháy còn thiếu ở cuối lệnh."""
    try:
        shlex.split(cmd)
        return cmd
    except ValueError:
        for q in ("'", '"'):
            if cmd.count(q) % 2:
                return cmd + q
        return cmd


# Khóa ~/.m2 theo artifact; chờ khóa tối đa 900 s (mặc định 30 s quá ngắn khi chạy hàng chục build song song).
MVN_LOCK = (" -Daether.syncContext.named.factory=file-lock -Daether.syncContext.named.nameMapper=file-gav"
            " -Daether.syncContext.named.time=900")


# --no-daemon: không để daemon chiếm RAM; --no-build-cache: build cache từ xa của hibernate-orm (Develocity)
# trả dữ liệu hỏng ("Not in GZIP format") làm build thất bại.
# --max-workers=4: mặc định Gradle lấy số worker = số nhân (192) -> mỗi build hàng trăm thread; chạy song song hàng
# chục build là chạm trần TasksMax 32768 của user slice ("unable to create native thread", fork failed).
GRADLE_OPTS = " --no-daemon --no-build-cache --max-workers=4"


def run_shell(cmd: str, cwd: str, env: dict, timeout: float) -> subprocess.CompletedProcess:
    """Như subprocess.run(shell=True, capture_output=True, text=True, timeout=...), nhưng chạy trong process group
    riêng và giết CẢ group khi quá giờ hoặc khi xong. subprocess.run chỉ giết shell -> JVM/Gradle con mồ côi ở lại
    hàng giờ, giữ hàng nghìn thread."""
    # Output ghi ra file tạm chứ không qua pipe: tiến trình con sót lại giữ pipe sẽ làm communicate() treo tới timeout.
    import signal
    with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as fo, \
            tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as fe:
        p = subprocess.Popen(cmd, shell=True, stdout=fo, stderr=fe, cwd=cwd, env=env, start_new_session=True)

        def _kill_group():
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
        try:
            p.wait(timeout=timeout)
        except BaseException:  # gồm TimeoutExpired
            _kill_group()
            p.wait()
            raise
        _kill_group()  # dọn tiến trình con còn sót (worker Gradle, JVM test fork)
        fo.seek(0)
        fe.seek(0)
        return subprocess.CompletedProcess(cmd, p.returncode, fo.read(), fe.read())


def build_env(java_home: str, tree: Path) -> dict:
    """Môi trường cho một lần build trong `tree`. Mỗi worktree một GRADLE_USER_HOME riêng: nhiều Gradle dùng chung
    ~/.gradle sẽ tranh khóa journal-1 và hỏng hàng loạt ("Timeout waiting to lock journal cache")."""
    tree = Path(tree)
    return dict(os.environ, JAVA_HOME=java_home, PATH=f"{java_home}/bin:" + os.environ.get("PATH", ""),
                GRADLE_USER_HOME=str(tree.parent / f".gradle-home-{tree.name}"))


def _prebuild_patches(x: dict, repo_dir: Path) -> None:
    """Vá worktree trước build cho các dự án có lỗi hạ tầng đã biết."""
    proj = x["projectName"]
    if proj == "junit5":
        # open-test-reporting 0.1.0-SNAPSHOT không còn trên Sonatype; đổi sang 0.2.0 (released).
        toml = repo_dir / "gradle" / "libs.versions.toml"
        if toml.exists():
            txt = toml.read_text(encoding="utf-8")
            if '0.1.0-SNAPSHOT' in txt:
                toml.write_text(txt.replace('0.1.0-SNAPSHOT', '0.2.0'), encoding="utf-8")


def run_build(x: dict, repo_dir: Path, files: dict[str, str], compile_only: bool = False) -> tuple[bool, str, float]:
    jdk = str(x["compileJDK"]).replace(".0", "")
    home = config.JAVA_HOMES.get(jdk) or config.JAVA_HOMES.get(str(x["compileJDK"]))
    if not home or not Path(home).exists():
        return False, f"JDK {x['compileJDK']} not installed ({home})", 0.0
    for rel, code in files.items():
        (repo_dir / rel).write_text(code, encoding="utf-8")
    _prebuild_patches(x, repo_dir)
    cmd = fix_command(x["compileCommand"])
    if cmd.startswith("mvn"):  # nhiều build song song dùng chung ~/.m2 -> khóa theo artifact
        cmd += MVN_LOCK
        # checkstyle: surefire 2.22.2 + JUnit 5.8.2 → fork crash khi discover tests; tắt fork.
        if x["projectName"] == "checkstyle":
            cmd += " -DforkCount=0"
    elif cmd.startswith("./gradlew"):
        cmd += GRADLE_OPTS
    if compile_only:
        cmd = (cmd.replace(" package", " test-compile") + " -DskipTests") if cmd.startswith("mvn") else \
            cmd.replace(" build", " testClasses")
    fmt = format_prefix(repo_dir, cmd) if FORMAT_BEFORE_BUILD else ""
    if fmt:
        cmd = f"{fmt} > /dev/null 2>&1; {cmd}"
    env = build_env(home, repo_dir)
    t0 = time.time()
    try:
        r = run_shell(cmd, cwd=str(repo_dir), env=env, timeout=config.BUILD_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        # Quá giờ thường do máy quá tải khi chạy song song -> coi là hạ tầng, chạy lại (tối đa max_infra_retries).
        return False, f"{INFRA_PREFIX}timeout after {config.BUILD_TIMEOUT_S}s", time.time() - t0
    dt = time.time() - t0
    ok = r.returncode == 0
    if not ok:
        log = r.stdout + r.stderr
        lp = save_build_log(x, files, cmd, log)
        infra = infra_reason(log)
        if infra:
            return False, f"{INFRA_PREFIX}{infra} [log: {lp}]", dt
        return False, f"{_compile_errors(log)}\n[log: {lp}]", dt
    return ok, "", dt


# v5 (24/11): chuẩn hóa định dạng trước build cho MỌI nhánh (bật bằng `run --format-before-build`). Định dạng không
# đổi hành vi; không bật thì lỗi spotless/format của dự án (vd junit5) đánh trượt mã đúng chỉ vì khoảng trắng.
FORMAT_BEFORE_BUILD = False


def format_prefix(repo_dir: Path, cmd: str) -> str:
    """Lệnh tự định dạng của dự án nếu dự án dùng spotless; "" nếu không."""
    repo_dir = Path(repo_dir)
    if cmd.startswith("./gradlew"):
        files = list(repo_dir.glob("*.gradle")) + list(repo_dir.glob("*.gradle.kts")) + \
            list(repo_dir.glob("gradle/**/*.gradle*"))
        if any("spotless" in f.read_text(errors="replace") for f in files if f.is_file()):
            return "./gradlew spotlessApply" + GRADLE_OPTS
    elif cmd.startswith("mvn"):
        pom = repo_dir / "pom.xml"
        if pom.exists() and "spotless-maven-plugin" in pom.read_text(errors="replace"):
            return "mvn -q spotless:apply" + MVN_LOCK
    return ""


def save_build_log(x: dict, files: dict, cmd: str, log: str) -> str:
    """Lưu log build đầy đủ (thông điệp trong bản ghi bị cắt còn 500 ký tự). Tên file theo hash của patch."""
    import hashlib
    h = hashlib.sha1(("\n".join(f"{k}\n{v}" for k, v in sorted(files.items())) + cmd).encode()).hexdigest()[:16]
    d = config.WORK / "build_logs" / x["projectName"]
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{h}.log"
    f.write_text(f"# {bench.iid(x)}\n# {cmd}\n" + log, encoding="utf-8")
    return str(f.relative_to(config.WORK))


INFRA_PREFIX = "INFRA: "
# Dấu hiệu thất bại do môi trường chứ không do mã được chấm. Bản ghi mang dấu này bị coi là chưa chạy và được chạy lại.
_INFRA_PATTERNS = [
    ("lock", re.compile(r"Could not acquire lock|Timeout waiting to lock|Failed to acquire lock|Could not acquire")),
    ("network", re.compile(r"Could not transfer artifact|Connection (?:reset|refused|timed out)|"
                           r"UnknownHostException|Could not resolve dependencies|Could not GET|"
                           r"Read timed out|Remote host terminated|Could not resolve all (?:files|dependencies)")),
    ("cache", re.compile(r"Not in GZIP format|Failed to load cache entry|Corrupt(?:ed)? .*cache")),
    ("fork_crash", re.compile(r"The forked VM terminated without (?:properly )?saying goodbye|"
                              r"There was an error in the forked process|ExecutionException.*fork|"
                              r"The forked VM terminated|Crashed tests:|SurefireBooterForkException")),
    ("resources", re.compile(r"unable to create native thread|OutOfMemoryError: Java heap space|"
                             r"No space left on device|Too many open files")),
    # worktree dùng chung: thư mục target/ của lượt trước còn bị giữ/khóa -> maven-clean không xóa được (16/11 seq vs par)
    ("workspace", re.compile(r"Failed to clean project: Failed to delete")),
]


# Dòng chứa dấu hiệu "mạng" nhưng vô hại, không làm build thất bại:
#  - junit5: plugin Develocity gọi Predictive Test Selection tới ge.junit.org (host không còn) rồi bỏ qua;
#  - shenyu: test UpstreamCheckService cố ý kiểm tra host giả "divide-upstream-N".
# Để chúng lại thì thất bại THẬT (vd spotless, test đỏ) bị xếp INFRA, chạy lại 3 lần rồi bị loại khỏi so sánh.
_BENIGN_LINE = re.compile(r"Predictive Test Selection|ge\.junit\.org|divide-upstream-\d+")


def infra_reason(log: str) -> str | None:
    if re.search(r"COMPILATION ERROR|\.java:\[?\d+.*error|: error:", log):
        return None  # có lỗi compile thật -> không đổ cho hạ tầng
    # Lỗi style do mã được chấm (checkstyle / spotless) làm build đỏ: là thất bại thật, dù log test có dòng
    # "Connection refused" (vd redis cục bộ của test shenyu). Sửa 16/11.
    if re.search(r"You have \d+ Checkstyle violations?|Checkstyle violations? found|had format violations", log):
        return None
    log = "\n".join(ln for ln in log.splitlines() if not _BENIGN_LINE.search(ln))
    for name, pat in _INFRA_PATTERNS:
        m = pat.search(log)
        if m:
            return f"{name}: {m.group(0)[:120]}"
    return None


def _compile_errors(log: str, limit: int = 15) -> str:
    errs = [ln for ln in log.splitlines() if "[ERROR]" in ln and ".java" in ln or ": error:" in ln]
    if not errs:
        errs = [ln for ln in log.splitlines() if "FAIL" in ln or "Tests run:" in ln and "Failures: 0" not in ln]
    return "\n".join(errs[:limit]) or log[-1500:]


# --------------------------------------------------------------------------- toàn bộ thang

def _build_cache_key(x: dict, commit: str, files: dict, compile_only: bool) -> str:
    import hashlib
    h = hashlib.sha256()
    for part in (x["projectName"], commit, x["compileCommand"], str(x["compileJDK"]), str(compile_only)) + \
            (("format",) if FORMAT_BEFORE_BUILD else ()):
        h.update(part.encode() + b"\0")
    for k, v in sorted(files.items()):
        h.update(k.encode() + b"\0" + v.encode() + b"\0")
    return h.hexdigest()


def _build_cache_get(key: str) -> dict | None:
    if os.getenv("RESTEP_NO_BUILD_CACHE"):
        return None
    f = config.WORK / "build_cache" / key[:2] / f"{key}.json"
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return None


def _build_cache_put(key: str, ok: bool, msg: str, sec: float) -> None:
    if os.getenv("RESTEP_NO_BUILD_CACHE"):
        return
    d = config.WORK / "build_cache" / key[:2]
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / f".{key}.{os.getpid()}.tmp"
    tmp.write_text(json.dumps({"ok": ok, "msg": msg, "sec": sec}))
    tmp.replace(d / f"{key}.json")


def verify(x: dict, f: Fields | None, parse_msg: str, up_to: str = "rm", compile_only: bool = False,
           contract: str = "original") -> Verdict:
    v = Verdict("", {})
    if f is None:
        v.passed["parse"] = False
        v.message = parse_msg
        return v
    v.passed["parse"] = True
    v.level_reached = "parse"
    if up_to == "parse":
        return v
    commit = repo.resolve_before_commit(x)
    if commit is None:
        v.passed["struct"] = False
        v.message = "cannot resolve pre-refactoring commit"
        return v
    # Tầng 1–2 (ghép mã, cấu trúc, RefactoringMiner) chỉ đọc cây mã -> worktree nhóm "rm" (không chờ build dài).
    with repo.workspace(x["projectName"], commit, pool="rm") as repo_dir:
        a, msg = assemble(x, f, repo_dir, contract)
        if a is None:
            v.passed["struct"] = False
            v.message = msg
            return v
        ok, msg = struct_check(x, f, a)
        v.passed["struct"] = ok
        if not ok:
            v.message = msg
            return v
        v.level_reached = "struct"
        if up_to == "struct":
            return v
        ok, msg, dt = run_rm(a.rm_args)
        v.seconds["rm"] = dt
        v.passed["rm"] = ok
        v.message = msg
        if not ok:
            v.infra = msg.startswith(("RM timeout", "RM error"))
            return v
        v.level_reached = "rm"
        if up_to == "rm":
            return v
    # Tầng 3: build + test trong worktree nhóm "build" ở cùng commit; ghi đúng các file đã ghép ở trên.
    # Cùng (commit, lệnh, nội dung file) -> cùng kết quả: dùng lại (nhánh C/D/Z thường sinh cùng một patch).
    ck = _build_cache_key(x, commit, a.files_for_build, compile_only)
    cached = _build_cache_get(ck)
    if cached:
        ok, msg, dt = cached["ok"], cached["msg"], cached["sec"]
        v.seconds["build_cached"] = True
    else:
        with repo.workspace(x["projectName"], commit, pool="build") as build_dir:
            ok, msg, dt = run_build(x, build_dir, a.files_for_build, compile_only=compile_only)
        if not msg.startswith(INFRA_PREFIX):  # không cache lỗi hạ tầng
            _build_cache_put(ck, ok, msg, dt)
    v.seconds["build"] = dt
    v.passed["build"] = ok
    if ok:
        v.level_reached = "build"
    else:
        v.message = msg
        v.infra = msg.startswith(INFRA_PREFIX)
    return v  # workspace() tự reset worktree ở lần mượn sau
