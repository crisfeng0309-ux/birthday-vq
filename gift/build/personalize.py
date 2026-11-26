"""Personalise the Starry Birthday template.

Every replacement is asserted, so a template change fails loudly instead of
silently producing a half-edited page. Always regenerates src.html from
build/src.orig.html, and takes all copy from gift/content.json.
"""
import glob
import json
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
GIFT = os.path.dirname(HERE)
SRC_ORIG = os.path.join(HERE, "src.orig.html")
SRC = os.path.join(GIFT, "src.html")
CONTENT = os.path.join(GIFT, "content.json")
PHOTOS = os.path.join(GIFT, "photos")

CONTENT_DATA = json.load(open(CONTENT, encoding="utf-8"))
NAME = CONTENT_DATA["name"]
BDAY = CONTENT_DATA["bday"]
BDAY_NUM = CONTENT_DATA["bdayNum"]
BIRTH_YEAR = CONTENT_DATA["birthYear"]

EDITS = [
    # ---------- head ----------
    (
        "<title>Starry Birthday · 生日礼物网页模板</title>",
        f"<title>生日快乐，{NAME} 🎂</title>",
    ),
    (
        '<meta name="description" content="Starry Birthday · 用雪花解锁城市、收集回忆的生日礼物网页模板（生日祝福互动页）">',
        f'<meta name="description" content="给{NAME}的 {BDAY_NUM} 岁生日礼物：一起收雪花、点亮十座城、看一场烟花。">',
    ),
    # ---------- 开场 ----------
    (
        '<h1 class="round" data-tk="intro.title">世界是一个值得探索的牡蛎</h1>',
        f'<h1 class="round" data-tk="intro.title">生日快乐，{NAME}</h1>',
    ),
    ('<span data-tk="intro.year">20XX</span>',
     f'<span data-tk="intro.year">{BIRTH_YEAR}</span>'),
    ('<span data-tk="intro.years">第 N 年</span>',
     f'<span data-tk="intro.years">第 {BDAY_NUM} 年</span>'),
    (
        'data-tk="intro.tip">生日礼物 🎂 · 10 座城，30 朵雪花❄️</p>',
        f'data-tk="intro.tip">{NAME} 的 {BDAY_NUM} 岁 🎂 · 10 座城，30 朵雪花 ❄️</p>',
    ),
    # ---------- 大雪花里的那张 ----------
    (
        'data-tk="gift.cap">这朵雪花里，藏着一张照片和一段话。</p>',
        'data-tk="gift.cap">这一朵，是我藏得最深的一张。</p>',
    ),
    # ---------- 终章 ----------
    (
        'data-tk="fin.bless">生日快乐 🎂</p>',
        f'data-tk="fin.bless">生日快乐，{NAME} 🎂</p>',
    ),
    (
        '<span data-tk="fin.sign">示例署名 · 20XX.XX.XX</span>',
        f'<span data-tk="fin.sign">{BDAY} · 你的{BDAY_NUM}岁</span>',
    ),
    # ---------- 二十岁 ----------
    ('<p class="f30-date" data-tk="f30.date">20XX · XX · XX</p>',
     f'<p class="f30-date" data-tk="f30.date">{BDAY}</p>'),
    ('<div class="f30-num" aria-label="三十岁"><span>30</span></div>',
     f'<div class="f30-num" aria-label="{BDAY_NUM}岁"><span>{BDAY_NUM}</span></div>'),
    (
        """    <ul class="f30-lines">
      <li data-tk="f30.l1">希望你今后依然漂亮生动</li>
      <li data-tk="f30.l2">依然能做自己喜欢的事情，去自己想去的地方</li>
      <li data-tk="f30.l3">希望我们能一起去更多的地方，探索更大的世界</li>
      <li data-tk="f30.l4">我会一直陪着你</li>
    </ul>""",
        f"""    <ul class="f30-lines">
      <li data-tk="f30.l1">{BDAY_NUM} 岁生日快乐，{NAME}！❤️</li>
      <li data-tk="f30.l2">愿你新的一岁依然自由、勇敢、快乐</li>
      <li data-tk="f30.l3">去看更大的世界，成为自己喜欢的模样</li>
      <li data-tk="f30.l4">变成更好的自己</li>
      <li data-tk="f30.l5">Happy Birthday!<br>May all good things come to you!</li>
    </ul>""",
    ),
    ('<p class="f30-sign" data-tk="f30.sign">示例署名</p>',
     '<p class="f30-sign" data-tk="f30.sign">—— 爱你的我</p>'),
    # ---------- 最后一站前的“闸门”（模板这里是占位文案） ----------
    (
        """const CITY_GATE = {
  8: {
    tag: "解 锁 之 前",
    title: "这一页，建议一个人看",
    body: "这里放一段你写给对方的话。\\n\\n准备好了，就点下面。",
    ok: "好，打开它",
    cancel: "等一下，先不看"
  }
};""",
        """const CITY_GATE = {
  9: {
    tag: "解 锁 之 前",
    title: "最后一站，慢一点",
    body: "这一段我写得很慢。\\n\\n你也慢慢看，不着急。",
    ok: "好，我准备好了",
    cancel: "等一下，先不看"
  }
};""",
    ),
    # ---------- 祝福语在烟花底下也要读得清 ----------
    (
        ".f30-inner{position:relative;text-align:center;max-width:560px;z-index:1}",
        ".f30-inner{position:relative;text-align:center;max-width:560px;z-index:1}\n"
        "/* 烟花在背后炸的时候，祝福语底下垫一层很淡的暗色，保证读得清 */\n"
        ".f30-inner::before{content:\"\";position:absolute;inset:-9% -16%;z-index:-1;pointer-events:none;\n"
        "  background:radial-gradient(closest-side, rgba(3,4,10,.78), rgba(3,4,10,.42) 56%, rgba(3,4,10,0) 82%)}",
    ),
    (
        """  letter-spacing:.1em;color:rgba(247,243,255,.68);opacity:0;
  font-family:"Kaiti SC","STKaiti","KaiTi",serif;""",
        """  letter-spacing:.08em;color:rgba(250,246,255,.9);opacity:0;
  text-shadow:0 2px 16px rgba(0,0,0,.62);
  font-family:"Kaiti SC","STKaiti","KaiTi",serif;""",
    ),
    # ---------- 第 5 行祝福也要出场（模板只写了 4 行） ----------
    (
        ".fin30.show .f30-lines li:nth-child(4){animation:f30Up .85s cubic-bezier(.16,1,.3,1) 1.46s both}",
        ".fin30.show .f30-lines li:nth-child(4){animation:f30Up .85s cubic-bezier(.16,1,.3,1) 1.46s both}\n"
        ".fin30.show .f30-lines li:nth-child(5){animation:f30Up .85s cubic-bezier(.16,1,.3,1) 1.63s both}",
    ),
    # ---------- 注释里的“三十岁” ----------
    ("/* ---------- 结尾 B · 三十岁 ---------- */", "/* ---------- 结尾 B · 二十岁 ---------- */"),
    ("/* 三十岁的烟花 */", "/* 二十岁的烟花 */"),
    ("<!-- ============ 结尾 B · 三十岁 ============ -->",
     "<!-- ============ 结尾 B · 二十岁 ============ -->"),
    ("   7.5 结尾：所有照片走一遍 → 三十岁", "   7.5 结尾：所有照片走一遍 → 二十岁"),
    # ---------- 图片可以内联（单文件版用） ----------
    # 模板里有三处直接拼 "photos/" 而不走 pSrc()，单文件版会碎图，逐处改掉
    ('const pSrc = (f) => "photos/" + f;',
     'const pSrc = (f) => (window.ASSETS && window.ASSETS[f]) || ("photos/" + f);'),
    ('lbImg.src = "photos/" + ph.f;', 'lbImg.src = pSrc(ph.f);'),
    ('alImg.src = "photos/" + ph.f;', 'alImg.src = pSrc(ph.f);'),
    ('img.src = ph.stk ? ("stickers/" + ph.stk) : ("photos/" + ph.f);',
     'img.src = ph.stk ? ("stickers/" + ph.stk) : pSrc(ph.f);'),
]


