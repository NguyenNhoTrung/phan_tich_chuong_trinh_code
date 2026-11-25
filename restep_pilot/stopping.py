"""Tiêu chí dừng (PREREGISTRATION mục 9, 24/11/2026). Chỉ dựa vào chi phí, hạ tầng, model và thời gian;
không dựa vào kết quả của nhánh nào.

  S1.2/S1.3  build quá giờ ở MỌI lần thử: thất bại thật nếu bản build tham chiếu của cùng bài xong nhanh hơn nhiều
  S1.4       lỗi API: tối đa N lần thử; HTTP 400 không thử lại
  S2.1/S2.2  trần chi phí cộng dồn từ T0 (đọc llm_cache), kiểm trước MỖI lời gọi API thật
  S2.3       tỷ lệ INFRA trong cửa sổ trượt vượt ngưỡng -> dừng nhận việc
  S2.4       model API trả về đổi giữa lượt (hoặc khác mẫu mong đợi) -> dừng
  hàng đợi   xáo trộn theo seed: cắt giữa chừng vẫn là mẫu ngẫu nhiên
  cổng       gate_check: tỷ lệ bị loại theo nhánh, chênh lệch giữa hai nhánh ghép cặp, điều kiện H1 cho Cổng 4
"""
from __future__ import annotations

import collections
import glob
import json
import os
import random
import threading
from functools import lru_cache

from . import config


class StopRequested(RuntimeError):
    """Lượt chạy đã quyết định dừng: việc đang chạy bỏ dở, KHÔNG ghi bản ghi (sẽ chạy ở lượt sau)."""


# --------------------------------------------------------------------------- S2.1 / S2.2 chi phí cộng dồn

def price(model: str) -> tuple[float, float]:
    return config.PRICES.get(model) or next(
        (v for k, v in sorted(config.PRICES.items(), key=lambda kv: -len(kv[0])) if k in model), (0.0, 0.0))


def cache_spent_usd(since: float, model: str | None = None) -> float:
    """Chi phí thật từ thời điểm `since` (epoch giây): cộng token của mọi lời gọi API thật đã lưu trong llm_cache.
    Giống hàm spent() của run_overnight.sh / run_queue*.sh, nên các lượt chạy và script dùng chung một sổ."""
    tot = 0.0
    for f in glob.glob(str(config.CACHE_DIR / "*" / "*.json")):
        try:
            if os.path.getmtime(f) < since:
                continue
            with open(f, encoding="utf-8") as fh:
                r = json.load(fh)
        except (OSError, ValueError):
            continue
        if r.get("ts", 0) < since:
            continue
        pi, po = price(model or r.get("model", ""))
        tot += (r.get("prompt_tokens", 0) * pi + r.get("completion_tokens", 0) * po) / 1e6
    return tot


class BudgetGuard:
    """Gọi trước mỗi lời gọi API thật (không gọi khi lấy từ cache). Trả về lý do dừng hoặc None.

    run_usd: chi phí thật của tiến trình này (llm.usage.usd_real). Vì kiểm trước từng lời gọi, phần vượt trần tối đa
    bằng số lời gọi đang bay cùng lúc (<= số worker), không còn là số worker × B như khi chỉ kiểm sau mỗi việc."""

    def __init__(self, run_usd, max_usd: float | None = None, total_usd: float | None = None,
                 spent_before: float = 0.0, stop: "StopFlag | None" = None):
        self.run_usd, self.max_usd, self.total_usd = run_usd, max_usd, total_usd
        self.spent_before, self.stop = spent_before, stop

    def total(self) -> float:
        return self.spent_before + self.run_usd()

    def __call__(self) -> str | None:
        if self.stop is not None and self.stop.reason:
            return self.stop.reason
        if self.max_usd is not None and self.run_usd() >= self.max_usd:
            return f"S2.2 vượt --max-usd {self.max_usd} (lượt này đã tiêu ${self.run_usd():.3f})"
        if self.total_usd is not None and self.total() >= self.total_usd:
            return f"S2.1 vượt trần cộng dồn ${self.total_usd} (đã tiêu ${self.total():.3f} từ T0)"
        return None


