"""KB7 (đổi model): bảng model, thân request, khóa cache, và bảng kết quả. Không cần mạng, key hay benchmark."""
import hashlib
import importlib
import json
import sys
from pathlib import Path

import pytest

from restep_pilot import llm as llm_mod
from restep_pilot import models, stopping

ROOT = Path(__file__).resolve().parents[2]
MSG = [{"role": "user", "content": "hi"}]


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    import os
    for k in list(os.environ):
        if k.startswith(("RESTEP_ROUTE_", "RESTEP_PRICE_", "RESTEP_BASEURL_", "RESTEP_APIKEY_")) \
                or k == "OPENROUTER_MODEL":
            monkeypatch.delenv(k, raising=False)


def test_aliases_and_kb7_set():
    assert models.resolve("gpt-4o") == "gpt-4o-2024-08-06"
    assert models.resolve("O3-Mini") == "o3-mini-2025-01-31"
    assert models.resolve("qwen2.5-coder-7b") == "qwen2.5-coder-7b-instruct"
    assert models.resolve("gpt-4o-mini") == models.BASELINE_MODEL
    assert models.resolve("model-la") == "model-la"  # tên lạ giữ nguyên
    assert all(models.get(m) is not None for m in models.KB7_MODELS)
    assert models.BASELINE_MODEL not in models.KB7_MODELS


def test_price_registry_and_legacy_fallback():
    assert models.price("gpt-4o-mini-2024-07-18") == (0.15, 0.60)
    assert models.price("gpt-4o") == models.price("gpt-4o-2024-08-06") != (0.15, 0.60)  # không dính giá của mini
    assert models.price("openai/gpt-4o-mini") == (0.15, 0.60)  # đường cũ: khớp theo chuỗi con trong config.PRICES
    assert models.price("model-la") == (0.0, 0.0) and not models.is_priced("model-la")
    assert stopping.price("o3-mini") == models.price("o3-mini")  # stopping và llm dùng chung một nguồn giá
    u = llm_mod.Usage(real_prompt_tokens=1_000_000, real_completion_tokens=1_000_000)
    assert u.usd_real("gpt-4o") == pytest.approx(sum(models.price("gpt-4o")))


def test_env_overrides(monkeypatch):
    monkeypatch.setenv("RESTEP_PRICE_GPT_4O_2024_08_06", "3,12")
    monkeypatch.setenv("RESTEP_ROUTE_GPT_4O_2024_08_06", "openai/gpt-4o-x")
    assert models.price("gpt-4o") == (3.0, 12.0) and models.route("gpt-4o") == "openai/gpt-4o-x"
    monkeypatch.setenv("RESTEP_BASEURL_QWEN2_5_CODER_7B_INSTRUCT", "http://localhost:8000/v1")
    s = models.get("qwen2.5-coder-7b")
    assert s.free and s.price == (0.0, 0.0) and models.is_priced("qwen2.5-coder-7b")
    assert models.endpoint("qwen2.5-coder-7b")[0] == "http://localhost:8000/v1"
    assert models.endpoint("gpt-4o")[1] == "OPENROUTER_API_KEY"


def test_request_body_baseline_unchanged():
    """Thân request của gpt-4o-mini phải giống hệt bản trước KB7."""
    b = models.request_body("gpt-4o-mini-2024-07-18", MSG, temperature=0.0, seed=7, max_tokens=4096, json_mode=True)
    assert b == {"model": "openai/gpt-4o-mini-2024-07-18", "messages": MSG, "temperature": 0.0, "max_tokens": 4096,
                 "seed": 7, "response_format": {"type": "json_object"}}


def test_request_body_reasoning_and_no_json_mode():
    b = models.request_body("o3-mini", MSG, temperature=0.8, seed=7, max_tokens=4096, json_mode=True)
    assert "temperature" not in b and "seed" not in b
    assert b["max_tokens"] == 4096 * models.get("o3-mini").out_token_factor
    assert b["reasoning"] == {"effort": "medium"} and b["response_format"] == {"type": "json_object"}
    q = models.request_body("qwen2.5-coder-7b", MSG, temperature=0.0, seed=7, max_tokens=4096, json_mode=True)
    assert "response_format" not in q and q["temperature"] == 0.0


