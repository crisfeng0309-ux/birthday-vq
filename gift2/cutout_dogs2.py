"""把新给的贵宾 / 柯基 / 金毛抠成透明贴纸（按「黑色描边」为界）。

这些图都是粗黑描边的扁平卡通，所以不靠颜色判背景：
1) 找出描边（很暗的像素）
2) 从画面四边泛洪「非描边」像素 —— 描边把狗整个圈起来，泛洪进不去
3) 没被泛洪到的 = 描边 + 狗内部 = 前景
4) 轮廓内部偶尔会框住一点底色花纹（比如两只耳朵之间），单独再削掉

好处：完全不看狗本身的颜色，金毛的橙黄不会被误当背景。
"""
import os
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
SRC = os.path.join(SITE, "素材", "小狗2")
OUT = os.path.join(HERE, "assets")
PREVIEW = os.path.join(SITE, "素材", "抠图预览-小狗2.png")

CROPS = [
    ("05-贵宾.jpg", (60, 90, 470, 480), "dog-6.png", True),
    ("06-柯基金毛.jpg", (140, 120, 470, 420), "dog-7.png", True),
    ("06-柯基金毛.jpg", (130, 530, 520, 938), "dog-8.png", False),
]

DARK = 80       # 三通道最大值小于它算描边
MAX_W = 300
MIN_AREA = 2500


def cut(path, box, clean_pattern=True):
    im = Image.open(path).convert("RGB").crop(box)
    a = np.asarray(im).astype(np.int16)
    h, w, _ = a.shape

    edges = np.concatenate([a[0, :, :], a[-1, :, :], a[:, 0, :], a[:, -1, :]], axis=0)
    bg = np.median(edges, axis=0)
    dist = np.abs(a - bg[None, None, :]).max(axis=2)

    outline = a.max(axis=2) < DARK
    # 描边可能有 1~2px 的断口（JPEG 压缩），先胀一圈再泛洪，免得漏进去
    outline_img = Image.fromarray((outline * 255).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(5))
    outline = np.asarray(outline_img) > 0
    free = ~outline

    visited = np.zeros((h, w), dtype=bool)
    dq = deque()

    def push(y, x):
        if 0 <= y < h and 0 <= x < w and free[y, x] and not visited[y, x]:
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

    # 轮廓里被框住的小块底色花纹：按「面积小」筛掉。
    # 不能用纯颜色判据——金毛的毛色和底纹几乎同色，会把整只狗挖空。
    pattern = (dist < 45) & (a[:, :, 2] < 178)
    cand = (fg & pattern) if clean_pattern else np.zeros((h, w), dtype=bool)
    seen2 = np.zeros((h, w), dtype=bool)
    for y0 in range(h):
        for x0 in range(w):
            if not cand[y0, x0] or seen2[y0, x0]:
                continue
            comp2 = []
            stack = [(y0, x0)]
            seen2[y0, x0] = True
            while stack:
                y, x = stack.pop()
                comp2.append((y, x))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and not seen2[ny, nx] and cand[ny, nx]:
                        seen2[ny, nx] = True
                        stack.append((ny, nx))
            if len(comp2) < 4000:
                for y, x in comp2:
                    fg[y, x] = False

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
        sys.exit(f"连通块太小（{best_n}）")

    alpha = np.zeros((h, w), dtype=np.uint8)
    for y, x in best:
        alpha[y, x] = 255

    al = Image.fromarray(alpha, "L").filter(ImageFilter.GaussianBlur(0.6))

    out = im.convert("RGBA")
    out.putalpha(al)
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    if out.width > MAX_W:
        out = out.resize((MAX_W, round(out.height * MAX_W / out.width)), Image.LANCZOS)
    return out


def main():
    outs = []
    for name, box, dst, clean in CROPS:
        img = cut(os.path.join(SRC, name), box, clean)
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