class StopFlag:
    """Cờ dừng dùng chung giữa các luồng; giữ lý do đầu tiên."""

    def __init__(self):
        self._lock = threading.Lock()
        self.reason: str | None = None

    def set(self, reason: str) -> bool:
        with self._lock:
            if self.reason is None:
                self.reason = reason
                return True
            return False


# --------------------------------------------------------------------------- S2.3 bộ ngắt INFRA

class InfraBreaker:
    """Dừng khi tỷ lệ bản ghi INFRA trong `window` bản ghi gần nhất > `threshold`. Chỉ đưa vào LẦN CHẠY ĐẦU của mỗi
    khóa: lượt chạy lại chỉ gồm bài đã từng INFRA nên tỷ lệ nền cao hơn nhiều.

    Đo trên full_original (5.689 lần chạy đầu không bị bỏ qua, cửa sổ 200): trung vị 5,5%, phân vị 90 là 16,5%,
    phân vị 99 là 22,5%, cao nhất 24%. Ngưỡng 20% dừng 8 đợt, 25% không dừng lần nào. Các lần chạy lại có tỷ lệ
    INFRA 26,6%, cửa sổ cao nhất 57%: nếu tính cả chúng, ngưỡng 25% chỉ dừng đúng ở một lượt chạy lại."""

    def __init__(self, window: int = 200, threshold: float = 0.20):
        self.window, self.threshold = window, threshold
        self.buf: collections.deque = collections.deque(maxlen=window)

    def add(self, is_infra: bool) -> str | None:
        self.buf.append(bool(is_infra))
        if self.threshold >= 1 or len(self.buf) < self.window:
            return None
        rate = sum(self.buf) / len(self.buf)
        if rate > self.threshold:
            return (f"S2.3 tỷ lệ INFRA {rate:.0%} trong {self.window} bản ghi gần nhất > {self.threshold:.0%}: "
                    "kiểm tra hạ tầng rồi chạy lại cùng lệnh")
        return None


# --------------------------------------------------------------------------- S2.4 model

class ModelGuard:
    """Dừng khi API trả về hơn một tên model trong lượt, hoặc tên không chứa chuỗi mong đợi (nếu có)."""

    def __init__(self, expect: str | None = None):
        self.expect = expect

    def check(self, served: set) -> str | None:
        names = sorted(s for s in served if s and s != "?")
        if self.expect and any(self.expect not in s for s in names):
            return f"S2.4 model trả về {names} không khớp '{self.expect}'"
        if len(names) > 1:
            return f"S2.4 model trả về đổi giữa lượt: {names}"
        return None


# --------------------------------------------------------------------------- S1.4 lỗi API

def is_permanent_error(err: str) -> bool:
    """Lỗi không đổi khi chạy lại: HTTP 400 (vd vượt context). Không thử lại.
    Ngoại lệ: "Request path cannot be relayed" là lỗi chuyển tiếp tạm thời của OpenRouter (24/11: 328/441 bài
    Acand, C của extract_v5), chạy lại được nên không tính là vĩnh viễn."""
    s = str(err)
    if "cannot be relayed" in s:
        return False
    return s.startswith("RequestError")


# --------------------------------------------------------------------------- S1.2 / S1.3 quá giờ

TIMEOUT_REAL_RATIO = float(os.getenv("RESTEP_TIMEOUT_REAL_RATIO", "0.33"))


@lru_cache(maxsize=1)
def _reference_times() -> tuple[dict, dict]:
    """(full, compile): thời gian build tham chiếu, không phụ thuộc nhánh nào.
    full    : P1, build + test commit THẬT của developer, lần chạy OK lâu nhất, theo iid.
    compile : prewarm, build không test ở commit trước refactoring, theo (project, commit, jdk)."""
    full, comp = {}, {}
    p1 = config.WORK / "p1" / "results.jsonl"
    if p1.exists():
        for ln in p1.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            secs = [b["sec"] for b in r.get("builds") or [] if b.get("ok") and not b.get("infra")]
            if secs:
                full[r["iid"]] = max(full.get(r["iid"], 0), max(secs))
    pw = config.WORK / "prewarm.jsonl"
    if pw.exists():
        for ln in pw.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if r.get("ok") and r.get("seconds"):
                k = (r["project"], r["commit"], str(r["jdk"]))
                comp[k] = max(comp.get(k, 0), r["seconds"])
    return full, comp


