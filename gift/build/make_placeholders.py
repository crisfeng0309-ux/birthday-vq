"""Generate tasteful 'photo slot' placeholders for the gift site.

They are deliberately neutral (no fake people), sized 4:3, and labelled so the
owner clearly sees which slot is which until real photos are dropped in.
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "photos")
W, H = 1200, 900

FONT_DIR = r"C:\Windows\Fonts"


def font(name_list, size):
    for n in name_list:
        p = os.path.join(FONT_DIR, n)
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


SERIF = ["georgia.ttf", "times.ttf", "constan.ttf", "msyh.ttc"]
KAI = ["simkai.ttf", "STKAITI.TTF", "kaiti.ttc", "msyh.ttc"]

PALETTE = [
    ((26, 30, 66), (74, 58, 122), (255, 190, 214)),
    ((18, 34, 62), (40, 92, 122), (167, 219, 255)),
    ((36, 24, 58), (96, 58, 98), (255, 206, 170)),
    ((20, 40, 56), (60, 96, 110), (200, 240, 230)),
]


def bokeh_layer(seed, dark, mid, accent):
    layer = Image.new("RGB", (W, H), dark)
    d = ImageDraw.Draw(layer)
    for y in range(H):
        t = y / H
        r = int(dark[0] + (mid[0] - dark[0]) * t)
        g = int(dark[1] + (mid[1] - dark[1]) * t)
        b = int(dark[2] + (mid[2] - dark[2]) * t)
        d.line([(0, y), (W, y)], fill=(r, g, b))

    rnd = random.Random(seed)
    glows = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glows)
    for _ in range(7):
        cx = rnd.uniform(-0.15, 1.15) * W
        cy = rnd.uniform(-0.2, 1.2) * H
        rad = rnd.uniform(0.10, 0.42) * W
        a = rnd.uniform(0.12, 0.34)
        col = tuple(int(c * a) for c in accent)
        gd.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col)
    glows = glows.filter(ImageFilter.GaussianBlur(90))
    layer = Image.blend(layer, Image.new("RGB", (W, H), (0, 0, 0)), 0.0)
    base = layer.convert("RGB")
    out = Image.new("RGB", (W, H))
    out.paste(base)
    out = Image.blend(out, Image.blend(out, glows, 0.9), 0.55)

    # vignette
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-W * 0.25, -H * 0.3, W * 1.25, H * 1.3], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    dark_img = Image.new("RGB", (W, H), tuple(int(c * 0.55) for c in dark))
    return Image.composite(out, dark_img, vig).filter(ImageFilter.SMOOTH)


def slot(n, total=3, city=1, palette=0):
    dark, mid, accent = PALETTE[palette % len(PALETTE)]
    img = bokeh_layer(city * 17 + n, dark, mid, accent)
    d = ImageDraw.Draw(img, "RGBA")

    m = 46
    d.rectangle([m, m, W - m, H - m], outline=(255, 255, 255, 46), width=2)
    d.rectangle([m + 9, m + 9, W - m - 9, H - m - 9], outline=(255, 255, 255, 20), width=1)

    f_num = font(SERIF, 150)
    f_cn = font(KAI, 40)
    f_en = font(SERIF, 22)

    label = f"第 {city} 站"
    en = f"STATION {city:02d}  ·  PHOTO {n}"
    tip = "把这张照片换成你们的一张"

    def ctext(y, txt, f, fill):
        bb = d.textbbox((0, 0), txt, font=f)
        d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y), txt, font=f, fill=fill)

    ctext(H / 2 - 178, label, f_cn, (255, 246, 236, 216))
    ctext(H / 2 - 60, f"{n:02d}", f_num, (255, 236, 214, 150))
    ctext(H / 2 + 138, en, f_en, (255, 255, 255, 128))
    ctext(H / 2 + 186, tip, font(KAI, 30), (255, 255, 255, 92))

    # fine grain
    px = img.load()
    rnd = random.Random(n * 31 + city)
    for _ in range(9000):
        x = rnd.randrange(W)
        y = rnd.randrange(H)
        r, g, b = px[x, y]
        k = rnd.randint(-9, 9)
        px[x, y] = (max(0, min(255, r + k)), max(0, min(255, g + k)), max(0, min(255, b + k)))
    return img


def surprise():
    img = bokeh_layer(999, (28, 22, 48), (86, 48, 92), (255, 210, 170))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([46, 46, W - 46, H - 46], outline=(255, 255, 255, 46), width=2)
    f = font(KAI, 46)
    t = "这一张，等你亲手放进来"
    bb = d.textbbox((0, 0), t, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], H / 2 - 30), t, font=f, fill=(255, 248, 238, 190))
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for c in range(1, 11):
        for n in range(1, 4):
            name = f"s{c:02d}-{n}.jpg"
            slot(n, 3, c, c - 1).save(os.path.join(OUT, name), "JPEG", quality=88, optimize=True)
    surprise().save(os.path.join(OUT, "surprise.jpg"), "JPEG", quality=88, optimize=True)
    print("placeholders written to", OUT)
