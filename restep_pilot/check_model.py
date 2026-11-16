"""Kiểm tra OpenRouter đang phục vụ model nào (tốn ~3 token):  python3 -m restep_pilot.check_model"""
import os
import sys

from . import config
from .llm import LLM

print("backend: openrouter")
print(f"  OPENROUTER_BASE_URL = {config.OPENROUTER_BASE_URL}")
print(f"  model gửi lên = {config.openrouter_model(config.DEFAULT_MODEL)}")
k = os.getenv("OPENROUTER_API_KEY") or ""
print(f"  OPENROUTER_API_KEY = {'(có, ' + str(len(k)) + ' ký tự)' if k else '(TRỐNG)'}")

llm = LLM(backend="openrouter", cache=False, max_tokens=3)
try:
    reply = llm.chat([{"role": "user", "content": "Say OK"}])
except Exception as e:
    print("LỖI:", type(e).__name__, str(e)[:300])
    sys.exit(1)
served = sorted(llm.usage.served_models)
print("reply:", reply)
print("model thực tế do API trả về:", served)
if served and all("gpt-4o-mini" in m for m in served):
    print("=> ĐÚNG gpt-4o-mini." + ("" if any("2024-07-18" in m for m in served)
                                   else " Lưu ý: phiên bản khác snapshot 2024-07-18 của paper."))
else:
    print("=> KHÔNG phải gpt-4o-mini, đừng chạy pilot với endpoint này.")
