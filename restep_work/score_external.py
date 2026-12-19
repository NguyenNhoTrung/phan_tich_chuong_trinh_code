"""Chấm bộ trả lời bên ngoài (không qua pipeline LLM) bằng harness của dự án.

Nhánh A+ (Acand): output là plain text, dùng harness.parse_output rồi verify.
Nhánh C: output là JSON {ranking, new_name, rationale} hoặc plain text (json_mode=khong).
  - JSON: chạy engine với ranking đã cho (giống arm_C nhưng bỏ qua lời gọi LLM).
  - Plain text: dùng harness.parse_output rồi verify (giống A+).

    PYTHONPATH=. python restep_work/score_external.py \
        --answers /path/to/tra_loi \
        --manifest restep_work/de_bai_llm/manifest.jsonl \
        --mau200 restep_work/de_bai_llm/mau200.txt \
        --level build \
        --output restep_work/runs/kb11_sonnet55/results.jsonl \
        --workers 4
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from restep_pilot import arms, bench, config, engine, harness, metrics, repo
from restep_pilot.arms import RunCfg

_print_lock = threading.Lock()


def _log(msg):
    with _print_lock:
        print(msg, file=sys.stderr, flush=True)


def build_stt_map(manifest: Path) -> dict[int, dict]:
    rows = {}
    with manifest.open() as f:
        for ln in f:
            r = json.loads(ln)
            rows.setdefault(r["stt"], {})[r["arm"]] = r
    return rows


def score_acand(x: dict, answer_text: str, cfg: RunCfg) -> dict:
    """Chấm nhánh A+ (Acand): LLM tự viết code."""
    t0 = time.time()
    f, msg = harness.parse_output(x["type"], answer_text, cfg.contract)
    v = harness.verify(x, f, msg, up_to=cfg.level, contract=cfg.contract)
    al = metrics.alignment(x, f)
    official = v.official
    return {
        "iid": bench.iid(x), "type": x["type"], "arm": "Acand", "contract": cfg.contract,
        "passed": v.passed, "level_reached": v.level_reached, "message": v.message[:500],
        "official": official,
        "aligned": al.get("aligned"),
        "aligned_success": (bool(official) and bool(al.get("aligned"))) if official is not None else None,
        "seconds": round(time.time() - t0, 1),
        "verify_seconds": v.seconds,
        "infra_error": v.message[:300] if v.infra else None,
        "fields": harness._fields_dict(f) if hasattr(harness, '_fields_dict') else None,
    }


def _feasible(x, commit, cfg):
    files = repo.list_java_files(x["projectName"], commit)
    subs = repo.subclasses_of(x["projectName"], commit, x["classNameBefore"].split(".")[-1])
    cands = engine.enumerate_candidates(x, files, subclasses=subs, contract=cfg.contract)
    feasible = []
    for c in cands[:max(cfg.k * 3, 15)]:
        if commit == x["filePathBefore"]:
            src = x["sourceCodeBeforeForWhole"]
        else:
            src = repo.read_at(x["projectName"], commit, c.path)
        if src is None:
            continue
        er = engine.sd_move(x, c.path, src, target_type=c.type_name)
        if er.ok or er.reason == "name_clash_in_target":
            feasible.append(c)
        if len(feasible) >= cfg.k:
            break
    return cands, feasible


def _target_src(x, commit, path):
    if path == x["filePathBefore"]:
        return x["sourceCodeBeforeForWhole"]
    return repo.read_at(x["projectName"], commit, path)


def _inner_ok(v, cfg):
    return v.level_reached == cfg.inner_level or v.level_reached == "build"


def score_c_json(x: dict, answer_json: dict, cfg: RunCfg) -> dict:
    """Chấm nhánh C (JSON): engine + ranking từ LLM."""
    t0 = time.time()
    want_name = x["type"] == "Move And Rename Method"
    ranking = [int(i) for i in answer_json.get("ranking", []) if isinstance(i, int) or (isinstance(i, str) and i.isdigit())]
    new_name = answer_json.get("new_name") if want_name else None
    rationale = answer_json.get("rationale", "")

    commit = repo.resolve_before_commit(x)
    if not commit:
        return {"iid": bench.iid(x), "type": x["type"], "arm": "C", "contract": cfg.contract,
                "skipped": "commit unresolved"}

    cands, feasible = _feasible(x, commit, cfg)
    ranking = [i for i in ranking if 0 <= i < len(feasible)]
    seen = set()
    ranking = [i for i in ranking if not (i in seen or seen.add(i))]
    ranking += [i for i in range(len(feasible)) if i not in seen]

    order = [feasible[i] for i in ranking]
    d = bench.parse_decision(x)

    f_result = None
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
        log.append({"path": c.path, "type": c.type_name, "inner": v.passed, "msg": v.message[:200]})
        if _inner_ok(v, cfg):
            f_result = er.fields
            break

    if f_result is not None:
        v = harness.verify(x, f_result, "", up_to=cfg.level, contract=cfg.contract)
    else:
        v = harness.Verdict("", {"parse": True, "struct": False}, message="no candidate passed")

    al = metrics.alignment(x, f_result)
    official = v.official
    gold_t = d.target_class if cfg.contract == "extended" else None
    return {
        "iid": bench.iid(x), "type": x["type"], "arm": "C", "contract": cfg.contract,
        "passed": v.passed, "level_reached": v.level_reached, "message": v.message[:500],
        "official": official,
        "aligned": al.get("aligned"),
        "aligned_success": (bool(official) and bool(al.get("aligned"))) if official is not None else None,
        "llm_calls": 0, "n_verify": n_verify,
        "seconds": round(time.time() - t0, 1),
        "verify_seconds": v.seconds,
        "infra_error": v.message[:300] if v.infra else None,
        "route": "engine",
        "llm_choice": [order[0].path, order[0].type_name] if order else None,
        "new_name": new_name, "rationale": rationale,
        "n_feasible": len(feasible),
        "engine_log": log,
        "gold_in_feasible": engine.recall_at_k(feasible, d.target_path, gold_type=gold_t)["rank"] is not None,
    }


def score_c_text(x: dict, answer_text: str, cfg: RunCfg) -> dict:
    """Chấm nhánh C (plain text, json_mode=khong): giống Acand."""
    t0 = time.time()
    f, msg = harness.parse_output(x["type"], answer_text, cfg.contract)
    v = harness.verify(x, f, msg, up_to=cfg.level, contract=cfg.contract)
    al = metrics.alignment(x, f)
    official = v.official
    return {
        "iid": bench.iid(x), "type": x["type"], "arm": "C", "contract": cfg.contract,
        "passed": v.passed, "level_reached": v.level_reached, "message": v.message[:500],
        "official": official,
        "aligned": al.get("aligned"),
        "aligned_success": (bool(official) and bool(al.get("aligned"))) if official is not None else None,
        "seconds": round(time.time() - t0, 1),
        "verify_seconds": v.seconds,
        "infra_error": v.message[:300] if v.infra else None,
        "route": "no_json",
    }


def process_one(stt: int, iid: str, x: dict, answers_dir: Path, json_modes: dict, cfg: RunCfg) -> list[dict]:
    num = f"{stt:03d}"
    results = []

    # A+ (Acand)
    afile = answers_dir / "A+" / f"{num}.txt"
    if afile.exists():
        text = afile.read_text(encoding="utf-8", errors="replace")
        try:
            rec = score_acand(x, text, cfg)
            rec["stt"] = stt
            results.append(rec)
        except Exception as e:
            results.append({"stt": stt, "iid": iid, "arm": "Acand", "error": str(e)[:500]})

    # C
    cfile = answers_dir / "C" / f"{num}.txt"
    if cfile.exists():
        text = cfile.read_text(encoding="utf-8", errors="replace")
        is_json = json_modes.get((num, "C"), False)
        if is_json:
            try:
                js = json.loads(text)
                rec = score_c_json(x, js, cfg)
            except json.JSONDecodeError:
                rec = score_c_text(x, text, cfg)
                rec["route"] = "json_parse_fail"
            except Exception as e:
                rec = {"stt": stt, "iid": iid, "arm": "C", "error": str(e)[:500]}
        else:
            try:
                rec = score_c_text(x, text, cfg)
            except Exception as e:
                rec = {"stt": stt, "iid": iid, "arm": "C", "error": str(e)[:500]}
        rec["stt"] = stt
        results.append(rec)

    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--answers", required=True, help="Path to tra_loi/ directory")
    ap.add_argument("--manifest", default="restep_work/de_bai_llm/manifest.jsonl")
    ap.add_argument("--mau200", default="restep_work/de_bai_llm/mau200.txt")
    ap.add_argument("--danh-sach", default=None, help="Path to danh_sach.csv for json_mode info")
    ap.add_argument("--level", default="build", choices=["parse", "struct", "rm", "build"])
    ap.add_argument("--contract", default="original")
    ap.add_argument("--output", default="restep_work/runs/kb11_sonnet55/results.jsonl")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    answers_dir = Path(args.answers)
    manifest = ROOT / args.manifest
    mau200_file = ROOT / args.mau200

    stt_map = build_stt_map(manifest)
    mau200_iids = set(mau200_file.read_text().split())
    X = {bench.iid(x): x for x in bench.load_bench()}

    # json_mode from danh_sach.csv
    json_modes = {}
    if args.danh_sach:
        with open(args.danh_sach) as f:
            for r in csv.DictReader(f):
                json_modes[(r["so"], r["nhanh"])] = r["json_mode"] == "co"

    cfg = RunCfg(level=args.level, inner_level="rm", k=5, budget=3, max_verify=3, rep=0, contract=args.contract)

    # Collect tasks: stt -> iid for mau200
    tasks = []
    for stt, arm_rows in sorted(stt_map.items()):
        iid = next(iter(arm_rows.values()))["iid"]
        if iid not in mau200_iids:
            continue
        if iid not in X:
            _log(f"WARNING: {iid} not in benchmark")
            continue
        tasks.append((stt, iid, X[iid]))

    _log(f"Scoring {len(tasks)} instances × 2 arms, level={args.level}, workers={args.workers}")

    out_path = ROOT / args.output
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Load existing results to skip
    done = set()
    if out_path.exists():
        with out_path.open() as f:
            for ln in f:
                try:
                    r = json.loads(ln)
                    done.add((r.get("iid", ""), r.get("arm", "")))
                except:
                    pass
        _log(f"Skipping {len(done)} already-scored records")

    total = len(tasks)
    completed = 0
    t0 = time.time()

    with out_path.open("a", encoding="utf-8") as fout:
        lock = threading.Lock()

        def do_one(stt, iid, x):
            results = []
            for rec in process_one(stt, iid, x, answers_dir, json_modes, cfg):
                if (rec.get("iid", ""), rec.get("arm", "")) in done:
                    continue
                results.append(rec)
            return results

        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {pool.submit(do_one, stt, iid, x): (stt, iid) for stt, iid, x in tasks}
            for fut in as_completed(futures):
                stt, iid = futures[fut]
                completed += 1
                try:
                    results = fut.result()
                    with lock:
                        for rec in results:
                            fout.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
                            fout.flush()
                    for rec in results:
                        status = "OK" if rec.get("official") else ("INFRA" if rec.get("infra_error") else "FAIL")
                        arm = rec.get("arm", "?")
                        _log(f"[{completed}/{total}] {stt:03d} {arm:6s} {status:5s} {rec.get('level_reached','')} "
                             f"- {iid[:40]}")
                except Exception as e:
                    _log(f"[{completed}/{total}] {stt:03d} ERROR: {e}")

    _log(f"\nDone in {time.time()-t0:.0f}s. Results: {out_path}")

    # Summary
    results = []
    with out_path.open() as f:
        for ln in f:
            try:
                results.append(json.loads(ln))
            except:
                pass
    for arm in ("Acand", "C"):
        recs = [r for r in results if r.get("arm") == arm]
        ok = sum(1 for r in recs if r.get("official"))
        n = len(recs)
        infra = sum(1 for r in recs if r.get("infra_error"))
        err = sum(1 for r in recs if r.get("error"))
        _log(f"{arm:6s}: {ok}/{n} official ({ok/n*100:.1f}%), {infra} infra, {err} errors")


if __name__ == "__main__":
    main()
