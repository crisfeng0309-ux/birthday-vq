"""Inline photos into a single self-contained HTML file (no server, no network).

Output: dist/生日快乐VQ.html — double-click to open, works offline, can be sent
as one file. src.html keeps working on its own via photos/ for quick edits.
"""
import base64
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GIFT = os.path.dirname(HERE)
SRC = os.path.join(GIFT, "src.html")
PHOTOS = os.path.join(GIFT, "photos")
DIST = os.path.join(os.path.dirname(GIFT), "dist")
OUT = os.path.join(DIST, "生日快乐VQ.html")

MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}


def main():
    html = open(SRC, encoding="utf-8").read()

    entries = []
    total = 0
    for name in sorted(os.listdir(PHOTOS)):
        ext = os.path.splitext(name)[1].lower()
        if ext not in MIME:
            continue
        raw = open(os.path.join(PHOTOS, name), "rb").read()
        total += len(raw)
        b64 = base64.b64encode(raw).decode("ascii")
        entries.append(f'  "{name}": "data:{MIME[ext]};base64,{b64}"')

    if not entries:
        sys.exit("no photos found")

    assets = "window.ASSETS = {\n" + ",\n".join(entries) + "\n};\n"

    needle = '<script>\n"use strict";'
    if html.count(needle) != 1:
        sys.exit(f"[FAIL] script anchor found {html.count(needle)} times")
    html = html.replace(needle, "<script>\n" + assets + '"use strict";')

    # 兜底：内联后除了 pSrc 的兜底分支，不该再有任何 "photos/xxx" 拼接
    leftovers = sorted(set(re.findall(r'"photos/[^"]+"|"photos/" \+', html)))
    if leftovers != ['"photos/" +']:
        sys.exit(f"[FAIL] unexpected photo refs: {leftovers}")

    os.makedirs(DIST, exist_ok=True)
    open(OUT, "w", encoding="utf-8", newline="\n").write(html)

    print(f"photos: {len(entries)} ({total / 1024:.0f} KB raw)")
    print(f"out:    {OUT}")
    print(f"size:   {os.path.getsize(OUT) / 1024 / 1024:.2f} MB")


if __name__ == "__main__":
    main()
