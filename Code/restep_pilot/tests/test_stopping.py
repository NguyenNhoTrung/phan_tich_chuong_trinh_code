"""Test offline cho các tiêu chí dừng (restep_pilot/stopping.py, cli._load_done, LLM.guard)."""
import json
import time
from types import SimpleNamespace

import pytest

from restep_pilot import cli, config, stopping
from restep_pilot.llm import LLM


def test_infra_breaker_needs_full_window_and_trips_above_threshold():
    b = stopping.InfraBreaker(window=10, threshold=0.25)
    assert all(b.add(True) is None for _ in range(9))  # chưa đủ cửa sổ
    assert b.add(True) is not None
    b = stopping.InfraBreaker(window=8, threshold=0.25)
    flags = [False, False, False, False, False, False, True, True]  # 25%: không vượt
    assert [b.add(f) for f in flags][-1] is None
    assert b.add(True) is not None  # cửa sổ trượt: 3/8 > 25%


def test_infra_breaker_off_at_threshold_one():
    b = stopping.InfraBreaker(window=2, threshold=1.0)
    assert b.add(True) is None and b.add(True) is None


def test_model_guard():
    g = stopping.ModelGuard()
    assert g.check({"openai/gpt-4o-mini-2024-07-18"}) is None
    assert g.check({"?"}) is None
    assert "đổi giữa lượt" in g.check({"openai/gpt-4o-mini-2024-07-18", "openai/gpt-4o-mini"})
    g = stopping.ModelGuard(expect="2024-07-18")
    assert g.check({"openai/gpt-4o-mini"}) is not None


def test_budget_guard_limits_and_stop_flag():
    spent = {"v": 0.0}
    stop = stopping.StopFlag()
    g = stopping.BudgetGuard(lambda: spent["v"], max_usd=1.0, total_usd=5.0, spent_before=4.5, stop=stop)
    assert g() is None
    spent["v"] = 0.6  # 4.5 + 0.6 >= 5
    assert g().startswith("S2.1")
    g.total_usd = None
    spent["v"] = 1.0
    assert g().startswith("S2.2")
    spent["v"] = 0.0
    assert stop.set("S2.3 test") and not stop.set("khác")
    assert g() == "S2.3 test"


def test_llm_guard_blocks_real_call_only(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)
    llm = LLM(backend="mock")
    assert llm.chat([{"role": "user", "content": "x"}])  # không có guard: chạy
    llm.guard = lambda: "dừng"
    with pytest.raises(stopping.StopRequested):
        llm.chat([{"role": "user", "content": "y"}])
    # bản đã có trong cache vẫn đọc được (không tốn tiền), guard không chặn
    real = LLM(backend="openrouter")
    payload = {"model": real.model, "messages": [{"role": "user", "content": "z"}], "temperature": 0.0,
               "seed": 7, "json": False, "rep": 0, "max_tokens": 4096}
    import hashlib
    key = hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    (tmp_path / key[:2]).mkdir()
    (tmp_path / key[:2] / f"{key}.json").write_text(json.dumps({"content": "cached", "prompt_tokens": 1,
                                                               "completion_tokens": 1}))
    real.guard = lambda: "dừng"
    assert real.chat([{"role": "user", "content": "z"}]) == "cached"


def test_cache_spent_usd(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)
    (tmp_path / "ab").mkdir()
    now = time.time()
    (tmp_path / "ab" / "new.json").write_text(json.dumps(
        {"prompt_tokens": 1_000_000, "completion_tokens": 0, "model": "gpt-4o-mini", "ts": now}))
    (tmp_path / "ab" / "old.json").write_text(json.dumps(
        {"prompt_tokens": 1_000_000, "completion_tokens": 0, "model": "gpt-4o-mini", "ts": now - 1000}))
    (tmp_path / "ab" / "bad.json").write_text("{không phải json")
    assert stopping.cache_spent_usd(now - 10, "gpt-4o-mini") == pytest.approx(0.15)
    assert stopping.cache_spent_usd(now - 10_000, "gpt-4o-mini") == pytest.approx(0.30)


def test_order_jobs_shuffle_is_seeded_and_complete():
    per = {"guava": [("g1", "A"), ("g2", "A"), ("g3", "A")], "gson": [("s1", "A")]}
    a = stopping.order_jobs(per, "shuffle", 1)
    assert a == stopping.order_jobs(per, "shuffle", 1)
    assert sorted(a) == sorted(j for q in per.values() for j in q)
    assert stopping.order_jobs(per, "roundrobin") == [("g1", "A"), ("s1", "A"), ("g2", "A"), ("g3", "A")]


