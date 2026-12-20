"""Quản lý repo: clone, checkout đúng trạng thái *trước refactoring*, liệt kê cấu trúc project.

Harness gốc gọi `git checkout commitId` rồi đọc file nguồn; không rõ commitId là commit refactoring hay commit cha.
Ở đây xác định bằng dữ liệu: chọn commit (commitId hoặc commitId~1) mà file nguồn khớp sourceCodeBeforeForWhole.
Không khớp cả hai -> báo lỗi (một phát hiện kiểu P1, ghi vào log).
"""
from __future__ import annotations

import fcntl
import json
import os
import subprocess
import threading
from contextlib import contextmanager
from pathlib import Path

from . import jsrc
from . import config


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=check)


def repo_path(project: str) -> Path:
    return config.REPOS_DIR / project


def ensure_clone(project: str) -> Path:
    """Clone rút gọn (blobless): chỉ tải lịch sử commit + cây thư mục; nội dung file tải khi cần
    (`git show`, checkout). Kết quả đọc ra giống hệt clone đầy đủ, nhưng nhẹ hơn nhiều (guava ~40MB)."""
    p = repo_path(project)
    if (p / ".git").exists():
        return p
    p.parent.mkdir(parents=True, exist_ok=True)
    url = config.REPO_URLS[project]
    with locked(project + ".clone"):  # khóa riêng: ensure_clone có thể được gọi khi đang giữ locked(project)
        if not (p / ".git").exists():
            subprocess.run(["git", "clone", "--quiet", "--filter=blob:none", "--no-checkout", url, str(p)],
                           check=True)
    return p


_PREFETCHED: set = set()


def prefetch_java(project: str, commit: str) -> None:
    """Clone rút gọn: tải mọi blob .java còn thiếu ở `commit` trong MỘT lượt fetch.
    Không có bước này, `git grep <commit>` sẽ tải từng file một (hàng nghìn lượt mạng)."""
    if (project, commit) in _PREFETCHED:
        return
    repo = ensure_clone(project)
    if _git(repo, "config", "--get", "remote.origin.promisor", check=False).stdout.strip() == "true":
        oids = []
        for ln in _git(repo, "ls-tree", "-r", commit).stdout.splitlines():
            meta, _, path = ln.partition("\t")
            parts = meta.split()
            if len(parts) == 3 and parts[1] == "blob" and path.endswith(".java"):
                oids.append(parts[2])
        env = dict(os.environ, GIT_NO_LAZY_FETCH="1")
        chk = subprocess.run(["git", "-C", str(repo), "cat-file", "--batch-check"], input="\n".join(oids) + "\n",
                             capture_output=True, text=True, env=env)
        missing = [ln.split()[0] for ln in chk.stdout.splitlines() if ln.endswith(" missing")]
        if missing:
            subprocess.run(["git", "-C", str(repo), "-c", "fetch.negotiationAlgorithm=noop", "fetch", "origin",
                            "--no-tags", "--no-write-fetch-head", "--recurse-submodules=no", "--filter=blob:none",
                            "--stdin"], input="\n".join(missing) + "\n", capture_output=True, text=True,
                           check=True)
    _PREFETCHED.add((project, commit))


@contextmanager
def locked(project: str):
    """Một project chỉ có một working tree -> khóa theo project; các project khác chạy song song được."""
    config.REPOS_DIR.mkdir(parents=True, exist_ok=True)
    lf = open(config.REPOS_DIR / f".{project}.lock", "w")
    fcntl.flock(lf, fcntl.LOCK_EX)
    try:
        yield
    finally:
        fcntl.flock(lf, fcntl.LOCK_UN)
        lf.close()


_RESOLVE_CACHE = None
_RESOLVE_LOCK = threading.Lock()


def _resolve_cache() -> dict:
    global _RESOLVE_CACHE
    if _RESOLVE_CACHE is None:
        f = config.WORK / "commit_resolution.json"
        _RESOLVE_CACHE = json.loads(f.read_text()) if f.exists() else {}
    return _RESOLVE_CACHE


def _save_resolve_cache() -> None:
    f = config.WORK / "commit_resolution.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    with _RESOLVE_LOCK:  # nhiều luồng cùng ghi -> tránh dump dict đang bị sửa / file ghi dở
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(dict(_resolve_cache()), indent=1))
        tmp.replace(f)


