"""Các nhánh thí nghiệm. Mỗi nhánh nhận một instance, trả về một bản ghi JSON-able.

| Nhánh | Quyết định | Thực thi | Thông tin đầu vào            | Lời gọi LLM | Lần kiểm tra trong vòng |
|-------|-----------|----------|------------------------------|-------------|-------------------------|
| A     | LLM       | LLM      | prompt gốc                   | 1           | 0                       |
| Acand | LLM       | LLM      | prompt gốc + ứng viên của C  | 1           | 0                       |
| B     | Developer | LLM      | prompt gốc + quyết định dev  | 1           | 0  (chẩn đoán)          |
| C     | LLM       | Engine   | ứng viên (giống Acand)       | ≤ 2 ≤ B     | ≤ V                     |
| D     | Developer | Engine   | quyết định dev               | 0           | 0  (chẩn đoán)          |
| Z     | Heuristic | Engine   | ứng viên                     | 0           | ≤ V                     |
| CFL   | LLM       | LLM      | prompt gốc + lỗi từ vòng trước| ≤ B        | ≤ V                     |
| BoN   | LLM       | LLM      | prompt gốc, N mẫu            | N ≤ B       | ≤ V                     |

Quy tắc công bằng (xem PREREGISTRATION.md):
  * Cùng model, cùng `contract` (original | extended), cùng tầng chấm cuối `level` cho mọi nhánh.
  * Mọi nhánh có vòng lặp dùng chung ngân sách B lời gọi LLM và V lần gọi bộ kiểm tra (`inner_level`).
  * Acand và C thấy y hệt danh sách ứng viên (prompts.candidate_lines) -> C − Acand đo đúng tác dụng của engine.
  * Thất bại do hạ tầng (khóa, mạng, cache hỏng, JVM test chết) ghi `infra_error` và được chạy lại, không tính.
"""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass

from . import repo
from . import bench
from . import engine
from . import engine_extract
from . import harness
from . import metrics
from . import prompts
from .llm import LLM

ENGINE_TYPES = ("Move Method", "Move And Rename Method", "Extract Method")
EXTRACT_ENGINE = False  # v5 (24/11): engine cho Extract Method; bật bằng `run --extract-engine`


def _has_engine(x) -> bool:
    return x["type"] in ENGINE_TYPES and (EXTRACT_ENGINE or x["type"] != "Extract Method")


@dataclass
class RunCfg:
    level: str = "rm"  # tầng chấm cuối: parse|struct|rm|build (official = rm ∧ build)
    inner_level: str = "rm"  # tầng dùng trong vòng lặp (T0: không chạy test)
    k: int = 5  # số ứng viên đưa cho LLM (C và Acand)
    budget: int = 3  # B: tối đa số lời gọi LLM mỗi instance (C, CFL, BoN)
    max_verify: int = 3  # V: tối đa số lần gọi bộ kiểm tra trong vòng lặp mỗi instance (C, Z, CFL, BoN)
    bon_temperature: float = 0.8
    rep: int = 0
    compile_only: bool = False
    allow_fallback: bool = True
    contract: str = "original"  # original | extended
    rank_subclasses: bool = True


def _rec(x, arm, cfg: RunCfg | None = None, **kw):
    return {"iid": bench.iid(x), "type": x["type"], "project": x["projectName"], "arm": arm,
            "contract": cfg.contract if cfg else None, **kw}


def _finish(x, arm, f, pmsg, cfg: RunCfg, t0, calls, extra=None, n_verify: int = 0) -> dict:
    v = harness.verify(x, f, pmsg, up_to=cfg.level, compile_only=cfg.compile_only, contract=cfg.contract)
    al = metrics.alignment(x, f)
    official = v.official
    rec = _rec(x, arm, cfg, passed=v.passed, level_reached=v.level_reached, message=v.message[:500],
               official=official, aligned=al.get("aligned"), align=al,
               aligned_success=(bool(official) and bool(al.get("aligned"))) if official is not None else None,
               llm_calls=calls, n_verify=n_verify, seconds=round(time.time() - t0, 1), verify_seconds=v.seconds,
               fields=_fields_dict(f), **(extra or {}))
    if v.infra:
        rec["infra_error"] = v.message[:300]
    return rec


