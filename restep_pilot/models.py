"""Bảng model cho KB7 (đổi model): tên dùng trong lệnh, id gửi lên endpoint, giá, và khác biệt về tham số.

Vì sao cần file này:
  * `--max-usd` / `--total-usd` tính chi phí từ bảng giá. Model không có giá thì chi phí luôn bằng 0 và trần chi phí
    không bao giờ dừng lượt chạy (DAC_TA_THEO_CODE mục 9.6). `price()` ở đây là nguồn duy nhất cho llm.py và stopping.py.
  * Model suy luận (o-series) không nhận `temperature`, và token suy luận tính vào giới hạn đầu ra.
  * Model open-weight nhỏ có thể không có trên OpenRouter: cho phép trỏ sang endpoint tương thích OpenAI riêng
    (vLLM, Ollama, LM Studio) qua biến môi trường, không phải sửa mã.

Giá và id trong bảng là giá trị khởi tạo. TRƯỚC KHI CHẠY THẬT phải kiểm tra lại bằng
`python -m restep_pilot.check_model <model>` và bảng giá hiện hành; ghi đè bằng biến môi trường nếu khác:
    RESTEP_ROUTE_<KEY>   id gửi lên endpoint            (vd RESTEP_ROUTE_QWEN2_5_CODER_7B_INSTRUCT=qwen/qwen-2.5-coder-7b-instruct)
    RESTEP_PRICE_<KEY>   "giá_vào,giá_ra" USD / 1M token (vd RESTEP_PRICE_GPT_4O_2024_08_06=2.5,10)
    RESTEP_BASEURL_<KEY> endpoint riêng cho model này   (vd http://localhost:8000/v1)
    RESTEP_APIKEY_<KEY>  tên BIẾN môi trường chứa key cho endpoint riêng (không ghi key vào đây)
<KEY> = khóa model viết hoa, ký tự không phải chữ/số đổi thành "_".
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class ModelSpec:
    key: str                      # tên dùng trong --model, khóa cache, tên báo cáo
    route: str                    # id gửi lên endpoint
    price: tuple[float, float]    # USD / 1M token (vào, ra)
    reasoning: bool = False       # o-series: bỏ temperature và seed, nới giới hạn token đầu ra
    reasoning_effort: str | None = None
    out_token_factor: int = 1     # nhân vào max_tokens (token suy luận tính chung với token trả lời)
    json_mode: bool = True        # endpoint có nhận response_format=json_object không
    served_contains: str = ""     # S2.4: chuỗi phải có trong tên model API trả về
    base_url: str | None = None   # None = OpenRouter
    api_key_env: str = "OPENROUTER_API_KEY"
    free: bool = False            # chạy cục bộ, không tính tiền: cho phép giá 0
    note: str = ""


_REGISTRY: dict[str, ModelSpec] = {}
_ALIASES: dict[str, str] = {}


def _register(spec: ModelSpec, *aliases: str) -> None:
    _REGISTRY[spec.key] = spec
    for a in (spec.key, *aliases):
        _ALIASES[a.lower()] = spec.key


# Model gốc của mọi lượt chạy trước KB7. Không đổi key: khóa cache LLM chứa tên này.
_register(ModelSpec("gpt-4o-mini-2024-07-18", "openai/gpt-4o-mini-2024-07-18", (0.15, 0.60),
                    served_contains="gpt-4o-mini", note="model của paper gốc; mọi kết quả trước KB7"),
          "gpt-4o-mini")
_register(ModelSpec("gpt-4o-2024-08-06", "openai/gpt-4o-2024-08-06", (2.50, 10.00),
                    served_contains="gpt-4o", note="model mạnh hơn cùng họ"),
          "gpt-4o")
_register(ModelSpec("o3-mini-2025-01-31", "openai/o3-mini", (1.10, 4.40), reasoning=True,
                    reasoning_effort="medium", out_token_factor=4, served_contains="o3-mini",
                    note="model suy luận: không có temperature, BoN chỉ đa dạng nhờ không đặt seed"),
          "o3-mini")
_register(ModelSpec("qwen2.5-coder-7b-instruct", "qwen/qwen2.5-coder-7b-instruct", (0.03, 0.09),
                    json_mode=False, served_contains="qwen",
                    note="model open-weight nhỏ; id và giá trên OpenRouter phải kiểm tra lại, hoặc chạy cục bộ "
                         "qua RESTEP_BASEURL_QWEN2_5_CODER_7B_INSTRUCT"),
          "qwen2.5-coder-7b", "qwen-7b", "qwen2.5-coder-7B")

KB7_MODELS = ("qwen2.5-coder-7b-instruct", "gpt-4o-2024-08-06", "o3-mini-2025-01-31")
BASELINE_MODEL = "gpt-4o-mini-2024-07-18"


def env_key(model_key: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", model_key).strip("_").upper()


def resolve(name: str) -> str:
    """Bí danh -> khóa chuẩn. Tên lạ được giữ nguyên (vẫn chạy được, nhưng không có giá)."""
    return _ALIASES.get((name or "").lower(), name)


def _with_env(spec: ModelSpec) -> ModelSpec:
    k = env_key(spec.key)
    route = os.getenv(f"RESTEP_ROUTE_{k}")
    base = os.getenv(f"RESTEP_BASEURL_{k}")
    keyenv = os.getenv(f"RESTEP_APIKEY_{k}")
    price = os.getenv(f"RESTEP_PRICE_{k}")
    if route:
        spec = replace(spec, route=route)
    if base:
        # endpoint riêng: mặc định coi là chạy cục bộ, không tính tiền, trừ khi có RESTEP_PRICE_<KEY>
        spec = replace(spec, base_url=base, api_key_env=keyenv or spec.api_key_env, free=price is None,
                       price=(0.0, 0.0) if price is None else spec.price)
    if price:
        pi, po = (float(v) for v in price.split(","))
        spec = replace(spec, price=(pi, po), free=False)
    return spec


def get(name: str) -> ModelSpec | None:
    spec = _REGISTRY.get(resolve(name))
    return _with_env(spec) if spec else None


def all_specs() -> list[ModelSpec]:
    return [_with_env(s) for s in _REGISTRY.values()]


def price(model: str) -> tuple[float, float]:
    """USD / 1M token. Tra bảng model trước; không có thì rơi về config.PRICES theo chuỗi con dài nhất
    (hành vi cũ, để các lượt chạy trước KB7 tính chi phí y như trước)."""
    spec = get(model)
    if spec is not None:
        return spec.price
    from . import config
    return config.PRICES.get(model) or next(
        (v for k, v in sorted(config.PRICES.items(), key=lambda kv: -len(kv[0])) if k in model), (0.0, 0.0))


def is_priced(model: str) -> bool:
    spec = get(model)
    return bool(spec and spec.free) or any(price(model))


def route(model: str) -> str:
    """Id gửi lên endpoint. OPENROUTER_MODEL (ghi đè toàn cục, có từ trước) vẫn được ưu tiên."""
    from . import config
    spec = get(model)
    if os.getenv("OPENROUTER_MODEL"):
        return os.environ["OPENROUTER_MODEL"]
    return spec.route if spec else config.openrouter_model(model)


def endpoint(model: str) -> tuple[str, str]:
    """(base_url, tên biến môi trường chứa key)."""
    from . import config
    spec = get(model)
    if spec and spec.base_url:
        return spec.base_url, spec.api_key_env
    return config.OPENROUTER_BASE_URL, "OPENROUTER_API_KEY"


def request_body(model: str, messages: list[dict], *, temperature: float, seed: int | None, max_tokens: int,
                 json_mode: bool) -> dict:
    """Thân request chat/completions cho `model`. Với model ngoài bảng và với gpt-4o-mini, thân request giống hệt
    bản trước KB7 (cùng trường, cùng thứ tự)."""
    spec = get(model)
    body: dict = {"model": route(model), "messages": messages}
    if spec is not None and spec.reasoning:
        body["max_tokens"] = max_tokens * spec.out_token_factor
        if spec.reasoning_effort:
            body["reasoning"] = {"effort": spec.reasoning_effort}
    else:
        body["temperature"] = temperature
        body["max_tokens"] = max_tokens
        if seed is not None:
            body["seed"] = seed
    if json_mode and (spec is None or spec.json_mode):
        body["response_format"] = {"type": "json_object"}
    return body


def cache_extra(model: str) -> dict:
    """Trường thêm vào khóa cache LLM. Rỗng với model không suy luận, nên khóa cache cũ không đổi."""
    spec = get(model)
    if spec is not None and spec.reasoning and spec.reasoning_effort:
        return {"reasoning_effort": spec.reasoning_effort}
    return {}


def slug(model: str) -> str:
    """Tên ngắn dùng trong tên lượt chạy: kb7_<slug>_move."""
    k = resolve(model)
    for short, full in (("qwen7b", "qwen2.5-coder-7b-instruct"), ("gpt4o", "gpt-4o-2024-08-06"),
                        ("o3mini", "o3-mini-2025-01-31"), ("gpt4omini", "gpt-4o-mini-2024-07-18")):
        if k == full:
            return short
    return re.sub(r"[^a-z0-9]+", "", k.lower())
