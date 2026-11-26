"""三件事：
1) 把戴皇冠的大头照从第二屏搬到封面（缩小，不压字）
2) 新抠的三只狗（贵宾/柯基/金毛）加进散落贴纸
3) 手机上新增一层专属小狗贴纸（原来手机上只有 2 只）
"""
import os
import re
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


# ---------- 1. 新素材的 CSS 变量与类 ----------
rep('  --cute-9:url("__CUTE_9__");',
    '  --cute-9:url("__CUTE_9__");\n'
    '  --cute-10:url("__CUTE_10__");\n'
    '  --cute-11:url("__CUTE_11__");\n'
    '  --cute-12:url("__CUTE_12__");')
rep(".art-9{background-image:var(--cute-9);aspect-ratio:257/218}",
    ".art-9{background-image:var(--cute-9);aspect-ratio:257/218}\n"
    ".art-10{background-image:var(--cute-10);aspect-ratio:300/220}\n"
    ".art-11{background-image:var(--cute-11);aspect-ratio:271/252}\n"
    ".art-12{background-image:var(--cute-12);aspect-ratio:300/216}")

# ---------- 2. 大头照搬到封面 ----------
# 从 s2 里剪出来
m = re.search(r'\n  <div class="head" aria-hidden="true">.*?\n  </div>\n', text, re.S)
if not m:
    sys.exit("[FAIL] 找不到 head 区块")
head_block = m.group(0)
text = text.replace(head_block, "\n")

# 插到 s1 的 deco 之后
anchor = text.find('<div class="deco" aria-hidden="true">')
if anchor < 0:
    sys.exit("[FAIL] 找不到 s1 的 deco")
end = text.find("</div>", anchor) + len("</div>")
text = text[:end] + "\n" + head_block.strip("\n") + text[end:]

# 大头照在封面上的位置：右上、缩小
rep(""".head{
  position:absolute;right:5%;top:44%;
  width:clamp(66px,7.2vw,94px);
  transform:rotate(8deg);transform-origin:50% 90%;
  opacity:0;pointer-events:none;z-index:5;
}""",
""".head{
  position:absolute;right:6%;top:23%;
  width:clamp(52px,5.6vw,74px);
  transform:rotate(8deg);transform-origin:50% 90%;
  opacity:0;pointer-events:none;z-index:7;
}""")
rep("body.on20 .head{animation:wordIn 1.1s var(--ease) 2.25s forwards}",
    ".head{animation:wordIn 1s var(--ease) 1.9s forwards}")
rep("""@media (max-width:819px){
  .head{right:4.5%;top:21%;width:58px}
}""",
"""@media (max-width:819px){
  .head{right:5%;top:14.5%;width:50px}
}""")

# ---------- 3. 桌面散落贴纸各加三只（用上新狗） ----------
EXTRA_S1 = """      <span class="dc" style="left:14%;top:16%;width:34px;--d:-2.0s"><span class="art art-10"></span></span>
      <span class="dc" style="right:14%;top:18%;width:32px;--d:-3.3s"><span class="art art-11"></span></span>
      <span class="dc" style="left:31%;bottom:15%;width:30px;--d:-1.1s"><span class="art art-12"></span></span>
"""
EXTRA_S2 = """      <span class="dc" style="left:12%;top:34%;width:32px;--d:-2.6s"><span class="art art-10"></span></span>
      <span class="dc" style="right:12%;top:36%;width:30px;--d:-1.5s"><span class="art art-11"></span></span>
      <span class="dc" style="right:34%;bottom:18%;width:28px;--d:-3.7s"><span class="art art-12"></span></span>
"""
rep("""      <span class="dc" style="right:21%;bottom:32%;width:36px;--d:-2.2s"><span class="art art-8"></span></span>
    </div>""",
    """      <span class="dc" style="right:21%;bottom:32%;width:36px;--d:-2.2s"><span class="art art-8"></span></span>
""" + EXTRA_S1 + """    </div>""")
rep("""      <span class="dc" style="right:18%;bottom:26%;width:34px;--d:-4.4s"><span class="art art-7"></span></span>
    </div>""",
    """      <span class="dc" style="right:18%;bottom:26%;width:34px;--d:-4.4s"><span class="art art-7"></span></span>
""" + EXTRA_S2 + """    </div>""")

# ---------- 4. 手机上专属的一层小狗 ----------
MOB_S1 = """    <div class="deco mob" aria-hidden="true">
      <span class="dc" style="left:5%;top:2%;width:36px;--d:-.8s"><span class="art art-8"></span></span>
      <span class="dc" style="left:33%;top:1%;width:30px;--d:-2.1s"><span class="art art-10"></span></span>
      <span class="dc" style="right:6%;top:3%;width:32px;--d:-3.4s"><span class="art art-11"></span></span>
      <span class="dc" style="left:9%;top:23%;width:30px;--d:-1.7s"><span class="art art-7"></span></span>
      <span class="dc" style="right:8%;top:25%;width:30px;--d:-2.9s"><span class="art art-12"></span></span>
      <span class="dc" style="left:35%;bottom:3%;width:32px;--d:-4.2s"><span class="art art-6"></span></span>
      <span class="dc" style="right:33%;bottom:4%;width:30px;--d:-1.2s"><span class="art art-9"></span></span>
    </div>
"""
MOB_S2 = """    <div class="deco mob" aria-hidden="true">
      <span class="dc" style="left:4%;top:2%;width:34px;--d:-1.4s"><span class="art art-12"></span></span>
      <span class="dc" style="right:5%;top:2%;width:32px;--d:-2.7s"><span class="art art-10"></span></span>
      <span class="dc" style="left:3%;top:13%;width:30px;--d:-3.9s"><span class="art art-7"></span></span>
      <span class="dc" style="right:4%;top:13%;width:30px;--d:-.6s"><span class="art art-11"></span></span>
      <span class="dc" style="left:6%;bottom:23%;width:30px;--d:-2.3s"><span class="art art-6"></span></span>
      <span class="dc" style="right:7%;bottom:25%;width:28px;--d:-4.6s"><span class="art art-9"></span></span>
    </div>
"""
rep('    <div class="deco" aria-hidden="true">\n      <span class="dc keep" style="left:29%;top:7%;width:64px;',
    MOB_S1 + '    <div class="deco" aria-hidden="true">\n      <span class="dc keep" style="left:29%;top:7%;width:64px;')
rep('    <div class="deco" aria-hidden="true">\n      <span class="dc keep" style="left:24%;top:7%;width:62px;',
    MOB_S2 + '    <div class="deco" aria-hidden="true">\n      <span class="dc keep" style="left:24%;top:7%;width:62px;')

# 手机端：桌面那层隐藏，mob 层显示
rep("""@media (max-width:819px){
  /* 手机上只留开场那两只，放到顶部两个角，别挤在中间 */
  .dc{display:none}""",
"""@media (max-width:819px){
  /* 手机：桌面那层整层隐藏，换成专门的 mob 层 */
  .deco:not(.mob) .dc{display:none}
  .deco.mob{display:block}
  .deco:not(.mob){display:none}
  .dc{display:block}""")

rep("""  #s1 .dc.keep:nth-child(1){display:block;left:9%!important;top:5%!important;width:44px}
  #s1 .dc.keep:nth-child(2){display:block;left:auto!important;right:9%!important;top:6%!important;width:44px}
}""",
"""}
.deco.mob{display:none}""")

open(SRC, "w", encoding="utf-8", newline="\n").write(text)
print("ok")
