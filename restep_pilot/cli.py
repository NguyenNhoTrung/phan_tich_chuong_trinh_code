"""Dòng lệnh. Chạy từ thư mục research_reasoning:  python -m restep_pilot <lệnh> ...

  sample          tạo thứ tự lấy mẫu phân tầng lồng nhau + bảng cỡ mẫu/MDE
  calibrate       (không LLM) proxy RM -> success chính thức trên dữ liệu đã công bố
  audit-harness   (không LLM) chấm lại đầu ra simple prompt đã công bố bằng harness này (P4)
  ranker          (không LLM) Recall@k của bộ xếp hạng lớp đích + thống kê precondition của engine (P3)
  run             chạy các nhánh trên pilot, ghi JSONL, chạy tiếp được nếu bị ngắt
  report          bảng ghép cặp, McNemar, dự phóng Full theo tầng, quyết định tuần tự, AS, chi phí
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from . import stats
from . import arms
from . import bench
from . import config
from . import engine
from . import harness
from . import metrics
from . import models
from . import repo
from . import sampling
from . import stopping
from .llm import LLM

ORDER_FILE = config.WORK / "pilot_order_v2.json"  # v1 (pilot_order.json) lấy mẫu có điều kiện theo kết quả công bố


def _order(args) -> dict:
    if not ORDER_FILE.exists():
        o = sampling.build_order(types=args.types.split(",") if getattr(args, "types", None) else None)
        sampling.save(o, ORDER_FILE)
    return sampling.load(ORDER_FILE)


def _ids(args, order) -> list[str]:
    if args.ids_file:
        return [ln.strip() for ln in Path(args.ids_file).read_text().splitlines() if ln.strip()]
    ids = sampling.take(order, args.n)
    if args.types:
        by = {bench.iid(x): x for x in bench.load_bench()}
        ids = [i for i in ids if by[i]["type"] in args.types.split(",")]
    return ids


# --------------------------------------------------------------------------- sample

def cmd_sample(args):
    o = sampling.build_order(types=args.types.split(",") if args.types else None, seed=args.seed)
    sampling.save(o, ORDER_FILE)
    ids = sampling.take(o, args.n)
    print(f"Đã lưu {ORDER_FILE}. Dev-Prompt: {len(o['dev_prompt'])} instance (không dùng để đánh giá).")
    print(sampling.describe(o, ids))
    print("\nCỡ mẫu ghép cặp cần để phát hiện Δ với power 0.8, α 0.05 (McNemar):")
    print(f"{'Δ':>6s} " + " ".join(f"disc={d:.2f}".rjust(10) for d in (0.15, 0.25, 0.35, 0.5)))
    for delta in (0.05, 0.10, 0.15, 0.20):
        print(f"{delta:6.2f} " + " ".join(f"{stats.required_n(delta, d):10d}" for d in (0.15, 0.25, 0.35, 0.5)))
    print("\nMDE với n hiện tại theo mức bất đồng: " +
          ", ".join(f"disc={d}: {stats.mde(len(ids), d):.3f}" for d in (0.15, 0.25, 0.35)))
    print("\nPhân bổ Neyman cho 120 instance (đoán gain 0.3, loss 0.1):",
          sampling.neyman_allocation(o, 120))


# --------------------------------------------------------------------------- calibrate

def cmd_calibrate(args):
    pub = bench.load_published(args.baseline)
    by = {bench.iid(x): x for x in bench.load_bench()}
    per = collections.defaultdict(list)
    for k, v in pub.items():
        if v["success"] is None or v["rm"] is None:
            continue
        per[by[k]["type"]].append((bool(v["rm"]), bool(v["success"])))
        per["ALL"].append((bool(v["rm"]), bool(v["success"])))
    print(f"Proxy L2 (RefactoringMiner) -> success chính thức, nguồn {args.baseline}")
    print(f"{'type':26s} {'n':>5s} {'RM+':>5s} {'P(succ|RM+)':>12s} {'95% CI':>16s} {'P(succ|RM-)':>12s}")
    for t, pairs in sorted(per.items()):
        r = stats.proxy_calibration(pairs)
        lo, hi = r["ci_pass"]
        print(f"{t:26s} {len(pairs):5d} {r['n_proxy_pass']:5d} {r['P(succ|pass)']:12.3f} "
              f"[{lo:.2f}, {hi:.2f}]".rjust(17) + f" {r['P(succ|fail)']:12.3f}")
    print("\nDùng: success_dự_phóng ≈ Σ_type RM+_type × P(succ|RM+)_type, trước khi tốn giờ build. "
          "Khi đã build một phần, thay bằng tỷ lệ đo được của chính nhánh đó.")


# --------------------------------------------------------------------------- audit-harness (P4)

def cmd_audit(args):
    o = _order(args)
    ids = _ids(args, o)
    pub = bench.load_published(args.baseline)
    by = {bench.iid(x): x for x in bench.load_bench()}
    agree = collections.Counter()
    rows = []
    for i in ids:
        p = pub.get(i)
        if not p or not p["code"]:
            continue
        x = by[i]
        f, msg = harness.parse_output(x["type"], p["code"], args.contract)
        v = harness.verify(x, f, msg, up_to=args.level, contract=args.contract)
        ours = v.passed.get("rm") if args.level in ("rm", "build") else v.passed.get("struct")
        theirs = bool(p["rm"])
        agree[(bool(ours), theirs)] += 1
        rows.append({"iid": i, "type": x["type"], "ours_rm": ours, "pub_rm": theirs, "msg": v.message[:200]})
        print(f"{x['type']:24s} ours={ours!s:5s} pub={theirs!s:5s} {v.message[:90]}", flush=True)
    n = sum(agree.values())
    print(f"\nKhớp RM: {(agree[(True, True)] + agree[(False, False)])}/{n}; "
          f"ours+/pub- = {agree[(True, False)]}, ours-/pub+ = {agree[(False, True)]}")
    out = config.WORK / "audit_harness.jsonl"
    out.write_text("\n".join(json.dumps(r) for r in rows))
    print(f"Chi tiết: {out}. Lệch ours-/pub+ cao => harness này chặt hơn bản gốc; phải giải thích trước khi so.")
    rate = (agree[(True, True)] + agree[(False, False)]) / n if n else 0.0
    if rate < args.min_agree:
        print(f"CỔNG 0 KHÔNG ĐẠT: khớp RM {rate:.1%} < {args.min_agree:.0%}.")
        sys.exit(1)
    print(f"Cổng 0 (P4): khớp RM {rate:.1%} >= {args.min_agree:.0%}.")


# --------------------------------------------------------------------------- ranker / P3

def cmd_ranker(args):
    o = _order(args)
    args.types = args.types or ",".join(config.MOVE_TYPES)
    ids = _ids(args, o)
    by = {bench.iid(x): x for x in bench.load_bench()}
    rk = collections.Counter()
    reasons = collections.Counter()
    n = 0
    for i in ids:
        x = by[i]
        if x["type"] not in config.MOVE_TYPES:
            continue
        c = repo.resolve_before_commit(x)
        if not c:
            reasons["commit_unresolved"] += 1
            continue
        n += 1
        cfg = arms.RunCfg(contract=args.contract)
        cands = arms._candidates(x, c, cfg)
        d = bench.parse_decision(x)
        gold_t = d.target_class if args.contract == "extended" else None
        r = engine.recall_at_k(cands, d.target_path, gold_type=gold_t)
        for k, v in r.items():
            if k.startswith("R@"):
                rk[k] += v
        src = arms._target_src(x, c, d.target_path)
        er = engine.sd_move(x, d.target_path, src, target_type=gold_t) if src else None
        reasons["ok" if er and er.ok else (er.reason if er else "dev_target_absent")] += 1
        print(f"{x['projectName']:14s} rank={r['rank']!s:5s}/{r['n_cand']:<4d} engine(dev)="
              f"{'ok' if er and er.ok else (er.reason if er else 'absent')}", flush=True)
    if n:
        print("\nRecall@k (bộ xếp hạng, không LLM): " + ", ".join(f"{k}={v / n:.2f}" for k, v in sorted(rk.items())))
    print("Engine trên lớp đích của developer (precondition, P3): " + dict(reasons).__repr__())


# --------------------------------------------------------------------------- run

def _now_infra(r: dict) -> bool:
    """Bản ghi build THẤT BẠI (không mang nhãn INFRA) mà log build đã lưu nay khớp mẫu hạ tầng (vd mẫu "workspace"
    thêm 24/11: maven-clean không xóa được target/ của worktree). Chỉ dùng với --recheck-build-logs."""
    import re
    if r.get("infra_error") or (r.get("passed") or {}).get("build") is not False:
        return False
    m = re.search(r"\[log: ([^\]]+)\]", r.get("message", ""))
    if not m:
        return False
    try:
        log = (config.WORK / m.group(1)).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return harness.infra_reason(log) is not None


def _still_infra(msg: str) -> bool:
    """Bản ghi INFRA cũ còn là lỗi hạ tầng theo bộ phân loại HIỆN TẠI không? Chấm lại từ log build đã lưu nếu có;
    không có log (vd timeout, RM) thì giữ nguyên nhãn."""
    import re
    m = re.search(r"\[log: ([^\]]+)\]", msg)
    if not m:
        return True
    try:
        log = (config.WORK / m.group(1)).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return True
    return harness.infra_reason(log) is not None


def _is_build_timeout(msg: str) -> bool:
    return msg.startswith(f"{harness.INFRA_PREFIX}timeout after")


def _load_done(lines: list[str], by: dict, args) -> tuple[set, int, set, dict]:
    """Trả về:
    done      khóa (iid, arm, rep) không cần chạy nữa
    n_capped  số khóa lỗi API chạm giới hạn thử lại (S1.4)
    tried     khóa đã có ít nhất một bản ghi (cho S2.3: chỉ đếm lần chạy đầu)
    to_real   khóa -> bản ghi INFRA cuối, khi CẢ --max-infra-retries lần thử đều là build quá giờ và bản build
              tham chiếu (P1 / prewarm) xong trong RESTEP_TIMEOUT_REAL_RATIO × giới hạn (S1.2): ghi thành thất bại thật.
              Một lần quá giờ đơn lẻ vẫn là INFRA: phát lại trên full_original, 2 bài guava quá giờ (tham chiếu 179 s,
              236 s) đều build qua ở lần thử sau, tức quá giờ do máy quá tải."""
    done = set()
    tried = set()
    timeouts = collections.Counter()
    last_infra = {}
    to_real = {}
    infra_tries = collections.Counter()
    error_tries = collections.Counter()
    n_error_capped = 0
    for ln in lines:
        r = json.loads(ln)
        key = (r["iid"], r["arm"], r.get("rep", 0))
        tried.add(key)
        if r.get("infra_error") and not _still_infra(r["infra_error"]):
            continue  # chấm lại từ log: không còn là lỗi hạ tầng (vd sửa _BENIGN_LINE) -> chạy lại, không tính lượt
        if r.get("infra_error"):
            infra_tries[key] += 1
            timeouts[key] += _is_build_timeout(r["infra_error"])
            last_infra[key] = r
            if infra_tries[key] >= args.max_infra_retries:
                done.add(key)  # đã thử đủ số lần: giữ là thất bại hạ tầng, báo cáo riêng
                x = by.get(r["iid"])
                if x is not None and timeouts[key] >= args.max_infra_retries and key not in to_real:
                    commit = repo.resolve_before_commit(x) if args.compile_only else None
                    real, ref = stopping.timeout_is_real(r["iid"], x["projectName"], commit, str(x["compileJDK"]),
                                                         args.compile_only)
                    if real:
                        to_real[key] = {**r, "_ref_seconds": ref}
        elif r.get("error"):
            # S1.4: lỗi API (mạng, key...) được chạy lại tối đa --max-error-retries lần; HTTP 400 không thử lại.
            # AuthError không tính lượt: lỗi của cả lượt chạy, không phải của bài này.
            if str(r["error"]).startswith("AuthError"):
                continue
            error_tries[key] += 1
            if stopping.is_permanent_error(r["error"]) or error_tries[key] >= args.max_error_retries:
                if key not in done:
                    n_error_capped += 1
                done.add(key)
        elif getattr(args, "recheck_build_logs", False) and _now_infra(r):
            done.discard(key)  # thất bại build nay xếp là hạ tầng -> chấm lại (LLM lấy từ cache, không tốn phí)
            infra_tries[key] += 1
            print(f"  chấm lại (log build là lỗi hạ tầng): {r['arm']} {r['iid'][:70]}")
        else:
            done.add(key)
            to_real.pop(key, None)  # đã có bản ghi hợp lệ (vd bản ghi thất bại thật đã được ghi ở lượt trước)
    return done, n_error_capped, tried, to_real


def _timeout_real_record(r: dict, n: int) -> dict:
    """Bản ghi thất bại thật thay cho chuỗi n lần build quá giờ (S1.2). Giữ nguyên các trường khác để kiểm lại được."""
    out = {k: v for k, v in r.items() if k not in ("infra_error", "_ref_seconds")}
    passed = dict(out.get("passed") or {})
    passed["build"] = False
    out.update(passed=passed, official=False, aligned_success=False,
               message=(f"timeout_real: {n} lần build quá {config.BUILD_TIMEOUT_S}s; bản tham chiếu "
                        f"{r['_ref_seconds']:.0f}s <= {stopping.TIMEOUT_REAL_RATIO} x giới hạn -> thất bại thật (S1.2)"),
               timeout_real=True)
    return out


def cmd_run(args):
    o = _order(args)
    ids = _ids(args, o)
    by = {bench.iid(x): x for x in bench.load_bench()}
    arm_names = args.arms.split(",")
    run_dir = config.RUNS_DIR / args.name
    run_dir.mkdir(parents=True, exist_ok=True)
    res_file = run_dir / "results.jsonl"
    done, n_error_capped, tried, to_real = _load_done(
        res_file.read_text().splitlines() if res_file.exists() else [], by, args)
    if to_real:
        with res_file.open("a") as fh:
            for r in to_real.values():
                fh.write(json.dumps(_timeout_real_record(r, args.max_infra_retries), default=str) + "\n")
        print(f"S1.2: {len(to_real)} khóa quá giờ ở cả {args.max_infra_retries} lần thử, bản tham chiếu build nhanh: "
              "ghi thành thất bại thật")
    harness.FORMAT_BEFORE_BUILD = bool(getattr(args, "format_before_build", False))
    arms.EXTRACT_ENGINE = bool(getattr(args, "extract_engine", False))
    stop = stopping.StopFlag()
    args.model = models.resolve(args.model)
    spec = models.get(args.model)
    if args.backend != "mock" and (args.max_usd is not None or args.total_usd is not None) \
            and not models.is_priced(args.model) and not args.allow_unpriced:
        sys.exit(f"Model {args.model!r} không có giá trong restep_pilot/models.py nên trần chi phí sẽ không bao giờ "
                 "dừng lượt chạy. Thêm giá (RESTEP_PRICE_<KEY>=vào,ra), hoặc thêm --allow-unpriced nếu chấp nhận.")
    if args.expect_served is None and spec is not None and args.backend != "mock":
        args.expect_served = spec.served_contains or None
    spent_before = stopping.cache_spent_usd(args.since, args.model) if args.total_usd is not None else 0.0
    llm = LLM(model=args.model, backend=args.backend)
    guard = stopping.BudgetGuard(lambda: llm.usage.usd_real(args.model), max_usd=args.max_usd,
                                 total_usd=args.total_usd, spent_before=spent_before, stop=stop)
    llm.guard = guard
    breaker = stopping.InfraBreaker(window=args.infra_window, threshold=args.infra_threshold)
    mguard = stopping.ModelGuard(expect=args.expect_served)
    cfg = arms.RunCfg(level=args.level, inner_level=args.inner_level, k=args.k, budget=args.budget,
                      max_verify=args.max_verify, rep=args.rep, compile_only=args.compile_only,
                      contract=args.contract)
    (run_dir / "config.json").write_text(json.dumps({**vars(args), "ids": ids}, indent=1, default=str))
    per_proj = collections.defaultdict(list)
    for i in ids:
        for a in arm_names:
            if (i, a, args.rep) not in done:
                per_proj[by[i]["projectName"]].append((i, a))
    # Thứ tự: xáo trộn theo seed (mặc định) để phần đã chạy luôn là mẫu ngẫu nhiên nếu phải cắt; roundrobin = cách cũ.
    jobs = stopping.order_jobs(per_proj, args.order, args.order_seed)
    if args.max_usd is not None:
        print(f"Giới hạn chi phí lượt này: ${args.max_usd}")
    if args.total_usd is not None:
        print(f"Trần cộng dồn: ${args.total_usd} từ T0={args.since:.0f}; đã tiêu ${spent_before:.3f}")
    if n_error_capped:
        print(f"S1.4: {n_error_capped} bản ghi lỗi API đã thử đủ lần (hoặc HTTP 400), không chạy lại")
    print(f"{len(ids)} instance × {arm_names} -> {len(jobs)} việc mới (đã có {len(done)}), thứ tự {args.order}. "
          f"Ghi {res_file}")
    reason0 = guard()
    if reason0:
        print(f"DỪNG trước khi bắt đầu: {reason0}")
        stop.set(reason0)
        jobs = []
    lock = threading.Lock()

    def work(i, a):
        if stop.reason:
            return None  # đã quyết định dừng: không bắt đầu việc mới
        x = by[i]
        try:
            r = arms.ARMS[a](x, llm, cfg)
        except stopping.StopRequested:
            return None  # dừng giữa chừng (trần chi phí / bộ ngắt): không ghi, việc này chạy lại ở lượt sau
        except Exception as e:  # một instance lỗi không làm hỏng cả lượt
            r = arms._rec(x, a, error=f"{type(e).__name__}: {e}")
        r["rep"] = args.rep
        with lock:
            with res_file.open("a") as fh:
                fh.write(json.dumps(r, default=str) + "\n")
        return r

    n_done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(work, i, a): (i, a) for i, a in jobs}
        for k, fu in enumerate(as_completed(futs), 1):
            r = fu.result()
            if r is None:
                continue
            n_done += 1
            st = r.get("error") or r.get("skipped") or (f"INFRA {r['infra_error'][:80]}" if r.get("infra_error")
                                                         else f"lvl={r.get('level_reached') or '-'} "
                                                              f"off={r.get('official')} al={r.get('aligned')}")
            print(f"[{k}/{len(jobs)}] {r['arm']:4s} {r['type']:24s} {st}  "
                  f"${llm.usage.usd_real(args.model):.3f}", flush=True)
            reason = None
            if str(r.get("error", "")).startswith("AuthError"):
                reason = ("AuthError: key OpenRouter bị từ chối / hết credit. Sửa OPENROUTER_API_KEY trong .env rồi "
                          "chạy lại cùng lệnh")
            first = (r["iid"], r["arm"], args.rep) not in tried  # S2.3 chỉ đếm lần chạy đầu của mỗi khóa
            reason = reason or (breaker.add(bool(r.get("infra_error"))) if first and not r.get("skipped") else None)
            reason = reason or mguard.check(set(llm.usage.served_models)) or guard()
            if reason and stop.set(reason):
                print(f"DỪNG: {reason}. Các việc chưa bắt đầu bị hủy; việc đang chạy dừng ở lời gọi LLM kế tiếp.",
                      flush=True)
                for f2 in futs:
                    f2.cancel()
    usage = llm.usage.as_dict(args.model)
    usage.update(stop_reason=stop.reason, records_written=n_done,
                 spent_since_t0=round(guard.total(), 4) if args.total_usd is not None else None)
    (run_dir / f"usage_rep{args.rep}.json").write_text(json.dumps(usage, indent=1))
    print("Usage:", usage)
    if stop.reason:
        sys.exit(3)


# --------------------------------------------------------------------------- report

def _official(r: dict):
    """official chuẩn hóa: bản ghi cũ ghi official=None khi trượt trước build (parse/struct/RM). Đó là THẤT BẠI,
    không phải "chưa biết" (xem harness.Verdict.official); để None sẽ loại khỏi mẫu số và thổi phồng tỷ lệ."""
    o = r.get("official")
    if o is not None:
        return o
    passed = r.get("passed") or {}
    if any(passed.get(lv) is False for lv in ("parse", "struct", "rm")) or r.get("level_reached") in ("", "parse", "struct"):
        return False
    return None


def _outcome(r: dict, metric: str):
    if r.get("error") or r.get("skipped") or r.get("infra_error"):
        return None
    if metric == "official":
        return _official(r)
    if metric == "rm":
        return bool(r.get("passed", {}).get("rm"))
    if metric == "struct":
        return bool(r.get("passed", {}).get("struct"))
    if metric == "aligned_success":
        o = _official(r)
        return None if o is None else (bool(o) and bool(r.get("aligned")))
    if metric == "rm_aligned":
        return bool(r.get("passed", {}).get("rm")) and bool(r.get("aligned"))
    raise ValueError(metric)


def cmd_report(args):
    run_dir = config.RUNS_DIR / args.name
    rows = [json.loads(ln) for ln in (run_dir / "results.jsonl").read_text().splitlines()]
    last = {}
    for r in rows:  # bản ghi mới nhất cho mỗi (iid, arm, rep); bản ghi hợp lệ thắng bản ghi lỗi hạ tầng
        k = (r["iid"], r["arm"], r.get("rep", 0))
        if k in last and r.get("infra_error") and not last[k].get("infra_error"):
            continue
        last[k] = r
    n_infra = collections.Counter(r["arm"] for r in last.values() if r.get("infra_error"))
    if n_infra:
        print(f"Loại khỏi so sánh vì lỗi hạ tầng sau {args.max_infra_retries} lần thử: {dict(n_infra)}")
    rows = [r for r in last.values() if r.get("rep", 0) == args.rep]
    o = _order(args)
    stratum_of = {i: k for k, lst in o["order"].items() for i in lst}
    res = collections.defaultdict(dict)
    for r in rows:
        res[r["arm"]][r["iid"]] = r
    pub = bench.load_published(args.baseline)
    by = {bench.iid(x): x for x in bench.load_bench()}

    def get(arm, i):
        if arm == "Apub":
            p = pub.get(i)
            if not p or p["success"] is None:
                return None
            if args.metric in ("official",):
                return bool(p["success"])
            if args.metric == "rm":
                return bool(p["rm"])
            f, _ = harness.parse_output(by[i]["type"], p["code"] or "")
            al = metrics.alignment(by[i], f).get("aligned")
            if args.metric == "aligned_success":
                return bool(p["success"]) and bool(al)
            if args.metric == "rm_aligned":
                return bool(p["rm"]) and bool(al)
            return None
        r = res.get(arm, {}).get(i)
        return _outcome(r, args.metric) if r else None

    print(f"== Run {args.name}, metric = {args.metric}, rep {args.rep}")
    all_arms = sorted(res) + ["Apub"]
    # bảng tổng theo nhánh và theo loại
    types = sorted({by[i]["type"] for a in res for i in res[a]})
    print(f"\n{'arm':6s} " + " ".join(f"{t[:14]:>16s}" for t in types) + f" {'ALL':>14s}")
    for a in all_arms:
        cells = []
        tot_k = tot_n = 0
        for t in types:
            vals = [get(a, i) for i in by if by[i]["type"] == t and any(i in res[b] for b in res)]
            vals = [v for v in vals if v is not None]
            k, n = sum(vals), len(vals)
            tot_k += k
            tot_n += n
            cells.append(f"{k:>4d}/{n:<4d}({(k / n if n else 0):.2f})")
        lo, hi = stats.wilson(tot_k, tot_n)
        print(f"{a:6s} " + " ".join(f"{c:>16s}" for c in cells) + f" {tot_k:>4d}/{tot_n:<4d}[{lo:.2f},{hi:.2f}]")

    # Move tách theo dạng: cùng file (kiểu lồng/bao ngoài) và khác file. Không bao giờ gộp khi kết luận.
    mv = [i for i in by if by[i]["type"] in config.MOVE_TYPES and any(i in res[b] for b in res)]
    if mv:
        print(f"\n{'arm':6s} {'Move cùng file':>18s} {'Move khác file':>18s}")
        for a in all_arms:
            cells = []
            for same in (True, False):
                vals = [get(a, i) for i in mv if (by[i]["filePathBefore"] == by[i]["filePathAfter"]) == same]
                vals = [v for v in vals if v is not None]
                cells.append(f"{sum(vals):>4d}/{len(vals):<4d}")
            print(f"{a:6s} " + " ".join(f"{c:>18s}" for c in cells))

    # so sánh ghép cặp
    print("\n== Ghép cặp (chỉ instance có cả hai nhánh)")
    pvals = {}
    pairs_out = {}
    for comp in args.compare.split(","):
        base, new = comp.split(">") if ">" in comp else comp.split(":")
        pr = stats.Paired()
        prow = []
        for i in set(res.get(new, {})) | set(res.get(base, {})):
            b, n = get(base, i), get(new, i)
            if b is None or n is None:
                continue
            pr.add(b, n)
            prow.append({"stratum": stratum_of.get(i, "?"), "base": b, "new": n})
        s = pr.summary()
        pvals[comp] = s["p_mcnemar"]
        pairs_out[comp] = (pr, prow)
        print(f"{new:>5s} vs {base:<5s} n={s['n']:4d}  base={s['base']:4d} new={s['new']:4d}  "
              f"+{s['b(new+)']}/-{s['c(new-)']}  Δ={s['delta']:+.3f}  p={s['p_mcnemar']:.4f}  "
              f"P(Δ>0)={s['P(delta>0)']:.3f}")
    if len(pvals) > 1:
        print("Holm:", {k: round(v, 4) for k, v in stats.holm(pvals).items()})

    # dự phóng Full + quyết định tuần tự cho so sánh đầu tiên
    comp = args.compare.split(",")[0]
    pr, prow = pairs_out[comp]
    if prow:
        proj = stats.stratified_projection(prow, o["full_counts"])
        lo, hi = proj["delta_ci95"]
        print(f"\n== Dự phóng lên Full ({comp}), N phủ = {proj['N_covered']}")
        print(f"base ≈ {proj['base_proj']:.0f}, new ≈ {proj['new_proj']:.0f}, Δ ≈ {proj['delta_proj']:+.0f} "
              f"[{lo:+.0f}, {hi:+.0f}] instance; P(Δ>0) = {proj['P(delta>0)']:.3f}")
        if proj["uncovered_strata"]:
            print("Tầng chưa có mẫu (không dự phóng):", proj["uncovered_strata"])
        sd = stats.sequential_decision(pr.only_new, pr.only_base, n_looks_planned=args.looks, look=args.look,
                                       min_effect=args.min_effect, n=pr.n)
        print(f"\n== Quyết định tuần tự (lần nhìn {args.look}/{args.looks}, Δ tối thiểu có ý nghĩa {args.min_effect}): "
              f"{sd['verdict']}  (p={sd['p']:.4f}, ngưỡng α_k={sd['alpha_k']:.4f}, "
              f"P(Δ đủ lớn)={sd['P(meaningful)']:.3f})")
        disc = (pr.only_new + pr.only_base) / pr.n if pr.n else 0
        if disc > 0 and pr.n:
            d_obs = abs(pr.only_new - pr.only_base) / pr.n
            print(f"Tỷ lệ bất đồng quan sát {disc:.2f}; để thấy Δ={max(d_obs, 0.05):.2f} cần ≈ "
                  f"{stats.required_n(max(d_obs, 0.05), max(disc, max(d_obs, 0.05) + 0.01))} cặp.")

    # phân rã hoán đổi nếu đủ nhánh
    have = set(res)
    if {"A", "B"} <= have or {"C", "D"} <= have:
        print("\n== Quy kết hoán đổi (cùng tập instance có đủ nhánh)")
        armset = [a for a in ("A", "B", "C", "D", "Z") if a in have]
        common = set.intersection(*[set(i for i, r in res[a].items() if _outcome(r, args.metric) is not None)
                                    for a in armset])
        S = {a: sum(_outcome(res[a][i], args.metric) for i in common) / len(common) if common else 0 for a in armset}
        print(f"n={len(common)}  " + "  ".join(f"S({a})={S[a]:.3f}" for a in armset))
        if not common:
            print("  (chưa có instance nào đủ mọi nhánh, bỏ qua phân rã)")
            lab = []
        lab = [("1−S(B): lỗi thực thi thuần của LLM", "B", None, 1),
               ("S(C)−S(A): lợi ích engine", "C", "A", 0), ("S(B)−S(A): lợi ích quyết định hoàn hảo", "B", "A", 0),
               ("S(D)−S(C): chi phí quyết định của LLM", "D", "C", 0), ("1−S(D): trần engine + nhiễu oracle", "D", None, 1),
               ("S(C)−S(Z): giá trị LLM so với heuristic", "C", "Z", 0)]
        for name, a, b, one in (lab if common else []):
            if a in S and (b is None or b in S):
                val = (1 - S[a]) if one else S[a] - S[b]
                print(f"  {name:45s} {val:+.3f}")

    # đường đi của C, lý do engine
    if "C" in res:
        routes = collections.Counter(r.get("route") for r in res["C"].values() if not r.get("skipped"))
        gif = [r.get("gold_in_feasible") for r in res["C"].values() if r.get("gold_in_feasible") is not None]
        print(f"\nC: route {dict(routes)}; lớp developer nằm trong tập ứng viên khả thi: "
              f"{sum(gif)}/{len(gif)}")
    for a in ("D", "Z"):
        if a in res:
            rs = collections.Counter(r.get("engine_reason", "ok") for r in res[a].values() if not r.get("skipped"))
            print(f"{a}: precondition {dict(rs)}")
    # chi phí
    for f in sorted(run_dir.glob("usage_rep*.json")):
        print(f"\nUsage {f.name}: {f.read_text()}")
    calls = collections.defaultdict(list)
    for r in rows:
        if r.get("llm_calls") is not None:
            calls[r["arm"]].append(r["llm_calls"])
    print("LLM calls/instance: " + ", ".join(f"{a}={sum(v) / len(v):.2f}" for a, v in sorted(calls.items())))


# --------------------------------------------------------------------------- P1: commit thật của developer

def _p1_one(x: dict, repeats: int) -> dict:
    import time as _t
    t0 = _t.time()
    rec = {"iid": bench.iid(x), "type": x["type"], "project": x["projectName"],
           "same_file": x["filePathBefore"] == x["filePathAfter"]}
    c = repo.resolve_before_commit(x)
    if not c:
        return {**rec, "skipped": "before commit unresolved"}
    rp = repo.ensure_clone(x["projectName"])
    parent = repo._git(rp, "rev-parse", f"{x['commitId']}~1", check=False).stdout.strip()
    after = repo._git(rp, "rev-parse", x["commitId"]).stdout.strip() if parent == c else None
    if not after:  # file nguồn ở commitId đã khớp trạng thái trước: không biết commit sau
        return {**rec, "before": c, "skipped": "after commit unknown (commitId is the before state)"}
    rec.update(before=c, after=after)
    # 1) RefactoringMiner trên thay đổi thật của developer (cùng lệnh -scr/-spr như harness)
    o_after = repo.read_at(x["projectName"], after, x["filePathBefore"])
    import tempfile as _tf
    from pathlib import Path as _P
    with repo.workspace(x["projectName"], c) as d, _tf.TemporaryDirectory(prefix="restep_p1_") as td:
        T = _P(td)
        if o_after is None:
            rec["rm_ok"], rec["rm_msg"] = None, "origin file deleted in after commit"
        elif rec["same_file"] or x["type"] in ("Extract Method", "Inline Method"):
            (T / "b.txt").write_text(x["sourceCodeBeforeForWhole"], encoding="utf-8")
            (T / "a.txt").write_text(o_after, encoding="utf-8")
            ok, msg, _ = harness.run_rm(["-scr", str(d / x["filePathBefore"]), str(T / "b.txt"), str(T / "a.txt"),
                                         x["type"]])
            rec["rm_ok"], rec["rm_msg"] = ok, msg[:300]
        else:
            t_after = repo.read_at(x["projectName"], after, x["filePathAfter"])
            if not (d / x["filePathAfter"]).exists():
                rec["rm_ok"], rec["rm_msg"] = None, "target file is new in after commit"
            elif t_after is None:
                rec["rm_ok"], rec["rm_msg"] = None, "target file missing in after commit"
            else:
                (T / "oa.txt").write_text(o_after, encoding="utf-8")
                (T / "ta.txt").write_text(t_after, encoding="utf-8")
                ok, msg, _ = harness.run_rm(["-spr", str(d / x["filePathBefore"]), str(T / "oa.txt"),
                                             str(d / x["filePathAfter"]), str(T / "ta.txt"), x["type"]])
                rec["rm_ok"], rec["rm_msg"] = ok, msg[:300]
    # 2) build + test của benchmark ở commit sau refactoring, lặp lại `repeats` lần
    builds = []
    for _ in range(repeats):
        with repo.workspace(x["projectName"], after) as d:
            ok, msg, dt = harness.run_build(x, d, {})
        builds.append({"ok": ok, "infra": msg.startswith(harness.INFRA_PREFIX), "sec": round(dt), "msg": msg[:300]})
    real = [b["ok"] for b in builds if not b["infra"]]
    rec.update(builds=builds, build_pass=sum(real), build_n=len(real),
               flaky=len(set(real)) > 1, all_infra=not real, seconds=round(_t.time() - t0))
    rec["dev_official"] = (bool(rec.get("rm_ok")) and bool(real) and all(real)) if real else None
    return rec


def cmd_p1(args):
    o = _order(args)
    ids = _ids(args, o)
    by = {bench.iid(x): x for x in bench.load_bench()}
    out_dir = config.WORK / args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    f = out_dir / "results.jsonl"
    done = set()
    tries = collections.Counter()
    if f.exists():
        for ln in f.read_text().splitlines():
            r = json.loads(ln)
            if not r.get("all_infra") and not r.get("error"):
                done.add(r["iid"])
            else:  # S1.4: bài mà mọi lần build là INFRA hoặc có lỗi được thử lại tối đa --max-retries lần
                tries[r["iid"]] += 1
                if tries[r["iid"]] >= args.max_retries:
                    done.add(r["iid"])
    if tries:
        print(f"P1: {sum(1 for i, n in tries.items() if n >= args.max_retries and i in done)} bài đã thử đủ "
              f"{args.max_retries} lần, không chạy lại")
    # Pilot trước (cần để diễn giải Cổng 2), rồi xen kẽ giữa các project
    pilot = set()
    pf = config.WORK / "pilot_order_v2.json"
    if pf.exists():
        pilot = set(sampling.take(sampling.load(pf), 37))
    per_proj = collections.defaultdict(list)
    for i in sorted(ids, key=lambda i: i not in pilot):
        if i not in done:
            per_proj[by[i]["projectName"]].append(i)
    qs = sorted(per_proj.values(), key=len, reverse=True)
    rr = [q[k] for k in range(max(map(len, qs), default=0)) for q in qs if k < len(q)]
    todo = [i for i in rr if i in pilot] + [i for i in rr if i not in pilot]
    print(f"P1: {len(ids)} instance, {len(todo)} cần chạy, {args.repeats} lần build mỗi instance -> {f}", flush=True)
    lock = threading.Lock()

    def work(i):
        try:
            r = _p1_one(by[i], args.repeats)
        except Exception as e:
            r = {"iid": i, "error": f"{type(e).__name__}: {e}"}
        with lock, f.open("a") as fh:
            fh.write(json.dumps(r) + "\n")
        return r

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        for k, r in enumerate(ex.map(work, todo), 1):
            print(f"[{k}/{len(todo)}] {r['iid'][:60]:60s} rm={r.get('rm_ok')} build={r.get('build_pass')}/"
                  f"{r.get('build_n')} {r.get('skipped') or r.get('error') or ''}", flush=True)
    rows = {}
    for ln in f.read_text().splitlines():
        r = json.loads(ln)
        rows[r["iid"]] = r
    rows = [r for r in rows.values() if r["iid"] in set(ids)]
    agg = collections.defaultdict(collections.Counter)
    for r in rows:
        key = (r.get("type"), "cùng file" if r.get("same_file") else "khác file")
        a = agg[key]
        a["n"] += 1
        if r.get("skipped") or r.get("error"):
            a["skip"] += 1
            continue
        a["rm_ok"] += bool(r.get("rm_ok"))
        a["rm_na"] += r.get("rm_ok") is None
        a["build_all_pass"] += r["build_n"] > 0 and r["build_pass"] == r["build_n"]
        a["flaky"] += bool(r.get("flaky"))
        a["dev_official"] += bool(r.get("dev_official"))
    print(f"\n{'loại':26s} {'dạng':10s} {'n':>4s} {'bỏ':>4s} {'RM+':>5s} {'RM?':>4s} {'build✓':>7s} "
          f"{'flaky':>6s} {'dev qua cổng':>12s}")
    for (t, sf), a in sorted(agg.items()):
        print(f"{t:26s} {sf:10s} {a['n']:4d} {a['skip']:4d} {a['rm_ok']:5d} {a['rm_na']:4d} {a['build_all_pass']:7d} "
              f"{a['flaky']:6d} {a['dev_official']:12d}")
    print("\nMọi chỗ 'dev qua cổng' < n − bỏ là phát hiện về nhiễu/oracle của benchmark (C0). Instance flaky phải "
          "được loại hoặc báo cáo riêng cho MỌI nhánh như nhau.")


# --------------------------------------------------------------------------- compare-runs

def _latest(run: str) -> dict:
    out = {}
    for ln in (config.RUNS_DIR / run / "results.jsonl").read_text().splitlines():
        r = json.loads(ln)
        k = (r["iid"], r["arm"], r.get("rep", 0))
        if k in out and (r.get("infra_error") or r.get("error")) and not (out[k].get("infra_error") or out[k].get("error")):
            continue
        out[k] = r
    return out


def cmd_compare_runs(args):
    a, b = _latest(args.a), _latest(args.b)
    common_k = sorted(set(a) & set(b))
    same = diff = 0
    for k in common_k:
        ra, rb = a[k], b[k]
        if any(r.get("infra_error") or r.get("error") or r.get("skipped") for r in (ra, rb)):
            continue
        sa = (ra.get("passed"), _official(ra), ra.get("aligned"))
        sb = (rb.get("passed"), _official(rb), rb.get("aligned"))
        if sa == sb:
            same += 1
        else:
            diff += 1
            print(f"KHÁC {k[1]:5s} {k[0][:70]}\n   {args.a}: {sa} {ra.get('message', '')[:120]!r}\n"
                  f"   {args.b}: {sb} {rb.get('message', '')[:120]!r}")
    print(f"\n{args.a} vs {args.b}: {len(common_k)} cặp chung; khớp {same}, khác {diff} "
          f"(bỏ qua cặp có lỗi hạ tầng/skip). Yêu cầu: khác = 0.")
    if diff:
        print("CỔNG 0 KHÔNG ĐẠT: tuần tự khác song song.")
        sys.exit(1)



# --------------------------------------------------------------------------- gate-check (Cổng 3, Cổng 4)

def cmd_gate_check(args):
    """Cổng 3: mỗi nhánh bị loại (INFRA / lỗi API) <= --max-excluded; mỗi cặp so sánh chênh tỷ lệ bị loại
    <= --max-gap. Cổng 4: điều kiện H1 theo mục 1 (Δ > 0 và p sau Holm < --alpha trên --compare).
    Chỉ đọc results.jsonl, không cần dữ liệu benchmark. Mã thoát 1 nếu Cổng 3 không đạt."""
    rows = []
    for name in args.name.split(","):
        rows += [json.loads(ln) for ln in (config.RUNS_DIR / name / "results.jsonl").read_text().splitlines()]
    last = stopping.latest(rows)
    ok = True
    print(f"== Cổng 3: {args.name}, rep {args.rep}")
    print(f"{'arm':6s} {'bị loại':>10s} {'tỷ lệ':>7s}")
    for a, (e, n) in sorted(stopping.exclusion_table(last, args.rep).items()):
        bad = n and e / n > args.max_excluded
        ok &= not bad
        print(f"{a:6s} {e:>4d}/{n:<5d} {(e / n if n else 0):7.2%}{'  > ngưỡng' if bad else ''}")
    comps = [c for c in args.compare.split(",") if c]
    print(f"\n{'cặp':12s} {'n':>5s} {'loại base':>10s} {'loại new':>9s} {'chênh':>7s}")
    for comp in comps:
        base, new = comp.split(">")
        gap, eb, en, n = stopping.pair_exclusion_gap(last, base, new, args.rep)
        bad = gap > args.max_gap
        ok &= not bad
        print(f"{comp:12s} {n:5d} {eb:10d} {en:9d} {gap:7.2%}{'  > ngưỡng' if bad else ''}")
    print(f"Cổng 3: {'ĐẠT' if ok else 'KHÔNG ĐẠT'} (ngưỡng loại {args.max_excluded:.0%}, chênh {args.max_gap:.0%})")

    res = collections.defaultdict(dict)
    for (iid, arm, rp), r in last.items():
        if rp == args.rep:
            res[arm][iid] = r
    pvals, summ = {}, {}
    for comp in comps:
        base, new = comp.split(">")
        pr = stats.Paired()
        for i in set(res.get(base, {})) & set(res.get(new, {})):
            b, n_ = _outcome(res[base][i], args.metric), _outcome(res[new][i], args.metric)
            if b is not None and n_ is not None:
                pr.add(b, n_)
        summ[comp] = pr.summary()
        pvals[comp] = summ[comp]["p_mcnemar"]
    if args.h1 and args.h1 in summ:
        adj = stats.holm(pvals)
        s = summ[args.h1]
        go = s["delta"] > 0 and adj[args.h1] < args.alpha
        print(f"\n== Cổng 4 (H1 = {args.h1}, metric {args.metric}, Holm trên {len(comps)} so sánh)")
        print(f"n={s['n']} base={s['base']} new={s['new']} +{s['b(new+)']}/-{s['c(new-)']} "
              f"Δ={s['delta']:+.3f} p={s['p_mcnemar']:.2e} p_Holm={adj[args.h1]:.2e}")
        print(f"H1 {'không bị bác bỏ -> Cổng 4 được chạy' if go else 'bị bác bỏ -> bỏ Cổng 4'}")
    if not ok:
        sys.exit(1)

# --------------------------------------------------------------------------- main

def cmd_models(args):
    print(f"{'khóa':28s} {'id gửi lên':34s} {'USD/1M (vào, ra)':18s} endpoint")
    for s in models.all_specs():
        ep = s.base_url or "OpenRouter"
        pr = "miễn phí (cục bộ)" if s.free else f"{s.price[0]:g}, {s.price[1]:g}"
        mark = " [suy luận]" if s.reasoning else ""
        print(f"{s.key:28s} {s.route:34s} {pr:18s} {ep}{mark}")
        if s.note:
            print(f"{'':28s} {s.note}")
    print("\nKB7 chạy:", ", ".join(models.KB7_MODELS), "| mốc so:", models.BASELINE_MODEL)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="restep_pilot")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, n_default=5):
        p.add_argument("--n", type=int, default=n_default, help="số instance mỗi tầng (tiền tố lồng nhau)")
        p.add_argument("--types", default=None, help="lọc loại, phân tách bằng dấu phẩy")
        p.add_argument("--ids-file", default=None)
        p.add_argument("--baseline", default="simple_gpt-4o-mini", choices=list(bench.PUBLISHED))
        p.add_argument("--contract", default="original", choices=list(harness.CONTRACTS),
                       help="original: giao ước prompt + harness gốc; extended: cho phép đích là kiểu lồng/cùng file")

    p = sub.add_parser("sample")
    common(p)
    p.add_argument("--seed", type=int, default=20261113)
    p.set_defaults(fn=cmd_sample)

    p = sub.add_parser("calibrate")
    common(p)
    p.set_defaults(fn=cmd_calibrate)

    p = sub.add_parser("audit-harness")
    common(p)
    p.add_argument("--level", default="rm", choices=["struct", "rm"])
    p.add_argument("--min-agree", type=float, default=0.95, help="Cổng 0: tỷ lệ khớp RM tối thiểu")
    p.set_defaults(fn=cmd_audit)

    p = sub.add_parser("ranker")
    common(p, 20)
    p.set_defaults(fn=cmd_ranker)

    p = sub.add_parser("run")
    common(p)
    p.add_argument("--name", required=True)
    p.add_argument("--arms", default="A,B,C,Z,D", help="trong: " + ",".join(arms.ARMS))
    p.add_argument("--level", default="rm", choices=list(harness.LEVELS))
    p.add_argument("--inner-level", default="rm", choices=list(harness.LEVELS))
    p.add_argument("--compile-only", action="store_true", help="L3 chỉ compile, không chạy test")
    p.add_argument("--k", type=int, default=5)
    p.add_argument("--budget", type=int, default=3, help="B: tối đa lời gọi LLM mỗi instance (C, CFL, BoN)")
    p.add_argument("--max-verify", type=int, default=3,
                   help="V: tối đa lần gọi bộ kiểm tra trong vòng mỗi instance (C, Z, CFL, BoN)")
    p.add_argument("--max-infra-retries", type=int, default=3)
    p.add_argument("--format-before-build", action="store_true",
                   help="chạy formatter của dự án (spotless) trước build cho mọi nhánh")
    p.add_argument("--extract-engine", action="store_true",
                   help="v5: bật engine Extract (mặc định tắt để chạy lại các run cũ không trộn hai hành vi)")
    p.add_argument("--recheck-build-logs", action="store_true",
                   help="chạy lại bản ghi build thất bại mà log nay khớp mẫu lỗi hạ tầng (sửa nhiễu build)")
    p.add_argument("--rep", type=int, default=0)
    p.add_argument("--model", default=config.DEFAULT_MODEL,
                   help="khóa hoặc bí danh trong restep_pilot/models.py (xem lệnh `models`), vd gpt-4o, o3-mini")
    p.add_argument("--allow-unpriced", action="store_true",
                   help="cho chạy model không có giá dù có --max-usd/--total-usd (trần chi phí khi đó vô hiệu)")
    p.add_argument("--backend", default=config.DEFAULT_BACKEND, choices=["openrouter", "mock"])
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--max-usd", type=float, default=None, help="trần chi phí thật của riêng lượt này (S2.2)")
    p.add_argument("--total-usd", type=float, default=None,
                   help="trần chi phí cộng dồn từ --since, đọc từ llm_cache, dùng chung với các script (S2.1)")
    p.add_argument("--since", type=float, default=float(os.getenv("RESTEP_T0", "0")),
                   help="T0 (epoch giây) cho --total-usd; mặc định biến RESTEP_T0")
    p.add_argument("--max-error-retries", type=int, default=3, help="S1.4: số lần thử lại bản ghi lỗi API")
    p.add_argument("--infra-window", type=int, default=200, help="S2.3: số bản ghi gần nhất để tính tỷ lệ INFRA")
    p.add_argument("--infra-threshold", type=float, default=0.20,
                   help="S2.3: dừng khi tỷ lệ INFRA (lần chạy đầu) trong cửa sổ vượt ngưỡng này (1 = tắt)")
    p.add_argument("--expect-served", default=None,
                   help="S2.4: chuỗi phải có trong tên model API trả về; luôn dừng nếu tên đổi giữa lượt")
    p.add_argument("--order", default="shuffle", choices=["shuffle", "roundrobin"])
    p.add_argument("--order-seed", type=int, default=20261113)
    p.set_defaults(fn=cmd_run)

    p = sub.add_parser("models", help="liệt kê model trong bảng (KB7): id gửi lên, giá, endpoint")
    p.set_defaults(fn=cmd_models)

    p = sub.add_parser("report")
    common(p)
    p.add_argument("--name", required=True)
    p.add_argument("--rep", type=int, default=0)
    p.add_argument("--metric", default="rm",
                   choices=["official", "rm", "struct", "aligned_success", "rm_aligned"])
    p.add_argument("--compare", default="Apub>C,A>C,A>B,Z>C",
                   help="danh sách base>new; 'Apub' = baseline đã công bố")
    p.add_argument("--look", type=int, default=1)
    p.add_argument("--looks", type=int, default=4)
    p.add_argument("--min-effect", type=float, default=0.05)
    p.add_argument("--max-infra-retries", type=int, default=3)
    p.set_defaults(fn=cmd_report)

    p = sub.add_parser("p1", help="chấm commit thật của developer (RM + build/test lặp lại để tìm test chập chờn)")
    common(p)
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--out", default="p1")
    p.add_argument("--max-retries", type=int, default=3, help="S1.4: số lần thử bài all_infra / lỗi")
    p.set_defaults(fn=cmd_p1)

    p = sub.add_parser("compare-runs", help="hai lượt chạy (vd tuần tự vs song song) có cho cùng kết quả không")
    p.add_argument("--a", required=True)
    p.add_argument("--b", required=True)
    p.set_defaults(fn=cmd_compare_runs)

    p = sub.add_parser("gate-check", help="Cổng 3 (tỷ lệ bị loại theo nhánh/cặp) và điều kiện Cổng 4 (H1)")
    p.add_argument("--name", required=True, help="một hoặc nhiều lượt, phân tách bằng dấu phẩy; lượt sau ghi đè")
    p.add_argument("--rep", type=int, default=0)
    p.add_argument("--compare", default="Acand>C,A>Acand,A>B,CFL>C,Z>C", help="H1..H5 theo mục 1, base>new")
    p.add_argument("--h1", default="Acand>C")
    p.add_argument("--metric", default="official",
                   choices=["official", "rm", "struct", "aligned_success", "rm_aligned"])
    p.add_argument("--alpha", type=float, default=0.05)
    p.add_argument("--max-excluded", type=float, default=0.05)
    p.add_argument("--max-gap", type=float, default=0.02)
    p.set_defaults(fn=cmd_gate_check)

    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main(sys.argv[1:])
