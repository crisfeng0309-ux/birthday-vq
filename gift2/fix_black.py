"""修「点击看烟花」变黑屏的问题，并让构建变成原子写入。

1) 黑屏最可能的原因：我每次改完都会覆盖 dist 里的同一个文件，
   浏览器正好在那个瞬间读取/刷新，就会拿到半截 HTML（只剩深色背景）。
   → 构建改成先写临时文件再原子替换，永远读不到半个文件。

2) 顺手把大场面里最「重」的做法换掉：
   原来用一层全屏 scrim 压暗整页、并把烟花画布临时抬 z-index 到 scrim 之上。
   改成只压暗第二屏的文字列（.stage），不动整体层级，也不碰画布 z-index。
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


# 1) 去掉 scrim 的 CSS 与「抬 z-index」的规则，改成压暗文字列
rep(""".scrim{
  position:fixed;inset:0;z-index:6;pointer-events:none;
  background:radial-gradient(62% 58% at 50% 46%, rgba(4,5,11,.72), rgba(4,5,11,.38) 72%, rgba(4,5,11,.2));
  opacity:0;transition:opacity .6s ease;
}
body.grand .scrim{opacity:1}
/* 大场面期间把烟花画布抬到压暗层之上，字和气球再高一层 */
body.grand #fw{z-index:7}
""", """/* 大场面：只把第二屏的文字列压暗，让大字浮出来；不动整体层级 */
body.grand #s2 .stage{opacity:.16}
body.grand #s2 .stage *{text-shadow:none}
""")

# 2) .stage 补上 opacity 过渡
rep("""#s2 .stage{transition:transform 1.6s var(--ease)}""",
    """#s2 .stage{transition:transform 1.6s var(--ease), opacity .55s ease}""")

# 3) 移除 scrim 元素
rep('<div class="scrim" id="scrim" aria-hidden="true"></div>\n', '')

# 4) 大字的投影收小（少一层大面积模糊）
rep("  filter:drop-shadow(0 12px 34px rgba(255,176,104,.5));",
    "  filter:drop-shadow(0 6px 18px rgba(255,176,104,.35));")

# 5) JS：整场包 try/catch，保证一定会收场
rep("""function grandShow() {
  if (body.classList.contains("grand")) return;
  const g = $("#grand");""",
    """function grandShow() {
  if (body.classList.contains("grand")) return;
  /* 无论中间出什么错，6.8 秒后一定收场，绝不把页面留在黑屏状态 */
  clearTimeout(grandShow._t);
  grandShow._t = setTimeout(() => body.classList.remove("grand"), 6800);
  try {
  const g = $("#grand");""")

rep("""  setTimeout(() => body.classList.remove("grand"), 6800);
}

$("#again").addEventListener("click", grandShow);""",
    """  } catch (e) {
    body.classList.remove("grand");
  }
}

$("#again").addEventListener("click", grandShow);""")

open(SRC, "w", encoding="utf-8", newline="\n").write(text)
print("index.src.html ok")

# 6) build.py：原子写入
bp = os.path.join(HERE, "build.py")
src = open(bp, encoding="utf-8").read()
if "os.replace" not in src:
    src = src.replace(
        """    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8", newline="\\n").write(html)""",
        """    os.makedirs(os.path.dirname(out), exist_ok=True)
    # 原子写入：先写临时文件再替换，避免浏览器读到写了一半的文件
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\\n") as fh:
        fh.write(html)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, out)""")
    open(bp, "w", encoding="utf-8", newline="\n").write(src)
    print("build.py ok")
