"""Kiểm tra endpoint đang phục vụ model nào (tốn vài token):

    python3 -m restep_pilot.check_model                 # model mặc định (gpt-4o-mini-2024-07-18)
    python3 -m restep_pilot.check_model gpt-4o o3-mini  # một hay nhiều model trong bảng (KB7)
    python3 -m restep_pilot.check_model --kb7           # cả ba model của KB7

Phải chạy trước mỗi đợt KB7: id và giá trong restep_pilot/models.py chỉ là giá trị khởi tạo.
"""
import os
import sys

from . import config, models
from .llm import LLM

args = [a for a in sys.argv[1:] if not a.startswith("-")]
names = list(models.KB7_MODELS) if "--kb7" in sys.argv else (args or [config.DEFAULT_MODEL])
bad = 0
for name in names:
    model = models.resolve(name)
    spec = models.get(model)
    base, key_env = models.endpoint(model)
    k = os.getenv(key_env) or ""
    print(f"\n== {model}")
    print(f"  endpoint      = {base}")
    print(f"  id gửi lên    = {models.route(model)}")
    print(f"  {key_env} = {'(có, ' + str(len(k)) + ' ký tự)' if k else '(TRỐNG)'}")
    pi, po = models.price(model)
    print(f"  giá USD/1M    = vào {pi:g}, ra {po:g}" + ("  (KHÔNG có giá: trần chi phí vô hiệu)"
                                                         if not models.is_priced(model) else ""))
    # model suy luận cần dư token cho phần suy luận, nếu không sẽ trả về chuỗi rỗng
    llm = LLM(model=model, backend="openrouter", cache=False, max_tokens=64 if spec and spec.reasoning else 3)
    try:
        reply = llm.chat([{"role": "user", "content": "Say OK"}])
    except Exception as e:
        print("  LỖI:", type(e).__name__, str(e)[:300])
        bad += 1
        continue
    served = sorted(llm.usage.served_models)
    print("  reply:", reply.strip()[:40])
    print("  model thực tế do API trả về:", served)
    expect = spec.served_contains if spec else ""
    if served and expect and all(expect in m for m in served):
        print(f"  => ĐÚNG ({expect}).")
    elif expect:
        print(f"  => KHÔNG khớp {expect!r}: đừng chạy với endpoint này (S2.4 sẽ dừng lượt chạy).")
        bad += 1
    else:
        print("  => model ngoài bảng: không có chuỗi mong đợi để đối chiếu.")
sys.exit(1 if bad else 0)
