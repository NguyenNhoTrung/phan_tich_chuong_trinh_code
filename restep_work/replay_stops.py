"""Phát lại các tiêu chí dừng mới (restep_pilot/stopping.py) trên results.jsonl đã lưu, không build, không gọi LLM.

    python restep_work/replay_stops.py full_original gate1_DZ_original ...

Mỗi lượt in: bộ ngắt INFRA (S2.3) sẽ dừng ở bản ghi thứ mấy và bao nhiêu đợt; bản ghi lỗi API bị giới hạn (S1.4);
bản ghi quá giờ sẽ thành thất bại thật nhờ bản build tham chiếu P1/prewarm (S1.2). Thứ tự bản ghi trong file là thứ tự
ghi thật, nhưng nhiều lần gọi `run` nối vào cùng một file nên bộ ngắt ở đây chạy liên tục qua các lần gọi (xấp xỉ).
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from restep_pilot import config, stopping  # noqa: E402


def replay(name: str, window: int = 200, threshold: float = 0.20, max_err: int = 3) -> None:
    rows = [json.loads(ln) for ln in (config.RUNS_DIR / name / "results.jsonl").read_text().splitlines()]
    br = stopping.InfraBreaker(window, threshold)
    trips, in_trip, seen = [], False, set()
    for k, r in enumerate(rows, 1):
        key = (r["iid"], r["arm"], r.get("rep", 0))
        first = key not in seen  # như cmd_run: chỉ đếm lần chạy đầu của mỗi khóa
        seen.add(key)
        if r.get("skipped") or not first:
            continue
        hit = br.add(bool(r.get("infra_error"))) is not None
        if hit and not in_trip:
            trips.append(k)
        in_trip = hit
    err = collections.Counter()
    perm = set()
    for r in rows:
        if r.get("error") and not str(r["error"]).startswith("AuthError"):
            key = (r["iid"], r["arm"], r.get("rep", 0))
            err[key] += 1
            if stopping.is_permanent_error(r["error"]):
                perm.add(key)
    last = stopping.latest(rows)
    open_err = {k for k in err if last[k].get("error")}  # khóa mà bản ghi cuối vẫn là lỗi
    perm &= open_err
    capped = {k for k in open_err - perm if err[k] >= max_err}
    to = [r for r in rows if str(r.get("infra_error", "")).startswith("INFRA: timeout after")]
    n_to = collections.Counter((r["iid"], r["arm"], r.get("rep", 0)) for r in to)
    quick = {k for k in n_to if stopping.timeout_is_real(k[0], "", None, "", False)[0]}
    real = {k for k in quick if n_to[k] >= max_err}  # luật S1.2: quá giờ ở mọi lần thử
    later_ok = {k for k in quick if not last[k].get("infra_error")}
    print(f"== {name}: {len(rows)} bản ghi")
    print(f"S2.3 bộ ngắt INFRA (>{threshold:.0%} trong {window}): "
          + (f"{len(trips)} đợt, đợt đầu ở bản ghi thứ {trips[0]}" if trips else "không dừng")
          + " (chỉ lần chạy đầu)")
    print(f"S1.4 lỗi API: {sum(err.values())} bản ghi trên {len(err)} khóa; còn lỗi ở bản ghi cuối: {len(open_err)} khóa "
          f"({len(perm)} HTTP 400 sẽ không thử lại, {len(capped)} đã thử đủ {max_err} lần)")
    print(f"S1.2 quá giờ: {len(to)} bản ghi trên {len(n_to)} khóa; {len(quick)} khóa có tham chiếu P1 build nhanh "
          f"(trong đó {len(later_ok)} khóa build xong ở lần thử sau); {len(real)} khóa quá giờ ở cả {max_err} lần "
          "-> thất bại thật")


if __name__ == "__main__":
    for n in sys.argv[1:] or ["full_original"]:
        replay(n)
