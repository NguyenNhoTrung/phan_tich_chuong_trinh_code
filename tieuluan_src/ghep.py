#!/usr/bin/env python3
"""Ghép tieuluan_src/phan/*.html (theo thứ tự tên tệp) thành tieuluan_src/tieuluan.html và kiểm tra lỗi chéo giữa các phần.
  python3 tieuluan_src/ghep.py          ghép và kiểm tra
  python3 tieuluan_src/ghep.py --kiem   chỉ kiểm tra, không ghi tệp
Thoát với mã 1 nếu có lỗi. Chỉ dùng thư viện chuẩn."""
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sach(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip()


def kiem(parts):
    """parts: [(tên tệp, nội dung)]. Trả về danh sách lỗi, mỗi lỗi ghi tên tệp cần sửa."""
    loi, ids = [], {}
    for ten, s in parts:
        if re.search(r"^(<{7}|={7}|>{7})( |$)", s, re.M):
            loi.append(f"{ten}: còn dấu xung đột git")
        for i in re.findall(r'\bid="([^"]+)"', s):
            if i in ids:
                loi.append(f'{ten}: id="{i}" trùng với {ids[i]}')
            ids[i] = ten
    cap = {}
    for ten, s in parts:
        for c in re.findall(r'class="[tf]cap"[^>]*>(.*?)</p>', s, re.S):
            m = re.match(r"((?:Bảng|Hình) [\dA-C]+\.\d+[a-z]?)\.", sach(c))
            if m:
                if m[1] in cap:
                    loi.append(f"{ten}: {m[1]} trùng số với {cap[m[1]]}")
                cap[m[1]] = ten
    toan = "".join(s for _, s in parts)
    dau = {i: sach(t) for i, t in re.findall(r'<h[1-3][^>]*\bid="([^"]+)"[^>]*>(.*?)</h[1-3]>', toan, re.S)}
    tltk = {int(n) for n in re.findall(r"\[(\d+)\]", sach(toan[toan.index('id="refs"'):toan.index('id="appB"')]))}
    trong_dm = set()
    for ten, s in parts:
        for i, t in re.findall(r'<a href="#([^"]+)"[^>]*>(.*?)</a>', s, re.S):
            t = sach(t)
            if i not in ids:
                loi.append(f"{ten}: liên kết #{i} không có đích")
            elif i in dau and re.match(r"(\d|Chương|Phụ lục)", t) and not dau[i].startswith(t):
                loi.append(f'{ten}: mục lục ghi "{t}", tiêu đề ở {ids[i]} là "{dau[i]}"')
            m = re.match(r"(?:Bảng|Hình) [\dA-C]+\.\d+[a-z]?", t)
            if m:
                trong_dm.add(m[0])
        # không cho \d đứng sau để "Bảng 5.1" không bắt nhầm "Bảng 5.13"
        for r in sorted(set(re.findall(r"(?:Bảng|Hình) [\dA-C]+\.\d+[a-z]?(?![\w])", sach(s)))):
            if r not in cap:
                loi.append(f"{ten}: nhắc {r} nhưng không có bảng/hình này")
        for nhom in re.findall(r"\[(\d+(?:\s*[,–-]\s*\d+)*)\]", re.sub(r"(?s)<(style|svg|code).*?</\1>", "", s)):
            for n in map(int, re.findall(r"\d+", nhom)):
                if n not in tltk:
                    loi.append(f"{ten}: trích dẫn [{n}] không có trong danh mục tài liệu")
    for c in sorted(set(cap) - trong_dm):
        loi.append(f"{cap[c]}: {c} chưa có trong danh mục bảng/hình")
    for the in ("section", "table", "p", "ul", "ol", "li", "tr"):
        a, b = len(re.findall(rf"<{the}[ >]", toan)), toan.count(f"</{the}>")
        if a != b:
            loi.append(f"thẻ <{the}>: mở {a}, đóng {b}")
    return loi


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mặc định không in được tiếng Việt
    parts = [(f.name, f.read_bytes().decode("utf-8")) for f in sorted((HERE / "phan").glob("*.html"))]
    loi = kiem(parts)
    if "--kiem" not in sys.argv:
        (HERE / "tieuluan.html").write_bytes("".join(s for _, s in parts).encode("utf-8"))
        print(f"Đã ghép {len(parts)} phần vào tieuluan_src/tieuluan.html")
    for x in loi:
        print("LỖI", x)
    print("Không có lỗi" if not loi else f"{len(loi)} lỗi")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
