"""大场面期间的压暗改成 JS 直接设 inline opacity。

CSS 过渡在个别环境下可能不生效，inline 样式是立刻生效的，
而且收场时能精确还原（记下原来的值再写回）。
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


# 1) 去掉 CSS 版的压暗（改成 JS 控制）
rep("""/* 大场面：只把第二屏的文字列压暗，让大字浮出来；不动整体层级 */
body.grand #s2 .stage{opacity:.16}
body.grand #s2 .stage *{text-shadow:none}
""", "")

# 2) JS：进入大场面时直接写 inline opacity，收场时还原
rep("""function grandShow() {
  if (body.classList.contains("grand")) return;""",
"""let dimmedEls = [];
function dimForGrand() {
  const list = [document.querySelector("#s2 .stage"),
                document.querySelector(".shots")]
    .concat(Array.from(document.querySelectorAll(".deco")));
  dimmedEls = [];
  list.forEach((el) => {
    if (!el) return;
    dimmedEls.push([el, el.style.opacity]);
    el.style.transition = "opacity .5s ease";
    el.style.opacity = "0.14";
  });
}
function undimGrand() {
  dimmedEls.forEach(([el, prev]) => { el.style.opacity = prev; });
  dimmedEls = [];
}

function grandShow() {
  if (body.classList.contains("grand")) return;""")

# 3) 收场时还原
rep("""  clearTimeout(grandShow._t);
  grandShow._t = setTimeout(() => body.classList.remove("grand"), 6800);""",
"""  clearTimeout(grandShow._t);
  grandShow._t = setTimeout(() => { body.classList.remove("grand"); undimGrand(); }, 6800);""")

# 4) 开始压暗
rep("""  body.classList.add("grand");
  fwOn = true;""",
"""  body.classList.add("grand");
  dimForGrand();
  fwOn = true;""")

# 5) 异常分支也要还原
rep("""  } catch (e) {
    body.classList.remove("grand");
  }""",
"""  } catch (e) {
    body.classList.remove("grand");
    undimGrand();
  }""")

open(SRC, "w", encoding="utf-8", newline="\n").write(text)
print("ok")