def reference_seconds(iid: str, project: str, commit: str | None, jdk: str, compile_only: bool) -> float | None:
    full, comp = _reference_times()
    if compile_only:
        return comp.get((project, commit, str(jdk))) if commit else None
    return full.get(iid)


def timeout_is_real(iid: str, project: str, commit: str | None, jdk: str, compile_only: bool,
                    limit_s: float | None = None, ratio: float | None = None) -> tuple[bool, float | None]:
    """Quá giờ là thất bại thật (do mã được chấm) khi bản tham chiếu build xong trong ratio × giới hạn.
    Không có tham chiếu -> giữ là INFRA như trước."""
    limit_s = config.BUILD_TIMEOUT_S if limit_s is None else limit_s
    ratio = TIMEOUT_REAL_RATIO if ratio is None else ratio
    ref = reference_seconds(iid, project, commit, jdk, compile_only)
    return (ref is not None and ref <= ratio * limit_s), ref


# --------------------------------------------------------------------------- thứ tự hàng đợi

def order_jobs(jobs_by_project: dict[str, list], mode: str = "shuffle", seed: int = 20261113) -> list:
    """roundrobin: việc thứ k của mọi project rồi k+1 (cách cũ; cắt giữa chừng thì project lớn thiếu đại diện).
    shuffle: xáo trộn toàn bộ theo seed; cắt ở đâu thì phần đã chạy cũng là mẫu ngẫu nhiên, và việc vẫn trải
    đều theo tỷ lệ số bài của từng project."""
    if mode == "roundrobin":
        queues = sorted(jobs_by_project.values(), key=len, reverse=True)
        return [q[k] for k in range(max(map(len, queues), default=0)) for q in queues if k < len(q)]
    jobs = sorted(j for q in jobs_by_project.values() for j in q)
    random.Random(seed).shuffle(jobs)
    return jobs


# --------------------------------------------------------------------------- cổng

def latest(rows: list[dict]) -> dict:
    """Bản ghi mới nhất cho mỗi (iid, arm, rep); bản ghi hợp lệ thắng bản ghi lỗi hạ tầng (như cmd_report)."""
    last = {}
    for r in rows:
        k = (r["iid"], r["arm"], r.get("rep", 0))
        if k in last and (r.get("infra_error") or r.get("error")) and not (
                last[k].get("infra_error") or last[k].get("error")):
            continue
        last[k] = r
    return last


def excluded(r: dict) -> bool:
    """Bị loại khỏi so sánh vì hạ tầng hoặc lỗi API (không tính bản ghi 'skipped': không áp dụng cho loại đó)."""
    return bool(r.get("infra_error") or r.get("error"))


def exclusion_table(last: dict, rep: int = 0) -> dict[str, tuple[int, int]]:
    """arm -> (số bị loại, số bản ghi áp dụng được)."""
    out = collections.defaultdict(lambda: [0, 0])
    for (_, arm, rp), r in last.items():
        if rp != rep or r.get("skipped"):
            continue
        out[arm][1] += 1
        out[arm][0] += excluded(r)
    return {a: (v[0], v[1]) for a, v in out.items()}


def pair_exclusion_gap(last: dict, base: str, new: str, rep: int = 0) -> tuple[float, int, int, int]:
    """Trên các bài mà cả hai nhánh đều áp dụng được: (chênh tỷ lệ bị loại, loại ở base, loại ở new, n)."""
    by = collections.defaultdict(dict)
    for (iid, arm, rp), r in last.items():
        if rp == rep and arm in (base, new) and not r.get("skipped"):
            by[iid][arm] = r
    both = [d for d in by.values() if base in d and new in d]
    eb = sum(excluded(d[base]) for d in both)
    en = sum(excluded(d[new]) for d in both)
    n = len(both)
    return (abs(eb - en) / n if n else 0.0), eb, en, n
