"""Nạp benchmark, kết quả đã công bố, và trích quyết định của developer."""
from __future__ import annotations

import glob
import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from . import config


@lru_cache(maxsize=1)
def load_bench() -> list[dict]:
    return json.loads(config.BENCH_JSON.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def bench_by_id() -> dict[str, dict]:
    return {x["uniqueId"]: x for x in load_bench()}


def iid(x: dict) -> str:
    """Khóa instance. uniqueId không duy nhất tuyệt đối giữa các project nên ghép thêm projectName."""
    return f"{x['projectName']}::{x['uniqueId']}"


# --------------------------------------------------------------------------- kết quả đã công bố

PUBLISHED = {
    # tên nhánh: (glob, cách suy project từ tên file)
    "simple_gpt-4o-mini": "simple prompt/gpt-4o-mini/*.json",
    "simple_deepseek-chat": "simple prompt/deepseek-chat/*.json",
    "rag_gpt-4o-mini": "rag/*.json",
    "ma_gpt-4o-mini": "multi-agent/*.json",
    "agent_gpt-4o": "gpt-4o_result/*.json",
}


def published_success(rec: dict) -> bool | None:
    """Cổng chính thức: RefactoringMiner đúng loại VÀ compile & test qua.

    File 8 repo sau dùng trường 'success'; file 10 repo đầu dùng refactoringMinerResult + compileAndTestResult.
    """
    rm = rec.get("refactoringMinerResult")
    if "compileAndTestResult" in rec:
        return bool(rm) and bool(rec["compileAndTestResult"])
    if "success" in rec:
        return bool(rec["success"])
    return None


@lru_cache(maxsize=None)
def load_published(arm: str) -> dict[str, dict]:
    """Trả về {iid: {'success', 'rm', 'ct', 'code'}}; loại trùng theo uniqueId (giữ bản ghi đầu)."""
    out: dict[str, dict] = {}
    bid = bench_by_id()
    for f in sorted(glob.glob(str(config.RESULTS_DIR / PUBLISHED[arm]))):
        for rec in json.loads(Path(f).read_text(encoding="utf-8")):
            if not isinstance(rec, dict):  # vài file gpt-4o_result có phần tử null
                continue
            uid = rec.get("uniqueId")
            if uid not in bid:
                continue
            key = iid(bid[uid])
            if key in out:
                continue
            out[key] = {
                "success": published_success(rec),
                "rm": rec.get("refactoringMinerResult"),
                "ct": rec.get("compileAndTestResult", rec.get("success")),
                "code": rec.get("refactoredCode") or rec.get("agentRefactoredCode"),
            }
    return out


# --------------------------------------------------------------------------- quyết định của developer

_SIG = r"(?P<vis>\w+ )?(?P<name>[\w$]+)\((?P<params>[^)]*)\)(?: : (?P<ret>.+?))?"


@dataclass
class DevDecision:
    type: str
    source_class: str  # FQN
    source_method: str  # tên đơn
    target_class: str | None = None  # FQN (Move*, Extract And Move)
    target_path: str | None = None
    new_name: str | None = None  # Move And Rename / Extract*: tên method mới
    extracted_code: str | None = None  # Extract*: mã method được extract (của developer)
    inline_into: str | None = None


def parse_decision(x: dict) -> DevDecision:
    t = x["type"]
    desc = x["description"].split("\t", 1)[-1]
    src_cls = x["classNameBefore"]
    src_m = x["methodNameBefore"].split("#")[-1]
    d = DevDecision(t, src_cls, src_m)
    if t in ("Move Method", "Move And Rename Method"):
        m = re.search(r" from class (?P<a>[\w.$]+) to " + _SIG + r" from class (?P<b>[\w.$]+)\s*$", desc)
        if m:
            d.target_class = m.group("b")
            d.new_name = m.group("name")
        d.target_path = x["filePathAfter"]
    elif t == "Extract Method":
        m = re.match(_SIG + r" extracted from ", desc)
        if m:
            d.new_name = m.group("name")
    elif t == "Extract And Move Method":
        m = re.match(_SIG + r" extracted from .* & moved to class (?P<b>[\w.$]+)\s*$", desc)
        if m:
            d.new_name = m.group("name")
            d.target_class = m.group("b")
    elif t == "Move And Inline Method":
        m = re.search(r" moved from class [\w.$]+ to class (?P<b>[\w.$]+) & inlined to " + _SIG + r"$", desc)
        if m:
            d.target_class = m.group("b")
            d.inline_into = m.group("name")
        d.target_path = x["filePathAfter"]
    elif t == "Inline Method":
        m = re.search(r" inlined to " + _SIG + r" in class ", desc)
        if m:
            d.inline_into = m.group("name")
    if t in ("Extract Method", "Extract And Move Method") and d.new_name:
        d.extracted_code = find_method_in(x.get("sourceCodeAfterForWhole", ""), d.new_name)
    if t == "Extract And Move Method" and d.new_name and not d.extracted_code and d.target_class:
        # Sửa 16/11: method được extract nằm ở LỚP ĐÍCH (file khác), không có trong sourceCodeAfterForWhole của file
        # nguồn -> 99/142 bài thiếu đáp án và bị tính "không khớp". Đọc file lớp đích ở commit của developer.
        d.extracted_code = _extracted_in_target(x, d.target_class, d.new_name)
    return d


@lru_cache(maxsize=None)
def _target_file_text(project: str, commit: str, target_class: str) -> str | None:
    from . import repo
    outer = target_class.split("$")[0]
    try:
        cands = [p for p in repo.list_java_files(project, commit) if path_to_fqn(p) == outer]
        if not cands:  # lớp lồng ghi bằng dấu chấm: thử bỏ dần đuôi
            parts = outer.split(".")
            for k in range(len(parts) - 1, 1, -1):
                pre = ".".join(parts[:k])
                cands = [p for p in repo.list_java_files(project, commit) if path_to_fqn(p) == pre]
                if cands:
                    break
        return repo.read_at(project, commit, cands[0]) if cands else None
    except Exception:
        return None


def _extracted_in_target(x: dict, target_class: str, name: str) -> str | None:
    src = _target_file_text(x["projectName"], x["commitId"], target_class)
    return find_method_in(src, name) if src else None


def find_method_in(src: str, name: str) -> str | None:
    """Lấy nguyên văn method tên `name` trong mã nguồn (lần xuất hiện đầu tiên có thân)."""
    from . import jsrc
    toks = jsrc.tokenize(src)
    for i in range(1, len(toks) - 1):
        prev = toks[i - 1]
        # Khai báo: tên đứng sau kiểu trả về (id không phải từ khóa câu lệnh, '>' của generic, ']' của mảng) hoặc
        # sau modifier/annotation (constructor). Sửa 25/11/2026: bản cũ nhận cả lời gọi `if (!m(x)) {` là khai báo
        # (tới '{' của khối if), làm sai đáp án developer ở 210/441 bài Extract Method.
        if toks[i].text == name and toks[i + 1].text == "(" and (
                prev.kind == "id" and prev.text not in ("return", "new", "throw", "else", "case", "yield", "assert")
                or prev.text in (">", "]", ")")):
            close = jsrc.match_close(toks, i + 1)
            if close < 0:
                continue
            j = close + 1
            # giữa ')' và '{' chỉ được có mệnh đề throws
            while j < len(toks) and (toks[j].kind == "id" or toks[j].text in (".", ",", "<", ">", "@")):
                j += 1
            if j < len(toks) and toks[j].text == "{":
                # lùi về đầu khai báo
                k = i - 1
                while k >= 0 and toks[k].text not in (";", "}", "{"):
                    k -= 1
                bclose = jsrc.match_close(toks, j)
                return src[toks[k + 1].start:toks[bclose].end]
    return None


def path_to_fqn(path: str) -> str:
    p = path.replace("\\", "/")
    for root in ("src/main/java/", "src/test/java/", "src/java/", "src/"):
        if root in p:
            p = p.split(root, 1)[1]
            break
    return p[:-5].replace("/", ".") if p.endswith(".java") else p


def module_root(path: str) -> str:
    p = path.replace("\\", "/")
    i = p.find("src/")
    return p[:i] if i >= 0 else ""


def source_set(path: str) -> str:
    return "test" if "/src/test/" in "/" + path or path.startswith("src/test/") else "main"
