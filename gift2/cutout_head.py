"""把「大头照贴纸」抠成透明 PNG。

原图是白底贴纸：白边 + 紫色亮片星星 + 右下角有水印。
做法：白色泛洪（从四边出发）→ 只保留最大连通块（头 + 苹果）→
再把右下角水印区抹掉 → 收边羽化 → 裁到内容 → 缩到 360 宽。
星星会跟着白底一起被去掉，这里只要那颗头。
"""
import os
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
SRC = os.path.join(SITE, "素材", "玉桂狗", "04-大头照.jpg")
OUT = os.path.join(HERE, "assets", "head.png")
PREVIEW = os.path.join(SITE, "素材", "抠图预览-大头照.png")

WHITE = 244       # 三通道都大于它算白底
MAX_W = 420


def main():
    im = Image.open(SRC).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    h, w, _ = a.shape

    is_white = (a[:, :, 0] > WHITE) & (a[:, :, 1] > WHITE) & (a[:, :, 2] > WHITE)

    visited = np.zeros((h, w), dtype=bool)
    dq = deque()

    def push(y, x):
        if 0 <= y < h and 0 <= x < w and is_white[y, x] and not visited[y, x]:
            visited[y, x] = True
            dq.append((y, x))

    for x in range(w):
        push(0, x); push(h - 1, x)
    for y in range(h):
        push(y, 0); push(y, w - 1)
    while dq:
        y, x = dq.popleft()
        push(y + 1, x); push(y - 1, x); push(y, x + 1); push(y, x - 1)

    alpha = np.where(visited, 0, 255).astype(np.uint8)

    # 只留最大连通块（头 + 苹果），星星和零碎都不要
    seen = np.zeros((h, w), dtype=bool)
    best, best_n = [], 0
    for y0 in range(0, h, 2):
        for x0 in range(0, w, 2):
            if alpha[y0, x0] == 0 or seen[y0, x0]:
                continue
            comp = []
            stack = [(y0, x0)]
            seen[y0, x0] = True
            while stack:
                y, x = stack.pop()
                comp.append((y, x))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and alpha[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
            if len(comp) > best_n:
                best, best_n = comp, len(comp)

    keep = np.zeros((h, w), dtype=np.uint8)
    for y, x in best:
        keep[y, x] = 255
    alpha = keep

    # 右下角水印，直接抹掉
    alpha[int(h * 0.90):, int(w * 0.72):] = 0

    al = Image.fromarray(alpha, "L")
    al = al.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))

    out = im.convert("RGBA")
    out.putalpha(al)
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    if out.width > MAX_W:
        out = out.resize((MAX_W, round(out.height * MAX_W / out.width)), Image.LANCZOS)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT, "PNG", optimize=True)
    print(f"head.png {out.size[0]}x{out.size[1]} {os.path.getsize(OUT)/1024:.0f} KB")

    # 深色背景预览
    pad = 40
    canvas = Image.new("RGB", (out.width + pad * 2, out.height + pad * 2), (12, 14, 28))
    canvas.paste(out, (pad, pad), out)
    canvas.save(PREVIEW)
    print("preview:", PREVIEW)


if __name__ == "__main__":
    main()
