"""Tải trước mọi thứ tầng build cần (thư viện Maven/Gradle, plugin, Gradle wrapper) cho toàn bộ benchmark.

Với mỗi cặp (project, commit trước refactoring, JDK) xuất hiện trong benchmark: checkout rồi chạy đúng lệnh build
của benchmark nhưng KHÔNG chạy test (Maven: surefire vẫn được nạp với bộ lọc test rỗng để tải provider).
Kết quả ghi vào restep_work/prewarm.jsonl; chạy lại sẽ bỏ qua các cặp đã thành công.

    uv run python -m restep_pilot.prewarm                 # tất cả project, 4 project song song
    uv run python -m restep_pilot.prewarm --projects guava,pmd --workers 2
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import bench, config, harness, repo

LOG = config.WORK / "prewarm.jsonl"
# nhiều Maven chạy song song dùng chung ~/.m2 -> khóa file theo artifact
MVN_LOCK = harness.MVN_LOCK
MVN_NO_TESTS = (" -Dtest=RestepPrewarmNoSuchTest -Dsurefire.failIfNoSpecifiedTests=false -DfailIfNoTests=false"
                " -Dmaven.test.failure.ignore=true")
_log_lock = threading.Lock()


def prewarm_command(cmd: str) -> str:
    cmd = harness.fix_command(cmd)
    if cmd.startswith("mvn"):
        return cmd + MVN_LOCK + MVN_NO_TESTS
    return cmd + " -x test" + harness.GRADLE_OPTS  # không để Gradle daemon ở lại chiếm RAM


def combos(projects: list[str] | None) -> dict[str, list[tuple[str, str, str]]]:
    """project -> [(commit, jdk, command)], theo thứ tự thời gian commit để tải tăng dần."""
    out: dict[str, dict] = collections.defaultdict(dict)
    for x in bench.load_bench():
        p = x["projectName"]
        if projects and p not in projects:
            continue
        c = repo.resolve_before_commit(x)
        if c:
            out[p].setdefault((c, str(x["compileJDK"])), x["compileCommand"])
    res = {}
    for p, d in out.items():
        r = repo._git(repo.ensure_clone(p), "log", "--no-walk=sorted", "--format=%H", *{c for c, _ in d})
        order = {h: i for i, h in enumerate(reversed(r.stdout.split()))}
        res[p] = sorted(((c, j, cmd) for (c, j), cmd in d.items()), key=lambda t: order.get(t[0], 0))
    return res


def done_set() -> set:
    if not LOG.exists():
        return set()
    return {(r["project"], r["commit"], r["jdk"]) for r in map(json.loads, LOG.read_text().splitlines())
            if r.get("ok")}


def run_one(p: str, commit: str, jdk: str, cmd: str) -> dict:
    home = config.JAVA_HOMES.get(jdk.replace(".0", "")) or config.JAVA_HOMES.get(jdk)
    rec = {"project": p, "commit": commit, "jdk": jdk, "ts": time.time()}
    if not home or not Path(home).exists():
        return {**rec, "ok": False, "msg": f"JDK {jdk} not installed"}
    full = prewarm_command(cmd)
    t0 = time.time()
    with repo.workspace(p, commit) as d:
        env = harness.build_env(home, d)  # GRADLE_USER_HOME riêng cho worktree này
        try:
            r = harness.run_shell(full, cwd=str(d), env=env, timeout=config.BUILD_TIMEOUT_S)
            out = r.stdout + r.stderr
            ok, tail = r.returncode == 0, out[-1500:]
            # pom ghi cứng <failIfNoTests>true</failIfNoTests> (vd javaparser-core-testing): bộ lọc test rỗng của
            # prewarm làm surefire báo lỗi dù compile và tải thư viện đã xong. Build thật chạy đủ test nên không gặp.
            if not ok and "No tests were executed!" in out and "COMPILATION ERROR" not in out:
                ok, tail = True, "ok (surefire failIfNoTests ghi cứng trong pom; bỏ qua ở prewarm)"
        except subprocess.TimeoutExpired:
            ok, tail = False, "timeout"
    return {**rec, "ok": ok, "seconds": round(time.time() - t0, 1), "cmd": full, "msg": tail if (not ok or tail.startswith("ok ")) else ""}


def run_project(p: str, items: list, done: set) -> tuple[str, int, int]:
    ok = fail = 0
    for k, (c, j, cmd) in enumerate(items, 1):
        if (p, c, j) in done:
            ok += 1
            continue
        rec = run_one(p, c, j, cmd)
        with _log_lock:
            with LOG.open("a") as fh:
                fh.write(json.dumps(rec) + "\n")
        ok += rec["ok"]
        fail += not rec["ok"]
        print(f"[{p} {k}/{len(items)}] {c[:10]} JDK{j} {'OK' if rec['ok'] else 'FAIL'} "
              f"{rec.get('seconds', 0)}s", flush=True)
    return p, ok, fail


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--projects", help="danh sách project, phân tách bằng dấu phẩy (mặc định: tất cả)")
    ap.add_argument("--workers", type=int, default=2, help="số project build song song")
    ap.add_argument("--per-commit", action="store_true",
                    help="song song theo từng (commit, JDK) thay vì theo project (cần worktree, xem RESTEP_SLOTS)")
    a = ap.parse_args(argv)
    cs = combos(a.projects.split(",") if a.projects else None)
    done = done_set()
    total = sum(map(len, cs.values()))
    print(f"{len(cs)} project, {total} cặp (commit, JDK); đã xong {sum(1 for p in cs for c, j, _ in cs[p] if (p, c, j) in done)}",
          flush=True)
    if a.per_commit:
        # Song song theo từng cặp (commit, JDK): mỗi build mượn một worktree riêng (repo.workspace),
        # tối đa config.SLOTS_PER_PROJECT build cùng lúc cho một project.
        # Xen kẽ giữa các project (round-robin): nếu xếp lần lượt từng project, mọi luồng dồn vào 1–2 project
        # đầu và phải chờ slot worktree, trong khi các project khác đứng yên.
        per = [[(p, c, j, cmd) for c, j, cmd in cs[p] if (p, c, j) not in done]
               for p in sorted(cs, key=lambda p: -len(cs[p]))]
        jobs = [q[i] for i in range(max(map(len, per), default=0)) for q in per if i < len(q)]
        cnt = collections.Counter()

        def one(job):
            rec = run_one(*job)
            with _log_lock:
                with LOG.open("a") as fh:
                    fh.write(json.dumps(rec) + "\n")
                cnt["ok" if rec["ok"] else "fail"] += 1
                print(f"[{sum(cnt.values())}/{len(jobs)}] {job[0]} {job[1][:10]} JDK{job[2]} "
                      f"{'OK' if rec['ok'] else 'FAIL'} {rec.get('seconds', 0)}s", flush=True)

        with ThreadPoolExecutor(a.workers) as ex:
            list(ex.map(one, jobs))
        print(f"== {cnt['ok']} OK, {cnt['fail']} FAIL", flush=True)
        return
    # project nhiều cặp chạy trước để tổng thời gian ngắn nhất
    order = sorted(cs, key=lambda p: -len(cs[p]))
    with ThreadPoolExecutor(a.workers) as ex:
        for p, ok, fail in ex.map(lambda p: run_project(p, cs[p], done), order):
            print(f"== {p}: {ok} OK, {fail} FAIL", flush=True)


if __name__ == "__main__":
    main()
