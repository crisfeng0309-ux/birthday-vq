"""把玉桂狗图抠成透明底 PNG，供页面当贴纸用。

背景是浅蓝渐变 + 底部一点投影，用「按行取边缘背景色 + 从四边泛洪」抠图：
- 逐行以左右边缘的均值作为该行背景色，能扛住上下渐变
- 只从画布四边泛洪，所以角色内部的白色不会被误杀（轮廓是连续的棕色线）

同时输出一张深色背景的合成预览，方便肉眼检查边缘。
"""
import os
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
SRC = os.path.join(SITE, "素材", "玉桂狗")
OUT = os.path.join(HERE, "assets")
PREVIEW = os.path.join(SITE, "素材", "抠图预览.png")

THRESHOLD = 20      # 与背景色的最大通道差，小于它算背景
MAX_W = 360         # 输出宽度（页面上最大也就显示 ~110px，留 3 倍余量）


def cut(path, threshold=THRESHOLD):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    h, w, _ = a.shape

    left = a[:, :5, :].mean(axis=1)          # (h, 3)
    right = a[:, -5:, :].mean(axis=1)
    bg = (left + right) / 2.0
    diff = np.abs(a - bg[:, None, :]).max(axis=2)
    bluish = (a[:, :, 2] - a[:, :, 0]) > 12   # 脚下那片淡蓝投影
    is_bg = (diff < threshold) | bluish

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

    alpha = np.where(visited, 0, 255).astype(np.uint8)

    # 去掉孤立的小碎块（比如原图边上一条浅蓝笔迹）
    keep = np.zeros_like(alpha)
    seen = np.zeros((h, w), dtype=bool)
    for y0 in range(h):
        for x0 in range(w):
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
            if len(comp) >= 400:
                for y, x in comp:
                    keep[y, x] = 255
    alpha = keep

    al = Image.fromarray(alpha, "L")
    al = al.filter(ImageFilter.MinFilter(3))      # 收 1px，去掉 JPEG 边缘彩边
    al = al.filter(ImageFilter.GaussianBlur(1.1))  # 羽化

    out = im.convert("RGBA")
    out.putalpha(al)
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)

    if out.width > MAX_W:
        r = MAX_W / out.width
        out = out.resize((MAX_W, round(out.height * r)), Image.LANCZOS)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    names = ["01-挥手.jpg", "02-眯眼.jpg", "03-招手.jpg"]
    outs = []
    for i, name in enumerate(names, start=1):
        path = os.path.join(SRC, name)
        if not os.path.exists(path):
            raise SystemExit(f"缺少素材：{path}")
        img = cut(path)
        dst = os.path.join(OUT, f"cinnamo-{i}.png")
        img.save(dst, "PNG", optimize=True)
        outs.append(img)
        print(f"cinnamo-{i}.png  {img.size[0]}x{img.size[1]}  {os.path.getsize(dst)/1024:.0f} KB")

    # 深色背景合成预览，检查边缘有没有残留蓝边
    pad = 40
    total_w = sum(o.width for o in outs) + pad * (len(outs) + 1)
    total_h = max(o.height for o in outs) + pad * 2
    canvas = Image.new("RGB", (total_w, total_h), (12, 14, 28))
    x = pad
    for o in outs:
        canvas.paste(o, (x, (total_h - o.height) // 2), o)
        x += o.width + pad
    canvas.save(PREVIEW)
    print("preview:", PREVIEW)


if __name__ == "__main__":
    main()