def _fields_dict(f):
    if f is None:
        return None
    return {"target_file_path": f.target_file_path, "target_type": f.target_type, "moved_code": f.moved_code,
            "refactored_code": f.refactored_code, "extra_target_imports": f.extra_target_imports}


def _structure(x) -> list[str] | None:
    c = repo.resolve_before_commit(x)
    return repo.project_structure(x["projectName"], c, x["filePathBefore"]) if c else None


def _prompt(x, cfg: RunCfg) -> tuple[str, str]:
    stored = prompts.stored_prompts().get(bench.iid(x))
    p, src = prompts.baseline_prompt(x, None if stored else _structure(x), contract=cfg.contract)
    p2 = prompts.fit_context(p, x)  # mọi nhánh dùng _prompt -> cùng một bản cắt
    return (p2, src + "+trunc") if p2 != p else (p, src)


def _inner_ok(v: harness.Verdict, cfg: RunCfg) -> bool:
    return v.level_reached == cfg.inner_level or v.level_reached == "build"


# --------------------------------------------------------------------------- A, Acand, B

def arm_A(x, llm: LLM, cfg: RunCfg) -> dict:
    t0 = time.time()
    p, src = _prompt(x, cfg)
    out = llm.chat([{"role": "user", "content": p}], rep=cfg.rep, tag="A")
    f, msg = harness.parse_output(x["type"], out, cfg.contract)
    return _finish(x, "A", f, msg, cfg, t0, 1, {"prompt_source": src, "raw": out})


def arm_Acand(x, llm: LLM, cfg: RunCfg) -> dict:
    """A + đúng danh sách ứng viên nhánh C thấy. C − Acand = tác dụng của engine; Acand − A = tác dụng của thông tin."""
    t0 = time.time()
    if not _has_engine(x):
        return _rec(x, "Acand", cfg, skipped="no candidates for type")
    if x["type"] == "Extract Method":
        return _extract_Acand(x, llm, cfg, t0)
    commit = repo.resolve_before_commit(x)
    if not commit:
        return _rec(x, "Acand", cfg, skipped="commit unresolved")
    _, feasible = _feasible(x, commit, cfg)
    p, src = _prompt(x, cfg)
    if feasible:
        p = prompts.with_decision(p, prompts.candidates_block(feasible, cfg.k))
    out = llm.chat([{"role": "user", "content": p}], rep=cfg.rep, tag="Acand")
    f, msg = harness.parse_output(x["type"], out, cfg.contract)
    return _finish(x, "Acand", f, msg, cfg, t0, 1, {"prompt_source": src, "raw": out,
                                                       "n_feasible": len(feasible)})


def arm_B(x, llm: LLM, cfg: RunCfg) -> dict:
    t0 = time.time()
    d = bench.parse_decision(x)
    p, src = _prompt(x, cfg)
    p = prompts.with_decision(p, prompts.decision_block(x, d, contract=cfg.contract))
    out = llm.chat([{"role": "user", "content": p}], rep=cfg.rep, tag="B")
    f, msg = harness.parse_output(x["type"], out, cfg.contract)
    return _finish(x, "B", f, msg, cfg, t0, 1, {"prompt_source": src, "raw": out})


# --------------------------------------------------------------------------- engine helpers

def _candidates(x, commit, cfg: RunCfg):
    files = repo.list_java_files(x["projectName"], commit)
    subs = repo.subclasses_of(x["projectName"], commit, x["classNameBefore"].split(".")[-1]) if cfg.rank_subclasses else None
    return engine.enumerate_candidates(x, files, subclasses=subs, contract=cfg.contract)


def _target_src(x, commit, path):
    if path == x["filePathBefore"]:
        return x["sourceCodeBeforeForWhole"]
    return repo.read_at(x["projectName"], commit, path)


