"""Chọn tập nhỏ sao cho kết luận rút ra từ nó chuyển được sang tập Full.

Ba nguyên tắc:
1. **Ghép cặp**: mọi nhánh chạy trên cùng instance -> so sánh bằng McNemar, phương sai nhỏ hơn nhiều so với so hai tỷ lệ.
2. **Phân tầng theo kết quả baseline đã công bố** (A thành công / A thất bại) và theo loại refactoring. Cải thiện
   của phương pháp mới chỉ đến từ hai nguồn: "cứu" ca A thất bại (gain) và "làm hỏng" ca A thành công (loss).
   Ước lượng hai tỷ lệ này riêng rồi nhân ngược với số đếm đã biết trên Full cho ra ước lượng Full không chệch,
   khoảng tin cậy hẹp hơn lấy mẫu ngẫu nhiên đơn giản cùng cỡ.
3. **Thứ tự lồng nhau**: mỗi tầng được xáo một lần với seed cố định. Pilot cỡ n là tiền tố của pilot cỡ 2n,
   nên có thể chạy tuần tự từng đợt và dừng sớm (stats.sequential_decision) mà không phải chọn lại mẫu.

Ngoài ra: tách sẵn tập Dev-Prompt (để chỉnh prompt/k) không giao với Pilot; giới hạn tỷ trọng guava.
"""
from __future__ import annotations

import collections
import hashlib
import json
import random
from pathlib import Path

from . import bench


def _stable_rank(key: str, seed: int) -> str:
    return hashlib.sha256(f"{seed}:{key}".encode()).hexdigest()


MOVE_TYPES = ("Move Method", "Move And Rename Method")


def move_kind(x: dict) -> str:
    """Move cùng file (kiểu lồng / bao ngoài) hay khác file. Hai nhóm có trần khả thi khác hẳn nhau."""
    if x["type"] not in MOVE_TYPES:
        return "-"
    return "same-file" if x["filePathBefore"] == x["filePathAfter"] else "other-file"


def strata_key(x: dict, by_outcome: dict[str, bool | None] | None) -> tuple:
    """by_outcome=None (v2, mặc định): tầng = (loại, dạng Move). Có by_outcome (v1): (loại, A+/A-/A?)."""
    if by_outcome is None:
        return (x["type"], move_kind(x))
    v = by_outcome.get(bench.iid(x))
    return (x["type"], "A+" if v else ("A-" if v is False else "A?"))


def build_order(types: list[str] | None = None, baseline_arm: str | None = None,
                seed: int = 20261113, dev_prompt_per_type: int = 10, guava_cap: float | None = None,
                require_published: bool = False) -> dict:
    """Trả về {'dev_prompt': [...], 'order': {stratum: [iid...]}, 'full_counts': {stratum: N}}.

    Mặc định (v2, 15/11/2026): lấy mẫu trên toàn bộ benchmark, phân tầng (loại, dạng Move), không giới hạn guava.
    Lý do: nhánh A được chạy lại nên không cần kết quả công bố; file JSON công bố thiếu ~200 bài guava, và
    220/317 bài Move cùng file là guava -> điều kiện hóa theo kết quả công bố hoặc giới hạn guava làm tầng
    Move cùng file mất đại diện. Bản v1 (baseline_arm, require_published=True, guava_cap=0.27) vẫn gọi được.
    """
    data = bench.load_bench()
    if types:
        data = [x for x in data if x["type"] in types]
    outcome = None
    if baseline_arm:
        pub = bench.load_published(baseline_arm)
        outcome = {k: v["success"] for k, v in pub.items()}
    full_counts = collections.Counter(strata_key(x, outcome) for x in data)

    pool = sorted(data, key=lambda x: _stable_rank(bench.iid(x), seed))
    dev_prompt: list[str] = []
    per_type = collections.Counter()
    rest = []
    for x in pool:
        if per_type[x["type"]] < dev_prompt_per_type:
            per_type[x["type"]] += 1
            dev_prompt.append(bench.iid(x))
        else:
            rest.append(x)

    order: dict[str, list[str]] = collections.defaultdict(list)
    for x in rest:
        k = strata_key(x, outcome)
        if require_published and outcome is not None and k[1] == "A?":
            continue
        order[" | ".join(str(s) for s in k)].append(bench.iid(x))

    if guava_cap is None:
        return {"seed": seed, "version": 2, "strata": "type x move_kind", "dev_prompt": dev_prompt,
                "order": dict(order),
                "full_counts": {" | ".join(str(s) for s in k): v for k, v in full_counts.items()}}
    # (v1) giới hạn guava: đẩy guava xuống cuối mỗi tầng nếu vượt tỷ lệ
    by = bench.bench_by_id()
    proj = {bench.iid(x): x["projectName"] for x in by.values()}
    for k, ids in order.items():
        g, ng, out = [], [], []
        for i in ids:
            (g if proj[i] == "guava" else ng).append(i)
        gi = ni = 0
        while gi < len(g) or ni < len(ng):
            n_out = len(out) + 1
            if gi < len(g) and (ni >= len(ng) or (sum(proj[i] == "guava" for i in out) + 1) / n_out <= guava_cap):
                out.append(g[gi]); gi += 1
            else:
                out.append(ng[ni]); ni += 1
        order[k] = out

    return {
        "seed": seed,
        "baseline_arm": baseline_arm,
        "dev_prompt": dev_prompt,
        "order": dict(order),
        "full_counts": {" | ".join(str(s) for s in k): v for k, v in full_counts.items()},
    }


def take(order: dict, n_per_stratum: int | dict[str, int]) -> list[str]:
    """Tiền tố n của mỗi tầng (lồng nhau: take(n) ⊂ take(2n))."""
    ids = []
    for k, lst in order["order"].items():
        n = n_per_stratum.get(k, 0) if isinstance(n_per_stratum, dict) else n_per_stratum
        ids.extend(lst[:n])
    return ids


def neyman_allocation(order: dict, total: int, p_gain: float = 0.3, p_loss: float = 0.1) -> dict[str, int]:
    """Phân bổ Neyman cho ước lượng Δ = gain·N(A-) − loss·N(A+): n_h ∝ N_h·σ_h.

    p_gain/p_loss là đoán trước (lấy từ đợt pilot đầu nếu có). Tầng A- thường cần nhiều mẫu hơn.
    """
    w = {}
    for k in order["order"]:
        N = order["full_counts"].get(k, 0)
        p = p_gain if "A-" in k else p_loss
        w[k] = N * (p * (1 - p)) ** 0.5
    s = sum(w.values()) or 1
    alloc = {k: max(5, round(total * v / s)) for k, v in w.items()}
    return {k: min(v, len(order["order"][k])) for k, v in alloc.items()}


def save(order: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(order, indent=1), encoding="utf-8")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def describe(order: dict, ids: list[str]) -> str:
    by = {bench.iid(x): x for x in bench.load_bench()}
    c = collections.Counter()
    for i in ids:
        for k, lst in order["order"].items():
            if i in lst:
                c[k] += 1
    lines = [f"{'tầng':45s} {'pilot':>6s} {'Full':>6s}"]
    for k in sorted(order["order"]):
        lines.append(f"{k:45s} {c[k]:6d} {order['full_counts'].get(k, 0):6d}")
    projs = collections.Counter(by[i]["projectName"] for i in ids)
    lines.append("project: " + ", ".join(f"{p}={n}" for p, n in projs.most_common()))
    return "\n".join(lines)


def random_simple(ids: list[str], n: int, seed: int) -> list[str]:
    r = random.Random(seed)
    return r.sample(ids, min(n, len(ids)))
