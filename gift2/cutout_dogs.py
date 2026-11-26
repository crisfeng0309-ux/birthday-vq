"""从两张卡通狗图里抠出三只，做成透明贴纸。

背景是蜜桃色 + 铜钱/小花底纹，所以不用「颜色等于背景」判据，
而是判「离背景色够远」→ 只保留最大连通块（狗本体），
底纹那些小图形自然被丢掉。

裁剪框是照着原图目测给的，改版式时改这里。
"""
import os
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
SRC = os.path.join(SITE, "素材", "小狗")
OUT = os.path.join(HERE, "assets")
PREVIEW = os.path.join(SITE, "素材", "抠图预览-小狗.png")

# (源文件, 裁剪框(left, top, right, bottom), 输出名)
CROPS = [
    ("01-西高地.jpg", (470, 30, 810, 360), "dog-1.png"),
    ("02-狗子九宫格.jpg", (130, 40, 440, 370), "dog-2.png"),
    ("02-狗子九宫格.jpg", (140, 930, 470, 1270), "dog-3.png"),
    # 第一排另外两只白色毛球，当萨摩耶用
    ("02-狗子九宫格.jpg", (470, 40, 800, 370), "dog-4.png"),
    ("02-狗子九宫格.jpg", (800, 40, 1130, 370), "dog-5.png"),
]

BG_TOL = 34      # 离背景色多远算前景
MAX_W = 300
MIN_AREA = 3000  # 小于它算底纹碎块


def cut(path, box):
    im = Image.open(path).convert("RGB").crop(box)
    a = np.asarray(im).astype(np.int16)
    h, w, _ = a.shape

    # 用四边一圈的中位数当背景色
    edges = np.concatenate([a[0, :, :], a[-1, :, :], a[:, 0, :], a[:, -1, :]], axis=0)
    bg = np.median(edges, axis=0)
    dist = np.abs(a - bg[None, None, :]).max(axis=2)
    fg = dist > BG_TOL

    # 只留最大连通块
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

    if best_n < MIN_AREA:
        raise SystemExit(f"连通块太小（{best_n}），可能裁剪框没框到狗")

    alpha = np.zeros((h, w), dtype=np.uint8)
    for y, x in best:
        alpha[y, x] = 255

    al = Image.fromarray(alpha, "L")
    al = al.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))

    out = im.convert("RGBA")
    out.putalpha(al)
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    if out.width > MAX_W:
        out = out.resize((MAX_W, round(out.height * MAX_W / out.width)), Image.LANCZOS)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    outs = []
    for name, box, dst in CROPS:
        img = cut(os.path.join(SRC, name), box)
        img.save(os.path.join(OUT, dst), "PNG", optimize=True)
        outs.append(img)
        print(dst, img.size, f"{os.path.getsize(os.path.join(OUT, dst))/1024:.0f} KB")

    pad = 40
    tw = sum(o.width for o in outs) + pad * (len(outs) + 1)
    th = max(o.height for o in outs) + pad * 2
    canvas = Image.new("RGB", (tw, th), (12, 14, 28))
    x = pad
    for o in outs:
        canvas.paste(o, (x, (th - o.height) // 2), o)
        x += o.width + pad
    canvas.save(PREVIEW)
    print("preview:", PREVIEW)


if __name__ == "__main__":
    main()