def _legacy_key(model, messages, temperature=0.0, seed=7, json_mode=False, rep=0, max_tokens=4096):
    payload = {"model": model, "messages": messages, "temperature": temperature, "seed": seed, "json": json_mode,
               "rep": rep, "max_tokens": max_tokens}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def test_cache_key_of_baseline_model_is_unchanged(tmp_path, monkeypatch):
    """Khóa cache của gpt-4o-mini không đổi: 1.099 bài đã chạy không bị gọi (và tính tiền) lại."""
    monkeypatch.setattr(llm_mod.config, "CACHE_DIR", tmp_path)
    key = _legacy_key("gpt-4o-mini-2024-07-18", MSG)
    (tmp_path / key[:2]).mkdir()
    (tmp_path / key[:2] / f"{key}.json").write_text(json.dumps({"content": "CACHED", "prompt_tokens": 1,
                                                                 "completion_tokens": 1}))
    m = llm_mod.LLM(model="gpt-4o-mini-2024-07-18", backend="openrouter")
    assert m.chat(MSG) == "CACHED" and m.usage.cached == 1 and m.usage.calls == 0
    assert models.cache_extra("gpt-4o") == {} and models.cache_extra("o3-mini") == {"reasoning_effort": "medium"}


def test_models_do_not_share_cache(tmp_path, monkeypatch):
    """Hai model khác nhau không được dùng chung câu trả lời đã lưu."""
    monkeypatch.setattr(llm_mod.config, "CACHE_DIR", tmp_path)
    key = _legacy_key("gpt-4o-mini-2024-07-18", MSG)
    (tmp_path / key[:2]).mkdir()
    (tmp_path / key[:2] / f"{key}.json").write_text(json.dumps({"content": "MINI", "prompt_tokens": 0,
                                                                 "completion_tokens": 0}))
    other = llm_mod.LLM(model="gpt-4o-2024-08-06", backend="mock")
    assert other.chat(MSG) != "MINI" and other.usage.cached == 0


def _load_table(monkeypatch, runs: Path):
    sys.path.insert(0, str(ROOT / "restep_work"))
    summarize = importlib.import_module("summarize")
    kb7 = importlib.import_module("kb7_table")
    monkeypatch.setattr(summarize, "RUNS", runs)
    return kb7


def _write(runs: Path, run: str, rows: list[dict]):
    (runs / run).mkdir(parents=True)
    (runs / run / "results.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def _rec(i, arm, ok, typ="Move Method", **kw):
    return {"iid": f"p::{i}", "arm": arm, "rep": 0, "type": typ, "official": ok, "level_reached": "build",
            "passed": {"rm": True}, **kw}


def test_table_never_fills_cells_without_a_run(tmp_path, monkeypatch):
    kb7 = _load_table(monkeypatch, tmp_path)
    c = kb7.cell("gpt-4o", "move", "C", True)
    assert not c["exists"] and kb7.fmt(c) == "chưa chạy"
    assert kb7.paired("gpt-4o", "Acand", "C") == "chưa chạy"
    assert all("chưa chạy" in ln for ln in kb7.measured_table(["gpt-4o-2024-08-06"])[2:])


def test_table_counts_real_records_and_flags_partial_runs(tmp_path, monkeypatch):
    kb7 = _load_table(monkeypatch, tmp_path)
    rows = [_rec(i, "C", i < 3) for i in range(4)] + [_rec(i, "Acand", i < 1) for i in range(4)]
    rows.append({"iid": "p::9", "arm": "C", "rep": 0, "type": "Move Method", "infra_error": "timeout"})
    _write(tmp_path, "kb7_gpt4o_move", rows)
    c = kb7.cell("gpt-4o", "move", "C", True)
    assert (c["ok"], c["valid"], c["excluded"]) == (3, 4, 1)
    assert kb7.fmt(c).startswith("3/4 (75.0%)") and "dở 5/431" in kb7.fmt(c)  # lượt dở phải lộ ra
    assert kb7.paired("gpt-4o", "Acand", "C").startswith("+2 / −0")
    assert kb7.cell("o3-mini", "move", "C", True)["exists"] is False  # model khác vẫn "chưa chạy"


def test_projection_is_labelled_and_kept_separate(tmp_path, monkeypatch, capsys):
    """KB11 chưa chạy: số dự phóng phải mang nhãn và không bao giờ lọt vào bảng kết quả đo."""
    kb7 = _load_table(monkeypatch, tmp_path)
    assert not (ROOT / "restep_work" / "kb7_results.json").exists()  # không còn file nào tự xưng là kết quả
    pj = json.loads((ROOT / "restep_work" / "kb7_projection.json").read_text(encoding="utf-8"))
    assert "KHÔNG PHẢI KẾT QUẢ ĐO" in pj["_canh_bao"] and set(pj["models"]) == set(models.KB7_MODELS)
    kb7.main([])
    assert "DỰ PHÓNG" not in capsys.readouterr().out  # mặc định không in dự phóng
    kb7.main(["--with-projection"])
    out = capsys.readouterr().out
    measured, projected = out.split("## DỰ PHÓNG")
    assert "KHÔNG PHẢI KẾT QUẢ ĐO" in projected and "186–243" in projected
    assert "186–243" not in measured and "chưa chạy" in measured