def _feasible(x, commit, cfg: RunCfg):
    """Ứng viên đã lọc bằng precondition của engine (tối đa k). Dùng CHUNG cho C và Acand."""
    cands = _candidates(x, commit, cfg)
    feasible = []
    for c in cands[:max(cfg.k * 3, 15)]:
        src = _target_src(x, commit, c.path)
        if src is None:
            continue
        er = engine.sd_move(x, c.path, src, target_type=c.type_name)
        if er.ok or er.reason == "name_clash_in_target":
            m = re.search(r"^[^\n{]*\b(class|interface|enum|record)\s+\w+[^{]*", src, re.M)
            c.summary = m.group(0).strip()[:160] if m and not c.type_name else ""
            feasible.append(c)
        if len(feasible) >= cfg.k:
            break
    return cands, feasible


def _engine_try(x, commit, order: list, new_name, cfg: RunCfg) -> tuple[harness.Fields | None, list, int]:
    """Thử lần lượt ứng viên (Candidate): precondition engine -> kiểm tra trong vòng (inner_level), tối đa V lần.
    Trả về (Fields đầu tiên qua, log, số lần đã gọi bộ kiểm tra)."""
    log = []
    n_verify = 0
    for c in order:
        if n_verify >= cfg.max_verify:
            break
        src = _target_src(x, commit, c.path)
        if src is None:
            log.append({"path": c.path, "type": c.type_name, "fail": "missing"})
            continue
        er = engine.sd_move(x, c.path, src, new_name=new_name, target_type=c.type_name)
        if not er.ok:
            log.append({"path": c.path, "type": c.type_name, "fail": er.reason})
            continue
        n_verify += 1
        v = harness.verify(x, er.fields, "", up_to=cfg.inner_level, contract=cfg.contract)
        log.append({"path": c.path, "type": c.type_name, "inner": v.passed, "msg": v.message[:200],
                    "flags": sorted(er.flags)})
        if _inner_ok(v, cfg):
            return er.fields, log, n_verify
    return None, log, n_verify


def _gold_type(x, d, cfg: RunCfg) -> str | None:
    return d.target_class if cfg.contract == "extended" else None


# --------------------------------------------------------------------------- D, Z (không LLM)

def arm_D(x, llm, cfg: RunCfg) -> dict:
    t0 = time.time()
    if not _has_engine(x):
        return _rec(x, "D", cfg, skipped="no engine for type")
    if x["type"] == "Extract Method":
        return _extract_D(x, cfg, t0)
    d = bench.parse_decision(x)
    commit = repo.resolve_before_commit(x)
    if not commit:
        return _rec(x, "D", cfg, skipped="commit unresolved")
    name = d.new_name if x["type"] == "Move And Rename Method" else None
    src = _target_src(x, commit, d.target_path)
    if src is None:
        return _finish(x, "D", None, "developer target file absent before refactoring", cfg, t0, 0,
                       {"engine_reason": "target_absent"})
    er = engine.sd_move(x, d.target_path, src, new_name=name, target_type=_gold_type(x, d, cfg))
    if not er.ok:
        return _finish(x, "D", None, f"precondition: {er.reason}", cfg, t0, 0, {"engine_reason": er.reason})
    return _finish(x, "D", er.fields, "", cfg, t0, 0, {"engine_flags": sorted(er.flags)})


def arm_Z(x, llm, cfg: RunCfg) -> dict:
    t0 = time.time()
    if not _has_engine(x):
        return _rec(x, "Z", cfg, skipped="no engine for type")
    if x["type"] == "Extract Method":
        return _extract_Z(x, cfg, t0)
    commit = repo.resolve_before_commit(x)
    if not commit:
        return _rec(x, "Z", cfg, skipped="commit unresolved")
    cands = _candidates(x, commit, cfg)
    d = bench.parse_decision(x)
    rk = engine.recall_at_k(cands, d.target_path, gold_type=_gold_type(x, d, cfg))
    f, log, nv = _engine_try(x, commit, cands[:10], None, cfg)
    msg = "" if f else "no feasible candidate passed inner checks"
    return _finish(x, "Z", f, msg, cfg, t0, 0, {"ranker": rk, "engine_log": log}, n_verify=nv)


