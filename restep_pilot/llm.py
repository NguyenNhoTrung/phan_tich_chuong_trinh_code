"""Gọi LLM qua OpenRouter (HTTP thuần, không cần SDK), có cache đĩa, đếm token/chi phí, và backend giả lập để chạy thử pipeline khi chưa có key.

Cache theo hash(model, messages, tham số). Chạy lại cùng cấu hình không tốn tiền, và kết quả lặp lại được.
Muốn lặp 3 lần (đo phương sai) thì đặt `rep` khác nhau: rep là một phần của khóa cache.
"""
from __future__ import annotations

import hashlib
import json
import os
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

from . import config


@dataclass
class Usage:
    calls: int = 0
    cached: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    real_prompt_tokens: int = 0  # chỉ lời gọi API thật (không tính lần lấy từ cache) -> chi phí thật
    real_completion_tokens: int = 0
    seconds: float = 0.0
    served_models: set = field(default_factory=set)  # trường `model` do API trả về (tên + phiên bản thật)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def usd(self, model: str) -> float:
        pi, po = config.PRICES.get(model) or next(
            (v for k, v in sorted(config.PRICES.items(), key=lambda kv: -len(kv[0])) if k in model), (0.0, 0.0))
        return (self.prompt_tokens * pi + self.completion_tokens * po) / 1e6

    def usd_real(self, model: str) -> float:
        """Chi phí thật (bỏ các lần lấy từ cache). Dùng cho giới hạn --max-usd."""
        pi, po = config.PRICES.get(model) or next(
            (v for k, v in sorted(config.PRICES.items(), key=lambda kv: -len(kv[0])) if k in model), (0.0, 0.0))
        return (self.real_prompt_tokens * pi + self.real_completion_tokens * po) / 1e6

    def as_dict(self, model: str) -> dict:
        return {"calls": self.calls, "cached": self.cached, "prompt_tokens": self.prompt_tokens,
                "completion_tokens": self.completion_tokens, "usd": round(self.usd(model), 4),
                "usd_real": round(self.usd_real(model), 4),
                "seconds": round(self.seconds, 1), "served_models": sorted(self.served_models)}


