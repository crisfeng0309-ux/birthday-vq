"""把卡通狗抠成透明贴纸（v2：按色相判背景，不再用泛洪）。

踩过的坑：这些狗的嘴/脸颊是**米色阴影**（r-b≈39~46），和蜜桃背景（r-b=60）
在「离背景色多远」这个判据上挨得太近，用距离阈值会把嘴啃掉（看起来像穿了模）。
改用色相 + 亮度：背景是「很亮的暖蜜桃」，r-b>45 且 r>238；
白色毛发 r-b≈10~20、米色阴影 r<238，都不会被误判。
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
    ("02-狗子九宫格.jpg", (470, 40, 800, 370), "dog-4.png"),
    ("02-狗子九宫格.jpg", (800, 40, 1130, 370), "dog-5.png"),
]

HUE_DIFF = 45     # r-b 超过它、且足够亮，就是蜜桃底
BRIGHT = 238
MAX_W = 300
MIN_AREA = 3000


def cut(path, box):
    im = Image.open(path).convert("RGB").crop(box)
    a = np.asarray(im).astype(np.int16)
    h, w, _ = a.shape

    is_bg = ((a[:, :, 0] - a[:, :, 2]) > HUE_DIFF) & (a[:, :, 0] > BRIGHT)
    fg = ~is_bg

    # 只留最大连通块，底纹碎块自然丢掉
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
        raise SystemExit(f"连通块太小（{best_n}），裁剪框可能没框到狗")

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