# --------------------------------------------------------------------------- C = ReStep

def arm_C(x, llm: LLM, cfg: RunCfg) -> dict:
    t0 = time.time()
    if x["type"] == "Extract Method" and _has_engine(x):
        return _extract_C(x, llm, cfg, t0)
    if not _has_engine(x):
        # Chưa có engine cho loại này: ReStep rơi về đường dự phòng = LLM tự sinh mã bằng đúng prompt của A
        # (1 lời gọi, không vòng kiểm tra). Ghi route để báo cáo tách riêng; khác A chỉ ở nhiễu lấy mẫu.
        p, src = _prompt(x, cfg)
        out = llm.chat([{"role": "user", "content": p}], rep=cfg.rep, tag="C-noengine")
        f, msg = harness.parse_output(x["type"], out, cfg.contract)
        return _finish(x, "C", f, msg, cfg, t0, 1, {"route": "no_engine", "prompt_source": src, "raw": out})
    commit = repo.resolve_before_commit(x)
    if not commit:
        return _rec(x, "C", cfg, skipped="commit unresolved")
    cands, feasible = _feasible(x, commit, cfg)
    d = bench.parse_decision(x)
    want_name = x["type"] == "Move And Rename Method"
    calls = 0
    ranking, new_name, rationale = [], None, ""
    if feasible and calls < cfg.budget:
        out = llm.chat([{"role": "system", "content": prompts.DECIDE_SYSTEM},
                        {"role": "user", "content": prompts.decide_prompt(x, feasible, cfg.k, want_name)}],
                       json_mode=True, rep=cfg.rep, tag="C-decide")
        calls += 1
        try:
            js = json.loads(out)
            ranking = [int(i) for i in js.get("ranking", []) if 0 <= int(i) < len(feasible)]
            new_name = js.get("new_name") if want_name else None
            rationale = js.get("rationale", "")
        except Exception:
            ranking = []
        seen = set()
        ranking = [i for i in ranking if not (i in seen or seen.add(i))]
        ranking += [i for i in range(len(feasible)) if i not in seen]
    order = [feasible[i] for i in ranking]
    f, log, nv = _engine_try(x, commit, order, new_name, cfg) if order else (None, [], 0)
    gold_t = _gold_type(x, d, cfg)
    extra = {"llm_choice": [order[0].path, order[0].type_name] if order else None, "new_name": new_name,
             "rationale": rationale, "n_feasible": len(feasible), "engine_log": log, "route": "engine",
             "gold_in_feasible": engine.recall_at_k(feasible, d.target_path, gold_type=gold_t)["rank"] is not None}
    if f is None and cfg.allow_fallback and calls < cfg.budget:
        # đường dự phòng: LLM tự sinh mã, nhưng quyết định vẫn là của LLM (hoặc top-1 ranker nếu không có)
        top = order[0] if order else (cands[0] if cands else None)
        p, _ = _prompt(x, cfg)
        if top:
            p = prompts.with_decision(p, prompts.decision_block(x, d, target_path=top.path, new_name=new_name,
                                                                 target_type=top.type_name, contract=cfg.contract))
        out = llm.chat([{"role": "user", "content": p}], rep=cfg.rep, tag="C-fallback")
        calls += 1
        f, msg = harness.parse_output(x["type"], out, cfg.contract)
        extra["route"] = "fallback"
        return _finish(x, "C", f, msg, cfg, t0, calls, extra, n_verify=nv)
    return _finish(x, "C", f, "" if f else "no candidate passed", cfg, t0, calls, extra, n_verify=nv)


# --------------------------------------------------------------------------- Extract Method (v5)

def _xfeasible(x, cfg: RunCfg):
    """(Analyzer, toàn bộ đoạn khả thi đã xếp hạng). Top-k dùng CHUNG cho C, Acand, Z."""
    return engine_extract.ranked_fragments(x["sourceCodeBeforeRefactoring"])


