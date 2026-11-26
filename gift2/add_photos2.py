"""再加两张照片：夜景运河（C）、黄昏山顶（D）。

版式：桌面第一屏变成两左两右的错落排布；手机上只额外显示 C（右下角），
第二屏 C/D 淡出，保持原来 A/B 两个角。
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


# 1) 两张新拍立得的样式
rep(""".shot.b{
  right:6%;bottom:17%;
  width:clamp(176px,15vw,248px);
  animation:floatB 13s ease-in-out infinite;
}""",
""".shot.b{
  right:6%;bottom:17%;
  width:clamp(176px,15vw,248px);
  animation:floatB 13s ease-in-out infinite;
}
.shot.c{
  left:4%;top:23%;
  width:clamp(132px,11vw,176px);
  animation:floatB 12s ease-in-out infinite;
}
.shot.d{
  right:4%;top:20%;
  width:clamp(146px,12.4vw,196px);
  animation:floatA 10.5s ease-in-out infinite;
}""")

# 2) 桌面第二屏：C/D 淡出，只留 A/B 两个角
rep("""  body.on20 .shots{opacity:.46}""",
    """  body.on20 .shots{opacity:.46}
  body.on20 .shot.c,body.on20 .shot.d{opacity:0}""")

# 3) 桌面过渡补上 opacity
rep("  .shot{transition:left 1.3s var(--ease),bottom 1.3s var(--ease),width 1.3s var(--ease)}",
    "  .shot{transition:left 1.3s var(--ease),bottom 1.3s var(--ease),width 1.3s var(--ease),opacity .9s ease}")

# 4) 手机：只留 A + C；B/D 隐藏
rep("""  .shot.a{left:5%;bottom:8%;width:112px}
  .shot.b{display:none}""",
    """  .shot.a{left:5%;bottom:8%;width:112px}
  .shot.b{display:none}
  .shot.d{display:none}
  .shot.c{left:auto;right:5%;top:auto;bottom:7%;width:92px}""")

# 5) 手机第二屏：C 也淡出
rep("  body.on20 .shot.a{left:3%;bottom:1.2%;width:62px;opacity:.5}",
    "  body.on20 .shot.a{left:3%;bottom:1.2%;width:62px;opacity:.5}\n"
    "  body.on20 .shot.c{opacity:0}")

# 6) 手机：右下角那只玉桂狗让位给 C，挪到右上
rep("  .cute.p1{right:5%;top:auto;bottom:14%;width:56px}",
    "  .cute.p1{right:5%;top:30%;bottom:auto;width:52px}")

# 7) 标记：多两张拍立得
rep("""  <figure class="shot b"><img src="__PHOTO_B__" alt=""><span class="sticker art art-3"></span></figure>""",
    """  <figure class="shot b"><img src="__PHOTO_B__" alt=""><span class="sticker art art-3"></span></figure>
  <figure class="shot c"><img src="__PHOTO_C__" alt=""></figure>
  <figure class="shot d"><img src="__PHOTO_D__" alt=""></figure>""")

open(SRC, "w", encoding="utf-8", newline="\n").write(text)
print("ok")
