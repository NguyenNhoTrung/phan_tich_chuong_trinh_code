"""Gửi đề bài KB11 cho một model và lưu câu trả lời. Chỉ cần Python 3, chạy trong folder de_bai_200_bai.

    export BASE_URL=https://openrouter.ai/api/v1 MODEL=openai/gpt-4o-2024-08-06 API_KEY=...
    python3 chay.py --thu 3     # thử 3 đề đầu
    python3 chay.py             # đợt 1: 400 đề
    python3 chay.py --dot2      # đợt 2: các đề trong de_bai/C2/

Đề đã có câu trả lời được bỏ qua, nên bị ngắt thì chạy lại đúng lệnh cũ.
Tùy chọn: --bo seed,temperature,response_format khi model không nhận tham số đó;
          --nha-cung-cap <tên> để cố định nhà cung cấp trên OpenRouter.
"""
import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

GOI = Path(__file__).resolve().parent


def goi_model(body):
    req = urllib.request.Request(
        os.environ["BASE_URL"].rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("API_KEY", "")})
    for lan in range(4):
        try:
            with urllib.request.urlopen(req, timeout=600) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or lan == 3:
                raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}")
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if lan == 3:
                raise
        time.sleep(5 * 2 ** lan)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dot2", action="store_true", help="chạy các đề trong de_bai/C2/")
    ap.add_argument("--thu", type=int, help="chỉ chạy N đề đầu")
    ap.add_argument("--bo", default="", help="tham số không gửi, cách nhau bằng dấu phẩy")
    ap.add_argument("--nha-cung-cap", help="cố định nhà cung cấp trên OpenRouter")
    a = ap.parse_args()
    for v in ("BASE_URL", "MODEL"):
        if not os.environ.get(v):
            sys.exit(f"chưa đặt biến môi trường {v}")
    if a.dot2:
        rows = [{"so": f.stem, "nhanh": "C2", "de_bai": f"de_bai/C2/{f.name}", "tra_loi": f"tra_loi/C2/{f.name}",
                 "json_mode": "khong"} for f in sorted((GOI / "de_bai" / "C2").glob("[0-9]*.txt"))]
        if not rows:
            sys.exit("de_bai/C2/ chưa có đề: chạy kb11_cham.py dot2 trước (HUONG_DAN_CHAY.md mục 8)")
    else:
        with (GOI / "danh_sach.csv").open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
    rows = rows[:a.thu] if a.thu else rows
    system = (GOI / "de_bai" / "C" / "SYSTEM.txt").read_text(encoding="utf-8")
    cau_hinh = {"temperature": 0, "seed": 7, "max_tokens": 4096}
    bo = {t.strip() for t in a.bo.split(",") if t.strip()}
    cau_hinh = {k: v for k, v in cau_hinh.items() if k not in bo}
    if a.nha_cung_cap:
        cau_hinh["provider"] = {"order": [a.nha_cung_cap], "allow_fallbacks": False}

    info = GOI / "tra_loi" / "THONG_TIN_MODEL.txt"
    info.parent.mkdir(parents=True, exist_ok=True)
    with info.open("a", encoding="utf-8") as fh:
        fh.write(f"{time.strftime('%Y-%m-%d %H:%M')} | model {os.environ['MODEL']} | {os.environ['BASE_URL']} | "
                 f"{'đợt 2' if a.dot2 else 'đợt 1'} | {json.dumps(cau_hinh)} | bỏ: {','.join(sorted(bo)) or 'không'}\n")

    loi, vao, ra, phuc_vu = [], 0, 0, set()
    for i, r in enumerate(rows, 1):
        out = GOI / r["tra_loi"]
        if out.exists():
            continue
        msgs = [{"role": "user", "content": (GOI / r["de_bai"]).read_text(encoding="utf-8")}]
        body = {"model": os.environ["MODEL"], **cau_hinh}
        if r["json_mode"] == "co":
            msgs.insert(0, {"role": "system", "content": system})
            if "response_format" not in bo:
                body["response_format"] = {"type": "json_object"}
        body["messages"] = msgs
        try:
            js = goi_model(body)
            text = js["choices"][0]["message"]["content"]
            if not text:
                raise ValueError("câu trả lời rỗng")
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(text, encoding="utf-8")
            u = js.get("usage") or {}
            vao, ra = vao + (u.get("prompt_tokens") or 0), ra + (u.get("completion_tokens") or 0)
            phuc_vu.add(f"{js.get('model')} / {js.get('provider', '?')}")
            print(f"[{i}/{len(rows)}] xong {r['nhanh']} {r['so']}", flush=True)
        except Exception as e:  # noqa: BLE001
            loi.append([r["so"], r["nhanh"], str(e)[:300]])
            print(f"[{i}/{len(rows)}] LỖI {r['nhanh']} {r['so']} {e}", flush=True)
    with (GOI / "tra_loi" / "loi.csv").open("w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows([["so", "nhanh", "loi"], *loi])
    with info.open("a", encoding="utf-8") as fh:
        fh.write(f"  kết thúc {time.strftime('%Y-%m-%d %H:%M')} | token vào {vao}, ra {ra} | phục vụ bởi: "
                 f"{'; '.join(sorted(phuc_vu)) or 'không có lời gọi mới'}\n")
    du = sum((GOI / r["tra_loi"]).exists() for r in rows)
    print(f"Có {du}/{len(rows)} câu trả lời, {len(loi)} lỗi. Token vào {vao}, ra {ra}.")
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    main()