def test_timeout_is_real(monkeypatch):
    monkeypatch.setattr(stopping, "_reference_times", lambda: ({"p::1": 500.0}, {("p", "c", "11"): 100.0}))
    assert stopping.timeout_is_real("p::1", "p", None, "11", False, limit_s=3600, ratio=0.33) == (True, 500.0)
    assert stopping.timeout_is_real("p::1", "p", None, "11", False, limit_s=1000, ratio=0.33)[0] is False
    assert stopping.timeout_is_real("p::2", "p", None, "11", False, limit_s=3600)[0] is False  # không tham chiếu
    assert stopping.timeout_is_real("p::2", "p", "c", "11", True, limit_s=3600)[0] is True


def _args(**kw):
    return SimpleNamespace(compile_only=False, max_infra_retries=3, max_error_retries=3, **kw)


def test_load_done_caps_api_errors_and_skips_http400():
    rec = lambda iid, **kw: json.dumps({"iid": iid, "arm": "A", "rep": 0, **kw})
    lines = [rec("a", error="RuntimeError: mạng")] * 2 + [rec("b", error="RuntimeError: mạng")] * 3 + \
            [rec("c", error="RequestError: OpenRouter HTTP 400")] + [rec("d", error="AuthError: 401")] * 5 + \
            [rec("e", official=True)]
    done, capped, tried, _ = cli._load_done(lines, {}, _args())
    assert ("a", "A", 0) not in done  # mới 2 lần
    assert ("b", "A", 0) in done and ("c", "A", 0) in done and ("e", "A", 0) in done
    assert ("d", "A", 0) not in done  # AuthError không tính lượt
    assert capped == 2 and ('d', 'A', 0) in tried and len(tried) == 5


def test_load_done_timeout_real_only_after_all_retries(monkeypatch):
    monkeypatch.setattr(stopping, "_reference_times", lambda: ({"p::x": 200.0}, {}))
    x = {"projectName": "p", "compileJDK": "11"}
    to = json.dumps({"iid": "p::x", "arm": "C", "rep": 0, "infra_error": "INFRA: timeout after 3600s"})
    lock = json.dumps({"iid": "p::x", "arm": "C", "rep": 0, "infra_error": "INFRA: lock: Timeout waiting to lock"})
    done, _, _, to_real = cli._load_done([to] * 2, {"p::x": x}, _args())
    assert not to_real and ("p::x", "C", 0) not in done  # mới 2 lần: vẫn thử lại
    done, _, _, to_real = cli._load_done([to] * 3, {"p::x": x}, _args())
    assert ("p::x", "C", 0) in to_real
    rec = cli._timeout_real_record(to_real[("p::x", "C", 0)], 3)
    assert rec["official"] is False and "infra_error" not in rec and rec["timeout_real"]
    # bản ghi thất bại thật đã ghi -> lần nạp sau không tạo lại
    done, _, _, to_real = cli._load_done([to] * 3 + [json.dumps(rec)], {"p::x": x}, _args())
    assert not to_real and ("p::x", "C", 0) in done
    # có một lần là lỗi khác (lock) -> không đủ bằng chứng mã bị treo
    done, _, _, to_real = cli._load_done([to, lock, to], {"p::x": x}, _args())
    assert not to_real
    # không có tham chiếu -> giữ là INFRA
    monkeypatch.setattr(stopping, "_reference_times", lambda: ({}, {}))
    assert not cli._load_done([to] * 3, {"p::x": x}, _args())[3]


def test_exclusion_and_pair_gap():
    rows = [{"iid": f"i{k}", "arm": a, "rep": 0, **({"infra_error": "INFRA: x"} if (a == "C" and k < 3) else {})}
            for k in range(100) for a in ("Acand", "C")]
    rows += [{"iid": "i0", "arm": "Acand", "rep": 0, "skipped": "no candidates"}]
    last = stopping.latest(rows)
    t = stopping.exclusion_table(last)
    assert t["C"] == (3, 100) and t["Acand"] == (0, 99)
    gap, eb, en, n = stopping.pair_exclusion_gap(last, "Acand", "C")
    assert (eb, en, n) == (0, 2, 99) and gap == pytest.approx(2 / 99)