def _xengine_try(x, an, order, names, cfg: RunCfg):
    log, nv = [], 0
    for f, name in zip(order, names):
        if nv >= cfg.max_verify:
            break
        er = engine_extract.apply(x, an, f, name)
        if not er.ok:
            log.append({"lines": [f.line_from, f.line_to], "fail": er.reason})
            continue
        nv += 1
        v = harness.verify(x, er.fields, "", up_to=cfg.inner_level, contract=cfg.contract)
        log.append({"lines": [f.line_from, f.line_to], "inner": v.passed, "msg": v.message[:200]})
        if _inner_ok(v, cfg):
            return er.fields, log, nv
    return None, log, nv


def _gold_rank(x, an, frs):
    gold = metrics.dev_extract_removed(x)
    if not gold or an is None:
        return None
    for i, f in enumerate(frs):
        if metrics.jaccard(metrics.statements(an.m.src[an.t[f.a].start:an.t[f.b].end]), gold) >= 0.8:
            return i
    return None


def _extract_Acand(x, llm, cfg, t0):
    an, frs = _xfeasible(x, cfg)
    p, src = _prompt(x, cfg)
    if frs:
        p = prompts.with_decision(p, prompts.extract_candidates_block(frs, cfg.k))
    out = llm.chat([{"role": "user", "content": p}], rep=cfg.rep, tag="Acand")
    f, msg = harness.parse_output(x["type"], out, cfg.contract)
    return _finish(x, "Acand", f, msg, cfg, t0, 1, {"prompt_source": src, "raw": out, "n_feasible": len(frs)})


def _extract_D(x, cfg, t0):
    an, frs = _xfeasible(x, cfg)
    gold = metrics.dev_extract_removed(x)
    best, bs = None, 0.0
    for f in frs if an else []:
        j = metrics.jaccard(metrics.statements(an.m.src[an.t[f.a].start:an.t[f.b].end]), gold)
        if j > bs:
            best, bs = f, j
    if best is None or bs < 0.5:
        return _finish(x, "D", None, "precondition: developer fragment not extractable by engine", cfg, t0, 0,
                       {"engine_reason": "gold_infeasible", "gold_jaccard": round(bs, 3)})
    d = bench.parse_decision(x)
    er = engine_extract.apply(x, an, best, d.new_name or engine_extract.suggest_name(an, best))
    if not er.ok:
        return _finish(x, "D", None, f"precondition: {er.reason}", cfg, t0, 0, {"engine_reason": er.reason})
    return _finish(x, "D", er.fields, "", cfg, t0, 0, {"gold_jaccard": round(bs, 3)})


def _extract_Z(x, cfg, t0):
    an, frs = _xfeasible(x, cfg)
    order = frs[:10]
    f, log, nv = _xengine_try(x, an, order, [engine_extract.suggest_name(an, g) for g in order], cfg) \
        if order else (None, [], 0)
    rk = _gold_rank(x, an, frs)
    return _finish(x, "Z", f, "" if f else "no feasible fragment passed inner checks", cfg, t0, 0,
                   {"engine_log": log, "n_feasible": len(frs), "gold_rank": rk}, n_verify=nv)


