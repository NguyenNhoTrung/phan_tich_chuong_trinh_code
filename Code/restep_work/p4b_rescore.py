"""P4b: chấm lại bằng HAI cổng, cùng một harness cho mọi phương pháp. Không gọi LLM.

Nguồn:
  pub:<arm>  đầu ra ĐÃ CÔNG BỐ của paper (bench.PUBLISHED). simple_*: định dạng 3 khối, parse như nhánh A.
             rag/ma/agent: file nguồn sau refactor (agentRefactoredCode) + với Move: target_file_path và mã method
             lấy từ lời gọi công cụ cuối cùng trong agentChatLog. Đầu ra không tái dựng được (thiếu mã method, file
             bị lược "// ... other methods ...", không có khai báo package) ghi `unrecoverable`, báo cáo riêng.
  our:<arm>  bản ghi full_original (rep 0) của mình; chỉ cần chấm cổng lỏng (cổng chặt đã có trong bản ghi).

Cổng:
  strict   lệnh compileCommand của benchmark (build + test), y hệt harness.verify(up_to="build").
  lenient  không chạy test; nếu đỏ thì thử lại với style check tắt. Gradle: đúng chuỗi lệnh trong
           compile_experiment.py:40 của paper (`clean build -x test`, rồi lần lượt thêm -x checkstyleMain /
           spotlessJavaCheck / enforceRules / spotlessJava). Maven: compileCommand bỏ -Dtest, thêm -DskipTests; lần 2
           thêm -Dcheckstyle.skip -Dspotless.check.skip -Denforcer.skip -Dpmd.skip.

Chạy: RESTEP_SLOTS=12 .venv-linux/bin/python restep_work/p4b_rescore.py --gates strict,lenient --workers 32
Kết quả: restep_work/runs/p4b/results.jsonl (tiếp tục được; bản ghi INFRA được chạy lại tối đa 3 lượt).
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "restep_work"))
from restep_pilot import bench, config, harness, repo  # noqa: E402
import e1_aligned  # noqa: E402

OUT = config.WORK / "runs" / "p4b" / "results.jsonl"
OUR_RUN = config.WORK / "runs" / "full_original" / "results.jsonl"
OUR_ARMS = ["A", "C"]  # cổng lenient chỉ cần cho baseline tái lập và ReStep
KIND = {"Extract Method": "extract", "Inline Method": "inline", "Move Method": "move",
        "Move And Rename Method": "move", "Extract And Move Method": "extract_move"}
ELIDED = re.compile(r"//\s*\.\.\.|/\*\s*\.\.\.|\.\.\.\s*(other|existing|rest)", re.I)

GRADLE_LENIENT = ["./gradlew clean build -x test", "./gradlew clean build -x test -x checkstyleMain",
                  "./gradlew clean build -x test  -x spotlessJavaCheck", "./gradlew clean build -x test  -x enforceRules",
                  "./gradlew clean build -x test  -x spotlessJava"]
MVN_STYLE_OFF = " -Dcheckstyle.skip=true -Dspotless.check.skip=true -Denforcer.skip=true -Dpmd.skip=true"


# --------------------------------------------------------------------------- dựng Fields

def fields_published(arm: str, x: dict, code: str | None, log: str | None):
    """-> (Fields | None, msg, whole_source: str | None, unrecoverable: bool)"""
    t = x["type"]
    if arm.startswith("simple_"):
        f, msg = harness.parse_output(t, code or "", "original")
        return f, msg, None, False
    if t not in KIND:
        return None, f"type {t} not supported by official harness (always fails)", None, False
    if not code or not code.strip():
        return None, "empty output", None, False
    if "package " not in code and jsrc_package(x):
        return None, "output is not a whole file (no package declaration)", None, True
    if ELIDED.search(code):
        return None, "output elides code (// ... other methods ...)", None, True
    if KIND[t] in ("extract", "inline"):
        return harness.Fields("inline", refactored_code=code), "", None, False  # inline-kind = thay cả file
    fl = e1_aligned.fields_from_log(x, log) if log else None
    if fl is None or not fl.moved_code:
        return None, "moved method code not recoverable from agent log", None, True
    fl.refactored_code = x["sourceCodeBeforeRefactoring"]  # no-op; file nguồn thay bằng `code` sau khi ghép
    return fl, "", code, False


def jsrc_package(x: dict) -> bool:
    return "package " in (x.get("sourceCodeBeforeForWhole") or "")


def fields_ours(r: dict):
    t = r["type"]
    fd = r.get("fields") or {}
    if t not in KIND or not fd:
        return None
    return harness.Fields(KIND[t], target_file_path=fd.get("target_file_path"), moved_code=fd.get("moved_code"),
                          refactored_code=fd.get("refactored_code"), target_type=fd.get("target_type"),
                          extra_target_imports=fd.get("extra_target_imports") or [])


# --------------------------------------------------------------------------- build

def _lenient_cmds(x: dict) -> list[str]:
    cmd = harness.fix_command(x["compileCommand"])
    if cmd.startswith("./gradlew"):
        return [c + harness.GRADLE_OPTS for c in GRADLE_LENIENT]
    base = re.sub(r"\s-Dtest=('[^']*'?|\S+)", "", cmd) + " -DskipTests" + harness.MVN_LOCK
    return [base, base + MVN_STYLE_OFF]


def run_lenient(x: dict, d: Path, files: dict) -> tuple[bool, str, float]:
    jdk = str(x["compileJDK"]).replace(".0", "")
    home = config.JAVA_HOMES.get(jdk) or config.JAVA_HOMES.get(str(x["compileJDK"]))
    if not home or not Path(home).exists():
        return False, f"JDK {x['compileJDK']} not installed", 0.0
    for rel, code in files.items():
        (d / rel).write_text(code, encoding="utf-8")
    env = harness.build_env(home, d)
    t0, last = time.time(), ""
    for cmd in _lenient_cmds(x):
        try:
            r = harness.run_shell(cmd, cwd=str(d), env=env, timeout=config.BUILD_TIMEOUT_S)
        except Exception:
            return False, f"{harness.INFRA_PREFIX}timeout", time.time() - t0
        if r.returncode == 0:
            return True, cmd.split(" --")[0].split(" -Daether")[0], time.time() - t0
        last = r.stdout + r.stderr
        inf = harness.infra_reason(last)
        if inf:
            lp = harness.save_build_log(x, files, cmd, last)
            return False, f"{harness.INFRA_PREFIX}{inf} [log: {lp}]", time.time() - t0
    lp = harness.save_build_log(x, files, "LENIENT " + cmd, last)
    return False, f"{harness._compile_errors(last)}\n[log: {lp}]", time.time() - t0


def score(x: dict, f, parse_msg: str, gate: str, whole_src: str | None) -> dict:
    """Như harness.verify(up_to='build'), thêm: thay cả file nguồn (đầu ra agent) và cổng lenient."""
    if f is None:
        return {"passed": {"parse": False}, "official": False, "msg": parse_msg}
    passed = {"parse": True}
    commit = repo.resolve_before_commit(x)
    if commit is None:
        return {"passed": {**passed, "struct": False}, "official": False, "msg": "cannot resolve before commit"}
    with repo.workspace(x["projectName"], commit, pool="rm") as d:
        a, msg = harness.assemble(x, f, d, "original")
        if a is None:
            return {"passed": {**passed, "struct": False}, "official": False, "msg": msg}
        if whole_src is not None:  # agent: file nguồn = file agent trả về (giữ import lớp đích như harness gốc)
            o = x["filePathBefore"]
            src = whole_src
            if f.target_file_path:
                t_name = Path(f.target_file_path).stem
                if not re.search(rf"import\s+[\w.]*\b{t_name};", src):
                    m = [ln for ln in a.files_for_build[o].splitlines() if re.match(rf"import\s+[\w.]*\b{t_name};", ln)]
                    src = harness._insert_after_package(src, m)
            a.files_for_build[o] = src
            if f.kind == "extract_move":
                Path(a.rm_args[2]).write_text(src, encoding="utf-8")
        ok, msg = harness.struct_check(x, f, a)
        passed["struct"] = ok
        if not ok:
            return {"passed": passed, "official": False, "msg": msg}
        ok, msg, _ = harness.run_rm(a.rm_args)
        passed["rm"] = ok
        if not ok:
            return {"passed": passed, "official": False, "msg": msg,
                    "infra": msg.startswith(("RM timeout", "RM error"))}
        files = dict(a.files_for_build)
    xk = x if gate == "strict" else {**x, "compileCommand": "LENIENT_v1|" + x["compileCommand"]}
    ck = harness._build_cache_key(xk, commit, files, False)
    c = harness._build_cache_get(ck)
    if c:
        ok, msg = c["ok"], c["msg"]
    else:
        with repo.workspace(x["projectName"], commit, pool="build") as bd:
            ok, msg, dt = (harness.run_build(x, bd, files) if gate == "strict" else run_lenient(x, bd, files))
        if not msg.startswith(harness.INFRA_PREFIX):
            harness._build_cache_put(ck, ok, msg, dt)
    passed["build"] = ok
    return {"passed": passed, "official": ok, "msg": msg, "infra": msg.startswith(harness.INFRA_PREFIX)}


# --------------------------------------------------------------------------- jobs

def latest_ours() -> dict:
    out = {}
    for ln in OUR_RUN.read_text().splitlines():
        r = json.loads(ln)
        if r.get("rep", 0) != 0 or r.get("skipped") or r.get("error") or r.get("infra_error"):
            continue
        out[(r["iid"], r["arm"])] = r
    return out


def jobs(gates: list[str], sources: list[str]):
    by = {bench.iid(x): x for x in bench.load_bench()}
    js = []
    for arm in bench.PUBLISHED:
        if f"pub:{arm}" not in sources and "pub" not in sources:
            continue
        logs = {} if arm.startswith("simple_") else e1_aligned.chat_logs(arm)
        for i, p in bench.load_published(arm).items():
            if i in by:
                for g in gates:
                    js.append((f"pub:{arm}", g, i, ("pub", arm, p["code"], logs.get(i))))
    if "our" in sources and "lenient" in gates:
        for (i, a), r in latest_ours().items():
            if a in OUR_ARMS:
                js.append((f"our:{a}", "lenient", i, ("our", a, r, None)))
    return by, js


def run_one(x, spec, gate) -> dict:
    kind, arm, payload, log = spec
    if kind == "pub":
        f, msg, whole, unrec = fields_published(arm, x, payload, log)
        if unrec:
            return {"passed": {"parse": False}, "official": None, "unrecoverable": True, "msg": msg}
        return score(x, f, msg, gate, whole)
    r = payload
    if not r.get("passed", {}).get("rm"):  # trượt trước build: cổng nào cũng trượt như nhau
        return {"passed": r.get("passed"), "official": False, "msg": "(copied) " + str(r.get("message", ""))[:200],
                "copied": True}
    return score(x, fields_ours(r), "no fields", gate, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gates", default="strict,lenient")
    ap.add_argument("--sources", default="pub,our")
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--ids-file", default=None, help="chỉ chấm các iid trong file (mẫu ngẫu nhiên)")
    ap.add_argument("--max-infra", type=int, default=3)
    a = ap.parse_args()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    done, tries = set(), collections.Counter()
    if OUT.exists():
        for ln in OUT.read_text().splitlines():
            r = json.loads(ln)
            k = (r["src"], r["gate"], r["iid"])
            if r.get("infra"):
                tries[k] += 1
                if tries[k] >= a.max_infra:
                    done.add(k)
            else:
                done.add(k)
    by, js = jobs(a.gates.split(","), a.sources.split(","))
    js = [j for j in js if j[:3] not in done]
    if a.ids_file:
        keep = set(Path(a.ids_file).read_text().split())
        js = [j for j in js if j[2] in keep]
    # xen kẽ project để mọi project cùng có việc
    per = collections.defaultdict(list)
    for j in js:
        per[by[j[2]]["projectName"]].append(j)
    qs = sorted(per.values(), key=len, reverse=True)
    js = [q[k] for k in range(max(map(len, qs), default=0)) for q in qs if k < len(q)]
    if a.limit:
        js = js[:a.limit]
    print(f"{len(js)} việc (đã xong {len(done)}) -> {OUT}", flush=True)
    lock = threading.Lock()

    def work(j):
        src, gate, i, spec = j
        x = by[i]
        t0 = time.time()
        try:
            r = run_one(x, spec, gate)
        except Exception as e:
            r = {"official": None, "infra": True, "msg": f"{type(e).__name__}: {e}"}
        r.update(src=src, gate=gate, iid=i, type=x["type"], project=x["projectName"], sec=round(time.time() - t0))
        r["msg"] = str(r.get("msg", ""))[:400]
        with lock, OUT.open("a") as fh:
            fh.write(json.dumps(r, default=str) + "\n")
        return r

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        for k, fu in enumerate(as_completed([ex.submit(work, j) for j in js]), 1):
            r = fu.result()
            st = "INFRA" if r.get("infra") else ("UNREC" if r.get("unrecoverable") else f"off={r['official']}")
            print(f"[{k}/{len(js)}] {r['src']:24s} {r['gate']:7s} {r['type']:24s} {st}", flush=True)


if __name__ == "__main__":
    main()