def js(s):
    return json.dumps(s, ensure_ascii=False)


def station_photos(idx):
    """真实存在的照片文件（按 s01-1.jpg 顺序），没有就是空列表。"""
    files = sorted(glob.glob(os.path.join(PHOTOS, f"s{idx:02d}-*.jpg")))
    return [os.path.basename(f) for f in files]


def render_cities():
    out = ["const CITIES = ["]
    for i, st in enumerate(CONTENT_DATA["stations"], start=1):
        files = station_photos(i)
        out.append("  {")
        out.append(f'    slug: "c{i:02d}", name: {js(st["name"])}, emoji: {js(st["emoji"])}, '
                   f'date: {js(st["date"])}, need: {st["need"]},')
        out.append(f'    sub: {js(st["sub"])},')
        out.append(f'    note: {js(st["note"])},')
        out.append("    photos: [")
        for k, f in enumerate(files):
            comma = "," if k < len(files) - 1 else ""
            out.append(f'      {{ f: {js(f)} }}{comma}')
        out.append("    ],")
        out.append("    cards: []")
        out.append("  }" + ("," if i < len(CONTENT_DATA["stations"]) else ""))
    out.append("];")
    return "\n".join(out)


def render_notes():
    out = ["const EXTRA_NOTES = ["]
    notes = CONTENT_DATA["notes"]
    for i, n in enumerate(notes):
        comma = "," if i < len(notes) - 1 else ""
        out.append(f'  {{ at: {n["at"]}, t: {js(n["t"])} }}{comma}')
    out.append("];")
    return "\n".join(out)


def sub_once(text, old, new, label):
    if text.count(old) != 1:
        raise SystemExit(f"[FAIL] {label}: expected 1 match, got {text.count(old)}")
    return text.replace(old, new)


def main():
    if not os.path.exists(SRC_ORIG):
        shutil.copy2(SRC, SRC_ORIG)

    text = open(SRC_ORIG, encoding="utf-8").read()

    for i, (old, new) in enumerate(EDITS):
        text = sub_once(text, old, new, f"edit#{i}")

    text, n = re.subn(r"const CITIES = \[.*?\n\];", lambda _m: render_cities(), text,
                      count=1, flags=re.S)
    if n != 1:
        raise SystemExit("[FAIL] CITIES block not replaced")
    text, n2 = re.subn(r"const EXTRA_NOTES = \[.*?\n\];", lambda _m: render_notes(), text,
                       count=1, flags=re.S)
    if n2 != 1:
        raise SystemExit("[FAIL] EXTRA_NOTES block not replaced")

    open(SRC, "w", encoding="utf-8", newline="\n").write(text)

    counts = [len(station_photos(i)) for i in range(1, len(CONTENT_DATA["stations"]) + 1)]
    print(f"personalised -> {SRC}")
    print(f"photos per station: {counts}  (total {sum(counts)})")


if __name__ == "__main__":
    main()
