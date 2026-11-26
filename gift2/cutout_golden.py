"""单独抠金毛（dog-8.png）。

金毛的毛色和底纹几乎是同一个暖橙，靠颜色判背景会把整只狗挖空；
靠描边判背景又因为描边有断口而漏进去。所以用：
距离判背景 + 最大连通块 + 形态学闭运算（补掉边上被啃出来的小缺口）。
"""
import os
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
SRC = os.path.join(SITE, "素材", "小狗2", "06-柯基金毛.jpg")
OUT = os.path.join(HERE, "assets", "dog-8.png")

BOX = (130, 530, 520, 930)
TOL = 26
MAX_W = 300


def main():
    im = Image.open(SRC).convert("RGB").crop(BOX)
    a = np.asarray(im).astype(np.int16)
    h, w, _ = a.shape

    edges = np.concatenate([a[0, :, :], a[-1, :, :], a[:, 0, :], a[:, -1, :]], axis=0)
    bg = np.median(edges, axis=0)
    is_bg = np.abs(a - bg[None, None, :]).max(axis=2) < TOL

    visited = np.zeros((h, w), dtype=bool)
    dq = deque()

    def push(y, x):
        if 0 <= y < h and 0 <= x < w and is_bg[y, x] and not visited[y, x]:
            visited[y, x] = True
            dq.append((y, x))

    for x in range(w):
        push(0, x)
        push(h - 1, x)
    for y in range(h):
        push(y, 0)
        push(y, w - 1)
    while dq:
        y, x = dq.popleft()
        push(y + 1, x)
        push(y - 1, x)
        push(y, x + 1)
        push(y, x - 1)

    fg = ~visited

    # 最大连通块
    seen = np.zeros((h, w), dtype=bool)
    best, best_n = [], 0
    for y0 in range(0, h, 2):
        for x0 in range(0, w, 2):
            if not fg[y0, x0] or seen[y0, x0]:
                continue
            comp = []
            stack = [(y0, x0)]
            seen[y0, x0] = True
            while stack:
                y, x = stack.pop()
                comp.append((y, x))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and fg[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
            if len(comp) > best_n:
                best, best_n = comp, len(comp)

    if best_n < 2000:
        sys.exit("连通块太小")

    alpha = np.zeros((h, w), dtype=np.uint8)
    for y, x in best:
        alpha[y, x] = 255

    # 闭运算：先胀后缩，补掉轮廓上被底纹啃出来的小豁口
    mask = Image.fromarray(alpha, "L").filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
    mask = mask.filter(ImageFilter.GaussianBlur(0.6))

    out = im.convert("RGBA")
    out.putalpha(mask)
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    if out.width > MAX_W:
        out = out.resize((MAX_W, round(out.height * MAX_W / out.width)), Image.LANCZOS)
    out.save(OUT, "PNG", optimize=True)
    print("dog-8.png", out.size, f"{os.path.getsize(OUT)/1024:.0f} KB")

    pad = 40
    canvas = Image.new("RGB", (out.width + pad * 2, out.height + pad * 2), (12, 14, 28))
    canvas.paste(out, (pad, pad), out)
    canvas.save(os.path.join(SITE, "素材", "抠图预览-金毛.png"))


if __name__ == "__main__":
    main()