def resolve_before_commit(x: dict) -> str | None:
    """Commit có file nguồn khớp sourceCodeBeforeForWhole (so sau chuẩn hóa khoảng trắng)."""
    key = f"{x['projectName']}::{x['commitId']}::{x['filePathBefore']}"
    cache = _resolve_cache()
    if key in cache:
        return cache[key]
    repo = ensure_clone(x["projectName"])
    want = jsrc.normalize_ws(x["sourceCodeBeforeForWhole"])
    found = None
    transient = False
    for rev in (x["commitId"], f"{x['commitId']}~1"):
        r = _git(repo, "show", f"{rev}:{x['filePathBefore']}", check=False)
        if r.returncode == 0 and jsrc.normalize_ws(r.stdout) == want:
            found = _git(repo, "rev-parse", rev).stdout.strip()
            break
        if r.returncode != 0 and not any(s in r.stderr for s in ("does not exist", "exists on disk, but not in")):
            transient = True  # vd lỗi mạng khi clone rút gọn tải blob: đừng cache "không khớp"
    if found is None and transient:
        return None
    cache[key] = found
    _save_resolve_cache()
    return found


def checkout(project: str, commit: str, tree: Path | None = None) -> Path:
    """Đưa working tree (mặc định: repo chính; hoặc một worktree của `workspace`) về đúng commit, sạch."""
    tree = tree or ensure_clone(project)
    _git(tree, "reset", "--hard", "--quiet")
    _git(tree, "clean", "-fdq")  # giữ file bị .gitignore (target/, build/) để build tăng dần nhanh hơn
    _git(tree, "checkout", "--quiet", "-f", "--detach", commit)
    return tree


_WT_LOCK = threading.Lock()


@contextmanager
def workspace(project: str, commit: str, pool: str = "build"):
    """Mượn một working tree riêng (git worktree) của project, đã checkout `commit`.

    Mỗi project có tối đa config.SLOTS_PER_PROJECT worktree ở repos/.wt/<project>/<i>; mỗi slot khóa bằng flock
    nên nhiều luồng/tiến trình dùng chung an toàn. Thay cho `locked(project)` + `checkout`, vốn bắt mọi lần
    build của cùng project chạy tuần tự."""
    repo = ensure_clone(project)
    # pool "build": worktree để build (giữ target/ build/ cho build tăng dần); pool "rm": chỉ đọc file + chạy
    # RefactoringMiner (vài giây) -> không phải xếp hàng sau các build dài vài phút.
    base = config.REPOS_DIR / ".wt" / project
    if os.getenv("RESTEP_POOL"):  # nhóm worktree riêng cho một lượt chạy (vd kiểm tra tuần tự = song song)
        pool = f"{pool}_{os.environ['RESTEP_POOL']}"
    if pool != "build":
        base = base / f"_{pool}"
    base.mkdir(parents=True, exist_ok=True)
    n = max(1, config.SLOTS_PER_PROJECT)
    lf = None
    slot = None
    while slot is None:
        for i in range(n):
            f = open(base / f".slot{i}.lock", "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                f.close()
                continue
            lf, slot = f, i
            break
        if slot is None:  # mọi slot bận: chờ slot 0..n-1 theo vòng
            f = open(base / f".slot{threading.get_ident() % n}.lock", "w")
            fcntl.flock(f, fcntl.LOCK_EX)
            lf, slot = f, threading.get_ident() % n
    tree = base / str(slot)
    try:
        if not (tree / ".git").exists():
            with locked(project + ".wtadd"):
                _git(repo, "worktree", "prune", check=False)
                _git(repo, "worktree", "add", "--detach", "--no-checkout", str(tree), commit)
        yield checkout(project, commit, tree)
    finally:
        fcntl.flock(lf, fcntl.LOCK_UN)
        lf.close()


def read_at(project: str, commit: str, rel: str) -> str | None:
    r = _git(ensure_clone(project), "show", f"{commit}:{rel}", check=False)
    return r.stdout if r.returncode == 0 else None


def list_java_files(project: str, commit: str) -> list[str]:
    r = _git(ensure_clone(project), "ls-tree", "-r", "--name-only", commit)
    return [p for p in r.stdout.splitlines() if p.endswith(".java")]


def project_structure(project: str, commit: str, file_path_before: str) -> list[str]:
    """Tái hiện get_project_structure_with_java_files của harness gốc: các .java có chứa 3 thành phần
    đầu của đường dẫn file nguồn (thường là module/src/main hoặc src/main/java)."""
    parts = file_path_before.split("/")
    parent = "/".join(parts[:3])
    return sorted(p for p in list_java_files(project, commit) if parent in p)


def subclasses_of(project: str, commit: str, simple: str) -> set[str]:
    """Tên file (không .java) của các lớp `extends <simple>` tại commit, qua git grep (nhanh, không checkout)."""
    prefetch_java(project, commit)
    r = _git(ensure_clone(project), "grep", "-l", "-E", rf"extends\s+{simple}\b", commit, "--", "*.java", check=False)
    out = set()
    for ln in r.stdout.splitlines():
        path = ln.split(":", 1)[-1]
        out.add(path.rsplit("/", 1)[-1][:-5])
    return out
