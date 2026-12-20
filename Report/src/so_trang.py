#!/usr/bin/env python3
"""Điền số trang vào mục lục: đọc đích của các liên kết trong PDF lượt 1 rồi chèn vào tieuluan.html.
  python3 so_trang.py <pdf lượt 1> <tieuluan.html>      cần pymupdf"""
import re
import sys

import pymupdf

pdf, html = sys.argv[1:3]
doc = pymupdf.open(pdf)
t = open(html, encoding="utf-8").read()
i, j = t.index('<h1>Mục lục</h1>'), t.index('<!-- ================= CHƯƠNG 1')
names = doc.resolve_names()
n = 0


def chen(m):
    global n
    d = names.get(m[1])
    if not d:
        return m[0]
    n += 1
    return f'<a class="co-trang" href="#{m[1]}"><span class="nhan">{m[2]}</span><span class="cham"></span><span>{d["page"] + 1}</span></a>'


t = t[:i] + re.sub(r'<a href="#([^"]+)"[^>]*>(.*?)</a>', chen, t[i:j], flags=re.S) + t[j:]
open(html, "w", encoding="utf-8").write(t)
print(f"Đã điền {n} số trang")
sys.exit(0 if n else 1)