def _extract_C(x, llm, cfg, t0):
    an, frs = _xfeasible(x, cfg)
    feas = frs[:cfg.k]
    calls, ranking, new_name, rationale = 0, [], None, ""
    if feas:
        out = llm.chat([{"role": "system", "content": prompts.EXTRACT_DECIDE_SYSTEM},
                        {"role": "user", "content": prompts.extract_decide_prompt(x, feas, cfg.k)}],
                       json_mode=True, rep=cfg.rep, tag="C-decide")
        calls += 1
        try:
            js = json.loads(out)
            ranking = [int(i) for i in js.get("ranking", []) if 0 <= int(i) < len(feas)]
            new_name = js.get("new_name") or None
            rationale = js.get("rationale", "")
        except Exception:
            ranking = []
        seen = set()
        ranking = [i for i in ranking if not (i in seen or seen.add(i))]
        ranking += [i for i in range(len(feas)) if i not in seen]
    order = [feas[i] for i in ranking]
    name = new_name if new_name and re.match(r"^[A-Za-z_$][\w$]*$", new_name) else None
    names = [name or engine_extract.suggest_name(an, f) for f in order]
    f, log, nv = _xengine_try(x, an, order, names, cfg) if order else (None, [], 0)
    rk = _gold_rank(x, an, feas)
    extra = {"llm_choice": [order[0].line_from, order[0].line_to] if order else None, "new_name": new_name,
             "rationale": rationale, "n_feasible": len(frs), "engine_log": log, "route": "engine",
             "gold_in_feasible": rk is not None}
    if f is None and cfg.allow_fallback and calls < cfg.budget:
        p, _ = _prompt(x, cfg)
        if order:
            p = prompts.with_decision(p, prompts.extract_choice_block(order[0], name))
        out = llm.chat([{"role": "user", "content": p}], rep=cfg.rep, tag="C-fallback")
        calls += 1
        f, msg = harness.parse_output(x["type"], out, cfg.contract)
        extra["route"] = "fallback"
        return _finish(x, "C", f, msg, cfg, t0, calls, extra, n_verify=nv)
    return _finish(x, "C", f, "" if f else "no candidate passed", cfg, t0, calls, extra, n_verify=nv)


# --------------------------------------------------------------------------- CFL, BoN (đối thủ cùng ngân sách)

def arm_CFL(x, llm: LLM, cfg: RunCfg) -> dict:
    t0 = time.time()
    p, src = _prompt(x, cfg)
    msgs = [{"role": "user", "content": p}]
    f = None
    msg = ""
    hist = []
    rounds = min(cfg.budget, cfg.max_verify)
    for i in range(rounds):
        out = llm.chat(msgs, rep=cfg.rep, tag=f"CFL{i}")
        f, msg = harness.parse_output(x["type"], out, cfg.contract)
        v = harness.verify(x, f, msg, up_to=cfg.inner_level, compile_only=True, contract=cfg.contract)
        hist.append({"round": i, "passed": v.passed, "msg": v.message[:200]})
        if _inner_ok(v, cfg):
            break
        stage = next((lv for lv in harness.LEVELS if v.passed.get(lv) is False), "parse")
        msgs += [{"role": "assistant", "content": out},
                 {"role": "user", "content": prompts.cfl_feedback(stage, v.message or msg)}]
    return _finish(x, "CFL", f, msg, cfg, t0, len(hist), {"rounds": hist, "prompt_source": src},
                   n_verify=len(hist))


def arm_BoN(x, llm: LLM, cfg: RunCfg) -> dict:
    t0 = time.time()
    p, src = _prompt(x, cfg)
    sampler = LLM(llm.model, llm.backend, temperature=cfg.bon_temperature, seed=None)
    # Dùng chung bộ đếm và hàm kiểm tra dừng với llm chính: trần chi phí thấy được chi phí của sampler ngay lúc gọi.
    sampler.usage, sampler.guard = llm.usage, llm.guard
    chosen, chosen_msg, hist = None, "", []
    for i in range(min(cfg.budget, cfg.max_verify)):
        out = sampler.chat([{"role": "user", "content": p}], rep=cfg.rep * 100 + i, tag=f"BoN{i}")
        f, msg = harness.parse_output(x["type"], out, cfg.contract)
        v = harness.verify(x, f, msg, up_to=cfg.inner_level, contract=cfg.contract)
        hist.append({"sample": i, "passed": v.passed})
        if chosen is None:
            chosen, chosen_msg = f, msg
        if _inner_ok(v, cfg):
            chosen, chosen_msg = f, msg
            break
    return _finish(x, "BoN", chosen, chosen_msg, cfg, t0, len(hist), {"samples": hist, "prompt_source": src},
                   n_verify=len(hist))


ARMS = {"A": arm_A, "Acand": arm_Acand, "B": arm_B, "C": arm_C, "D": arm_D, "Z": arm_Z,
        "CFL": arm_CFL, "BoN": arm_BoN}
NEEDS_LLM = {"A", "Acand", "B", "C", "CFL", "BoN"}
