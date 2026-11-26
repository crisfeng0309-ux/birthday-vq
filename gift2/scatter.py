"""把动物贴纸从照片上挪开，改成散落在画面空白处，并加两只萨摩耶。

- 原来贴在拍立得角上的三只狗 + 一只玉桂狗，全部从 .shot 里拿出来
- 新增 .deco 图层：每屏 6 个散落的贴纸，全部放在照片以外（x 15%~34% / 66%~85%）
- 新素材 dog-4 / dog-5 当萨摩耶（白毛球那两只）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "index.src.html")
text = open(SRC, encoding="utf-8").read()


def rep(old, new, count=1):
    global text
    got = text.count(old)
    if got != count:
        sys.exit(f"[FAIL] 期望 {count} 处，实际 {got} 处：{old[:90]!r}")
    text = text.replace(old, new)


# ---------- 1. CSS：新素材 + 散落图层 ----------
rep('  --cute-7:url("__CUTE_7__");',
    '  --cute-7:url("__CUTE_7__");\n'
    '  --cute-8:url("__CUTE_8__");\n'
    '  --cute-9:url("__CUTE_9__");')
rep(".art-7{background-image:var(--cute-7);aspect-ratio:284/302}",
    ".art-7{background-image:var(--cute-7);aspect-ratio:284/302}\n"
    ".art-8{background-image:var(--cute-8);aspect-ratio:300/272}\n"
    ".art-9{background-image:var(--cute-9);aspect-ratio:255/215}")

rep("""/* 拍立得角上的卡通小狗 */""",
"""/* 散落在画面里的贴纸：只在照片以外的地方（x 15%~34% 和 66%~85%） */
.deco{position:absolute;inset:0;pointer-events:none;z-index:7}
.dc{position:absolute;display:block}
.dc .art{
  animation:hopLoop 3.4s ease-in-out var(--d,0s) infinite;
  transform-origin:50% 92%;
  filter:drop-shadow(0 10px 22px rgba(0,0,0,.45)) drop-shadow(0 2px 5px rgba(0,0,0,.35));
}
@media (max-width:819px){
  .dc{display:none}
  .dc.keep{display:block;width:46px}
  .dc.keep .art{animation-duration:3.1s}
}

/* 拍立得角上的卡通小狗 */""")

rep("  .bl,.cute .art,.cake .flame,.shot,.shot .sticker,.head .headin,.dgo{animation:none!important}",
    "  .bl,.cute .art,.cake .flame,.shot,.shot .sticker,.head .headin,.dgo,.dc .art{animation:none!important}")

# ---------- 2. 从照片上撤掉贴纸 ----------
rep('<figure class="shot a"><img src="__PHOTO_A__" alt="">'
    '<span class="dgo d1 art art-5"></span></figure>',
    '<figure class="shot a"><img src="__PHOTO_A__" alt=""></figure>')
rep('<figure class="shot c"><img src="__PHOTO_C__" alt="">'
    '<span class="dgo d2 art art-6"></span></figure>',
    '<figure class="shot c"><img src="__PHOTO_C__" alt=""></figure>')
rep('<figure class="shot d"><img src="__PHOTO_D__" alt="">'
    '<span class="dgo d3 art art-7"></span></figure>',
    '<figure class="shot d"><img src="__PHOTO_D__" alt=""></figure>')
rep('<figure class="shot b"><img src="__PHOTO_B__" alt=""><span class="sticker art art-3"></span></figure>',
    '<figure class="shot b"><img src="__PHOTO_B__" alt=""></figure>')

# ---------- 3. 两屏各加一层散落贴纸 ----------
S1 = """
    <div class="deco" aria-hidden="true">
      <span class="dc keep" style="left:29%;top:4%;width:64px;--d:-.5s"><span class="art art-8"></span></span>
      <span class="dc keep" style="left:43%;top:2%;width:52px;--d:-1.6s"><span class="art art-2"></span></span>
      <span class="dc" style="right:27%;top:5%;width:58px;--d:-2.4s"><span class="art art-9"></span></span>
      <span class="dc" style="left:22%;bottom:5%;width:62px;--d:-.9s"><span class="art art-5"></span></span>
      <span class="dc" style="right:24%;bottom:7%;width:56px;--d:-3.1s"><span class="art art-7"></span></span>
      <span class="dc" style="right:33%;top:19%;width:46px;--d:-1.9s"><span class="art art-6"></span></span>
    </div>
"""
S2 = """
    <div class="deco" aria-hidden="true">
      <span class="dc keep" style="left:24%;top:7%;width:62px;--d:-.7s"><span class="art art-8"></span></span>
      <span class="dc" style="right:27%;top:7%;width:58px;--d:-1.4s"><span class="art art-1"></span></span>
      <span class="dc keep" style="left:19%;bottom:13%;width:56px;--d:-2.2s"><span class="art art-9"></span></span>
      <span class="dc" style="right:21%;bottom:15%;width:54px;--d:-3s"><span class="art art-6"></span></span>
      <span class="dc" style="right:32%;bottom:26%;width:44px;--d:-1.1s"><span class="art art-7"></span></span>
      <span class="dc" style="left:15%;top:27%;width:46px;--d:-2.7s"><span class="art art-3"></span></span>
    </div>
"""

rep("""    <div class="cute p2"><span class="art art-3"></span></div>
    <div class="stage">""",
    """    <div class="cute p2"><span class="art art-3"></span></div>
""" + S1 + """    <div class="stage">""")

rep("""    <div class="cute s2"><span class="art art-2"></span></div>""",
    """    <div class="cute s2"><span class="art art-2"></span></div>
""" + S2)

open(SRC, "w", encoding="utf-8", newline="\n").write(text)
print("index.src.html ok")

# ---------- 4. build.py 补两张素材 ----------
bp = os.path.join(HERE, "build.py")
src = open(bp, encoding="utf-8").read()
if "__CUTE_8__" not in src:
    src = src.replace(
        '    ("__CUTE_7__", "dog-3.png", "image/png"),       # 哈士奇',
        '    ("__CUTE_7__", "dog-3.png", "image/png"),       # 哈士奇\n'
        '    ("__CUTE_8__", "dog-4.png", "image/png"),       # 萨摩耶 1\n'
        '    ("__CUTE_9__", "dog-5.png", "image/png"),       # 萨摩耶 2')
    open(bp, "w", encoding="utf-8", newline="\n").write(src)
    print("build.py ok")
