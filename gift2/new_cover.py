"""封面文案改成「生日快乐呀，VQ！」+ 一句恭喜，并调整这一段的节奏与间距。"""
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


# 1) 标题 + 新增一句恭喜
rep('<h1 class="hi fi d2">生日快乐，<span class="nm">VQ</span></h1>',
    '<h1 class="hi fi d2">生日快乐呀，<span class="nm">VQ</span>！</h1>\n'
    '      <p class="sub fi d3">恭喜你，进入了人生的又一个新阶段</p>')

# 2) 后面的元素把入场延迟顺推一档（d3 已被新句子占用）
rep('<p class="epi fi d3">The world&rsquo;s mine oyster</p>',
    '<p class="epi fi d4">The world&rsquo;s mine oyster</p>')
rep('<div class="hair fi d4"></div>', '<div class="hair fi d5"></div>')
rep('<div class="meta fi d5">', '<div class="meta fi d6">')
rep('<button class="enter fi d6" id="go" type="button">', '<button class="enter fi d7" id="go" type="button">')
rep('<p class="hint fi d6">点一下就好</p>', '<p class="hint fi d7">点一下就好</p>')

# 3) 补延迟档位
rep("  .fi.d5{animation-delay:1.3s}.fi.d6{animation-delay:1.5s}",
    "  .fi.d5{animation-delay:1.15s}.fi.d6{animation-delay:1.32s}\n"
    "  .fi.d7{animation-delay:1.5s}")

# 4) 新句子的样式：楷体、暖色、贴在标题下面
rep(""".epi{
  margin:22px 0 0;""",
""".sub{
  margin:18px 0 0;max-width:24em;
  font-family:var(--kai);
  font-size:clamp(12.5px,2.85vw,16.5px);
  line-height:1.95;letter-spacing:.1em;padding-left:.1em;
  color:rgba(255,236,206,.86);
  text-shadow:0 2px 14px rgba(0,0,0,.45);
}

.epi{
  margin:22px 0 0;""")

# 5) 手机上把上下的间距收一点，别顶出屏幕
rep("""@media (max-width:390px){
  .words{line-height:2.1}""",
"""@media (max-width:390px){
  .sub{margin-top:14px;line-height:1.85}
  .epi{margin-top:16px}
  .hair{margin:22px 0 20px}
  .enter{margin-top:34px}
  .words{line-height:2.1}""")

open(SRC, "w", encoding="utf-8", newline="\n").write(text)
print("ok")
