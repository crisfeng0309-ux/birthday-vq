"""把三只卡通小狗贴到拍立得角上（只改页面，不碰抠图）。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "index.src.html")
text = open(SRC, encoding="utf-8").read()


def rep(old, new, count=1):
    global text
    got = text.count(old)
    if got != count:
        sys.exit(f"[FAIL] 期望 {count} 处，实际 {got} 处：{old[:80]!r}")
    text = text.replace(old, new)


rep('  --cute-4:url("__CUTE_4__");',
    '  --cute-4:url("__CUTE_4__");\n'
    '  --cute-5:url("__CUTE_5__");\n'
    '  --cute-6:url("__CUTE_6__");\n'
    '  --cute-7:url("__CUTE_7__");')

rep(".art-4{background-image:var(--cute-4);aspect-ratio:420/597}",
    ".art-4{background-image:var(--cute-4);aspect-ratio:420/597}\n"
    ".art-5{background-image:var(--cute-5);aspect-ratio:271/264}\n"
    ".art-6{background-image:var(--cute-6);aspect-ratio:292/275}\n"
    ".art-7{background-image:var(--cute-7);aspect-ratio:284/302}")

rep("""/* 拍立得角上那张小贴纸（贴在横的那张左下角，别挡住人） */""",
"""/* 拍立得角上的卡通小狗 */
.dgo{
  position:absolute;width:38%;pointer-events:none;
  filter:drop-shadow(0 8px 16px rgba(0,0,0,.45));
  transform-origin:50% 92%;
}
.dgo.d1{right:-7%;bottom:2%;animation:hopLoop 3.5s ease-in-out .9s infinite}
.dgo.d2{left:-8%;bottom:1%;animation:hopLoop 3.9s ease-in-out 1.7s infinite}
.dgo.d3{right:-7%;bottom:4%;animation:hopLoop 3.2s ease-in-out 2.3s infinite}
@media (max-width:819px){
  .dgo{width:44%}
}
/* 拍立得角上那张小贴纸（贴在横的那张左下角，别挡住人） */""")

rep("  .bl,.cute .art,.cake .flame,.shot,.shot .sticker,.head .headin{animation:none!important}",
    "  .bl,.cute .art,.cake .flame,.shot,.shot .sticker,.head .headin,.dgo{animation:none!important}")

rep('<figure class="shot a"><img src="__PHOTO_A__" alt=""></figure>',
    '<figure class="shot a"><img src="__PHOTO_A__" alt="">'
    '<span class="dgo d1 art art-5"></span></figure>')
rep('<figure class="shot c"><img src="__PHOTO_C__" alt=""></figure>',
    '<figure class="shot c"><img src="__PHOTO_C__" alt="">'
    '<span class="dgo d2 art art-6"></span></figure>')
rep('<figure class="shot d"><img src="__PHOTO_D__" alt=""></figure>',
    '<figure class="shot d"><img src="__PHOTO_D__" alt="">'
    '<span class="dgo d3 art art-7"></span></figure>')

open(SRC, "w", encoding="utf-8", newline="\n").write(text)
print("ok")

# build.py 里补三个素材
bp = os.path.join(HERE, "build.py")
src = open(bp, encoding="utf-8").read()
if "__CUTE_5__" not in src:
    src = src.replace(
        '    ("__CUTE_4__", "head.png", "image/png"),        # 大头照贴纸',
        '    ("__CUTE_4__", "head.png", "image/png"),        # 大头照贴纸\n'
        '    ("__CUTE_5__", "dog-1.png", "image/png"),       # 西高地\n'
        '    ("__CUTE_6__", "dog-2.png", "image/png"),       # 博美\n'
        '    ("__CUTE_7__", "dog-3.png", "image/png"),       # 哈士奇')
    open(bp, "w", encoding="utf-8", newline="\n").write(src)
    print("build.py: ok")
