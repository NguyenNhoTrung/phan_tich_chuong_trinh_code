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
from . import repo
from . import sampling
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


def cmd_run(args):
    o = _order(args)
    ids = _ids(args, o)
    by = {bench.iid(x): x for x in bench.load_bench()}
    arm_names = args.arms.split(",")
    run_dir = config.RUNS_DIR / args.name
    run_dir.mkdir(parents=True, exist_ok=True)
    res_file = run_dir / "results.jsonl"
    done = set()
    infra_tries = collections.Counter()
    if res_file.exists():
        for ln in res_file.read_text().splitlines():
            r = json.loads(ln)
            key = (r["iid"], r["arm"], r.get("rep", 0))
            if r.get("infra_error") and not _still_infra(r["infra_error"]):
                continue  # chấm lại từ log: không còn là lỗi hạ tầng (vd sửa _BENIGN_LINE) -> chạy lại, không tính lượt
            if r.get("infra_error"):
                infra_tries[key] += 1
                if infra_tries[key] >= args.max_infra_retries:
                    done.add(key)  # đã thử đủ số lần: giữ là thất bại hạ tầng, báo cáo riêng
            elif getattr(args, "recheck_build_logs", False) and _now_infra(r):
                done.discard(key)  # thất bại build nay xếp là hạ tầng -> chấm lại (LLM lấy từ cache, không tốn phí)
                infra_tries[key] += 1
                print(f"  chấm lại (log build là lỗi hạ tầng): {r['arm']} {r['iid'][:70]}")
            elif not r.get("error"):  # bản ghi lỗi (key sai, mạng...) sẽ được chạy lại
                done.add(key)
    harness.FORMAT_BEFORE_BUILD = bool(getattr(args, "format_before_build", False))
    arms.EXTRACT_ENGINE = bool(getattr(args, "extract_engine", False))
    llm = LLM(model=args.model, backend=args.backend)
    cfg = arms.RunCfg(level=args.level, inner_level=args.inner_level, k=args.k, budget=args.budget,
                      max_verify=args.max_verify, rep=args.rep, compile_only=args.compile_only,
                      contract=args.contract)
    (run_dir / "config.json").write_text(json.dumps({**vars(args), "ids": ids}, indent=1, default=str))
    # Xen kẽ giữa các project (round-robin) để mọi project cùng có việc; xếp theo project sẽ dồn mọi luồng vào
    # vài project và chờ slot worktree.
    per_proj = collections.defaultdict(list)
    for i in ids:
        for a in arm_names:
            if (i, a, args.rep) not in done:
                per_proj[by[i]["projectName"]].append((i, a))
    queues = sorted(per_proj.values(), key=len, reverse=True)
    jobs = [q[k] for k in range(max(map(len, queues), default=0)) for q in queues if k < len(q)]
    if args.max_usd is not None:
        print(f"Giới hạn chi phí: ${args.max_usd}")
    print(f"{len(ids)} instance × {arm_names} -> {len(jobs)} việc mới (đã có {len(done)}). Ghi {res_file}")
    lock = threading.Lock()

    def work(i, a):
        x = by[i]
        try:
            r = arms.ARMS[a](x, llm, cfg)
        except Exception as e:  # một instance lỗi không làm hỏng cả lượt
            r = arms._rec(x, a, error=f"{type(e).__name__}: {e}")
        r["rep"] = args.rep
        with lock:
            with res_file.open("a") as fh:
                fh.write(json.dumps(r, default=str) + "\n")
        return r

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(work, i, a): (i, a) for i, a in jobs}
        for k, fu in enumerate(as_completed(futs), 1):
            r = fu.result()
            st = r.get("error") or r.get("skipped") or (f"INFRA {r['infra_error'][:80]}" if r.get("infra_error")
                                                         else f"lvl={r.get('level_reached') or '-'} "
                                                              f"off={r.get('official')} al={r.get('aligned')}")
            print(f"[{k}/{len(jobs)}] {r['arm']:4s} {r['type']:24s} {st}  "
                  f"${llm.usage.usd_real(args.model):.3f}", flush=True)
            if str(r.get("error", "")).startswith("AuthError"):
                print("Key OpenRouter bị từ chối / hết credit, dừng. Sửa OPENROUTER_API_KEY trong .env rồi chạy lại cùng lệnh.")
                for f2 in futs:
                    f2.cancel()
                break
            if args.max_usd is not None and llm.usage.usd_real(args.model) > args.max_usd:
                print("Vượt giới hạn chi phí, dừng.")
                for f2 in futs:
                    f2.cancel()
                break
    (run_dir / f"usage_rep{args.rep}.json").write_text(json.dumps(llm.usage.as_dict(args.model), indent=1))
    print("Usage:", llm.usage.as_dict(args.model))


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
    if f.exists():
        for ln in f.read_text().splitlines():
            r = json.loads(ln)
            if not r.get("all_infra") and not r.get("error"):
                done.add(r["iid"])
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


# --------------------------------------------------------------------------- main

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
    p.add_argument("--model", default=config.DEFAULT_MODEL)
    p.add_argument("--backend", default=config.DEFAULT_BACKEND, choices=["openrouter", "mock"])
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--max-usd", type=float, default=None)
    p.set_defaults(fn=cmd_run)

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
    p.set_defaults(fn=cmd_p1)

    p = sub.add_parser("compare-runs", help="hai lượt chạy (vd tuần tự vs song song) có cho cùng kết quả không")
    p.add_argument("--a", required=True)
    p.add_argument("--b", required=True)
    p.set_defaults(fn=cmd_compare_runs)

    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main(sys.argv[1:])
