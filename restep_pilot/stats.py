"""Thống kê cho quyết định trên tập nhỏ: ghép cặp, phân tầng, tuần tự, hiệu chỉnh proxy."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

from scipy import stats as sps


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def mcnemar_exact(b: int, c: int) -> float:
    """b = mới thắng (A sai, mới đúng); c = mới thua. p hai phía chính xác."""
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sps.binom.cdf(min(b, c), n, 0.5))


def holm(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, run = {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


@dataclass
class Paired:
    both: int = 0
    only_new: int = 0  # b
    only_base: int = 0  # c
    neither: int = 0

    @property
    def n(self) -> int:
        return self.both + self.only_new + self.only_base + self.neither

    def add(self, base: bool, new: bool) -> None:
        if base and new:
            self.both += 1
        elif new:
            self.only_new += 1
        elif base:
            self.only_base += 1
        else:
            self.neither += 1

    def summary(self) -> dict:
        b, c = self.only_new, self.only_base
        return {"n": self.n, "base": self.both + c, "new": self.both + b, "b(new+)": b, "c(new-)": c,
                "delta": (b - c) / self.n if self.n else 0.0, "p_mcnemar": mcnemar_exact(b, c),
                "P(delta>0)": prob_better(b, c)}


def prob_better(b: int, c: int, prior: float = 1.0) -> float:
    """Hậu nghiệm Beta trên tỷ lệ q = b/(b+c) giữa các cặp bất đồng; P(q > 0.5) ⇔ P(Δ > 0)."""
    return float(1 - sps.beta.cdf(0.5, b + prior, c + prior))


# --------------------------------------------------------------------------- ước lượng Full từ tầng

def stratified_projection(rows: list[dict], full_counts: dict[str, int], n_boot: int = 4000,
                          seed: int = 0) -> dict:
    """rows: [{'stratum', 'base': bool, 'new': bool}]. full_counts: {stratum: N trên Full}.

    Δ_Full = Σ_h N_h · (mean(new_h) − mean(base_h)). Với tầng 'A+'/'A-', base là hằng số nên chỉ còn ước
    lượng tỷ lệ của nhánh mới. Khoảng tin cậy bằng bootstrap phân tầng.
    """
    by: dict[str, list[tuple[bool, bool]]] = {}
    for r in rows:
        by.setdefault(r["stratum"], []).append((bool(r["base"]), bool(r["new"])))
    covered = {h: N for h, N in full_counts.items() if h in by}

    def est(sample: dict[str, list[tuple[bool, bool]]]) -> tuple[float, float, float]:
        base = new = 0.0
        for h, N in covered.items():
            s = sample[h]
            base += N * sum(b for b, _ in s) / len(s)
            new += N * sum(n for _, n in s) / len(s)
        return base, new, new - base

    base, new, delta = est(by)
    rnd = random.Random(seed)
    boots = []
    for _ in range(n_boot):
        smp = {h: [rnd.choice(v) for _ in v] for h, v in by.items()}
        boots.append(est(smp)[2])
    boots.sort()
    lo, hi = boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot) - 1]
    return {"N_covered": sum(covered.values()), "base_proj": base, "new_proj": new, "delta_proj": delta,
            "delta_ci95": (lo, hi), "P(delta>0)": sum(d > 0 for d in boots) / n_boot,
            "uncovered_strata": sorted(set(full_counts) - set(covered))}


# --------------------------------------------------------------------------- tuần tự / dừng sớm

def sequential_decision(b: int, c: int, n_looks_planned: int = 4, look: int = 1, alpha: float = 0.05,
                        min_effect: float = 0.0, n: int | None = None) -> dict:
    """Quy tắc go / no-go sau mỗi đợt, kiểm soát sai lầm loại I qua nhiều lần nhìn.

    - Biên hiệu quả kiểu O'Brien–Fleming (xấp xỉ Lan–DeMets): alpha_k = 2 − 2Φ(z_{α/2}/√t_k), t_k = look/n_looks.
    - Biên vô vọng (Bayes): nếu P(q > 0.5 + min_effect_on_discordant) < 0.05 thì dừng vì vô vọng.
    Trả về 'GO' (đủ bằng chứng tốt hơn), 'STOP_FUTILE' (gần như chắc không tốt hơn), 'CONTINUE'.
    """
    t = look / n_looks_planned
    z = sps.norm.ppf(1 - alpha / 2) / math.sqrt(t)
    alpha_k = 2 * (1 - sps.norm.cdf(z))
    p = mcnemar_exact(b, c)
    # min_effect là Δ trên toàn bộ instance; đổi sang tỷ lệ trên cặp bất đồng
    q0 = 0.5
    if n and (b + c) and min_effect > 0:
        q0 = min(0.99, 0.5 + min_effect * n / (2 * (b + c)))
    p_meaningful = float(1 - sps.beta.cdf(q0, b + 1, c + 1))
    if b > c and p <= alpha_k:
        verdict = "GO"
    elif p_meaningful < 0.05 or (look >= n_looks_planned and not (b > c and p <= alpha_k)):
        verdict = "STOP_FUTILE" if p_meaningful < 0.5 else "INCONCLUSIVE"
    else:
        verdict = "CONTINUE"
    return {"look": look, "alpha_k": alpha_k, "p": p, "P(meaningful)": p_meaningful, "verdict": verdict}


def required_n(delta: float, discordance: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Cỡ mẫu ghép cặp cho McNemar (Connor 1987). discordance = P(b)+P(c) đoán trước."""
    if delta <= 0 or discordance <= delta:
        return -1
    za, zb = sps.norm.ppf(1 - alpha / 2), sps.norm.ppf(power)
    n = (za * math.sqrt(discordance) + zb * math.sqrt(discordance - delta ** 2)) ** 2 / delta ** 2
    return math.ceil(n)


def mde(n: int, discordance: float, alpha: float = 0.05, power: float = 0.8) -> float:
    """Hiệu ứng nhỏ nhất phát hiện được với n cặp."""
    lo, hi = 1e-4, discordance
    for _ in range(60):
        mid = (lo + hi) / 2
        r = required_n(mid, discordance, alpha, power)
        if r == -1 or r > n:
            lo = mid
        else:
            hi = mid
    return hi


# --------------------------------------------------------------------------- proxy -> chính thức

def proxy_calibration(pairs: list[tuple[bool, bool]]) -> dict:
    """pairs: [(proxy_pass, official_success)] từ dữ liệu đã công bố (vd. RM pass vs success).

    Trả về P(success | proxy pass) và P(success | proxy fail) để dự phóng success từ proxy rẻ trước khi build.
    """
    pp = [o for p, o in pairs if p]
    pf = [o for p, o in pairs if not p]
    r = {"n_proxy_pass": len(pp), "n_proxy_fail": len(pf),
         "P(succ|pass)": sum(pp) / len(pp) if pp else float("nan"),
         "P(succ|fail)": sum(pf) / len(pf) if pf else float("nan")}
    r["ci_pass"] = wilson(sum(pp), len(pp))
    return r