class LLM:
    def __init__(self, model: str = config.DEFAULT_MODEL, backend: str = "openrouter", temperature: float = 0.0,
                 seed: int | None = 7, max_tokens: int = 4096, cache: bool = True):
        self.model = model
        self.backend = backend
        self.temperature = temperature
        self.seed = seed
        self.max_tokens = max_tokens
        self.cache = cache
        self.usage = Usage()
        # Hàm không đối số, gọi trước MỖI lời gọi API thật (không gọi khi lấy từ cache). Trả về lý do dừng thì
        # chat() ném stopping.StopRequested (S2.1, S2.2, và cờ dừng của bộ ngắt INFRA / model).
        self.guard = None
        config.CACHE_DIR.mkdir(parents=True, exist_ok=True)

    def chat(self, messages: list[dict], *, json_mode: bool = False, rep: int = 0, tag: str = "") -> str:
        """Trả về nội dung text. `tag` chỉ để log, không vào khóa cache."""
        payload = {"model": self.model, "messages": messages, "temperature": self.temperature,
                   "seed": self.seed, "json": json_mode, "rep": rep, "max_tokens": self.max_tokens}
        key = hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        path = config.CACHE_DIR / key[:2] / f"{key}.json"
        rec = None
        if self.cache and path.exists():
            try:
                rec = json.loads(path.read_text(encoding="utf-8"))
            except ValueError:  # file hỏng (ghi dở) -> coi như chưa có cache
                rec = None
        if rec is not None:
            with self.usage._lock:
                self.usage.cached += 1
                self.usage.prompt_tokens += rec.get("prompt_tokens", 0)
                self.usage.completion_tokens += rec.get("completion_tokens", 0)
            return rec["content"]

        if self.guard is not None:
            reason = self.guard()
            if reason:
                from .stopping import StopRequested
                raise StopRequested(reason)
        t0 = time.time()
        if self.backend == "mock":
            content, pt, ct = _mock_reply(messages, json_mode), 0, 0
        else:
            content, pt, ct = self._call_openrouter(messages, json_mode)
        dt = time.time() - t0
        with self.usage._lock:
            self.usage.calls += 1
            self.usage.prompt_tokens += pt
            self.usage.completion_tokens += ct
            self.usage.real_prompt_tokens += pt
            self.usage.real_completion_tokens += ct
            self.usage.seconds += dt
        if self.cache and self.backend != "mock":
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_name(f".{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
            tmp.write_text(json.dumps({"content": content, "prompt_tokens": pt, "completion_tokens": ct,
                                       "model": self.model, "tag": tag, "ts": time.time()}, ensure_ascii=False),
                           encoding="utf-8")
            tmp.replace(path)  # ghi nguyên tử: nhiều luồng/tiến trình cùng khóa không làm hỏng file
        return content

    def _call_openrouter(self, messages, json_mode):
        key = os.getenv("OPENROUTER_API_KEY")
        if not key:
            raise AuthError("Chưa đặt OPENROUTER_API_KEY trong .env (hoặc export OPENROUTER_API_KEY=...), "
                            "hoặc dùng --backend mock")
        body = {"model": config.openrouter_model(self.model), "messages": messages,
                "temperature": self.temperature, "max_tokens": self.max_tokens}
        if self.seed is not None:
            body["seed"] = self.seed
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        req = urllib.request.Request(
            config.OPENROUTER_BASE_URL.rstrip("/") + "/chat/completions",
            data=json.dumps(body).encode(), method="POST",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        delay = 2.0
        for attempt in range(6):
            try:
                try:
                    with urllib.request.urlopen(req, timeout=600) as resp:
                        r = json.loads(resp.read().decode())
                except urllib.error.HTTPError as e:
                    detail = e.read().decode(errors="replace")[:500]
                    if e.code in (401, 402, 403):  # key sai / hết credit / bị chặn: thử lại vô ích
                        raise AuthError(f"OpenRouter HTTP {e.code}: {detail}") from None
                    if e.code == 400:  # request sai (vd vượt context): thử lại vô ích
                        raise RequestError(f"OpenRouter HTTP 400: {detail}") from None
                    raise RuntimeError(f"OpenRouter HTTP {e.code}: {detail}") from None
                if r.get("error") or not r.get("choices"):  # OpenRouter có thể trả 200 kèm trường error
                    raise RuntimeError(f"OpenRouter trả lỗi: {r.get('error') or r}")
                u = r.get("usage") or {}
                with self.usage._lock:
                    self.usage.served_models.add(r.get("model", "?"))
                content = r["choices"][0]["message"].get("content") or ""
                return content, u.get("prompt_tokens", 0), u.get("completion_tokens", 0)
            except (AuthError, RequestError):
                raise
            except Exception:  # rate limit 429 / 5xx / mạng
                if attempt == 5:
                    raise
                time.sleep(delay)
                delay = min(60, delay * 2)
        raise RuntimeError("unreachable")


class AuthError(RuntimeError):
    """Key OpenRouter thiếu / sai / hết credit."""


class RequestError(RuntimeError):
    """Request bị OpenRouter từ chối (HTTP 400)."""


def _mock_reply(messages: list[dict], json_mode: bool) -> str:
    """Trả lời giả để kiểm thử đường ống: JSON chọn ứng viên 0; còn lại trả về đúng định dạng nhưng nội dung rỗng."""
    if json_mode:
        return json.dumps({"ranking": [0, 1, 2], "new_name": None, "rationale": "mock"})
    sep = "#" * 26
    return f"{sep}\nmock/Path.java\n{sep}\npublic static void mock() {{}}\n{sep}\nvoid m() {{ mock(); }}\n{sep}"
