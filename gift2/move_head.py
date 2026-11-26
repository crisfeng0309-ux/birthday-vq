"""把大头照从蛋糕旁边挪到屏幕边上，并给她戴一顶生日皇冠。

- .head 从 .celebration 里移出来，改成 #s2 的绝对定位子元素（屏幕坐标）
- 皇冠是内联 SVG，叠在贴纸上（苹果顶上），跟着贴纸一起跳
- 为了让皇冠和贴纸同步跳，加了一层 .headin 承载动画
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


# 1) CSS：重写 .head 这一段
rep("""/* 蛋糕右边那颗大头照贴纸 */
.head{
  position:absolute;left:calc(50% + 52px);top:-6px;
  width:clamp(54px,6.4vw,76px);
  transform:rotate(9deg);transform-origin:50% 90%;
  opacity:0;pointer-events:none;
}
.head .art{filter:drop-shadow(0 10px 22px rgba(0,0,0,.55));transform-origin:50% 92%;
  animation:hopLoop 3.3s ease-in-out 2.2s infinite}
body.on20 .head{animation:wordIn 1.1s var(--ease) 2.25s forwards}
@media (max-width:819px){
  .head{left:calc(50% + 38px);top:-10px;width:58px}
}""",
"""/* 大头照贴纸：摆在画面边上（桌面右侧偏上，手机右上） */
.head{
  position:absolute;right:5%;top:44%;
  width:clamp(66px,7.2vw,94px);
  transform:rotate(8deg);transform-origin:50% 90%;
  opacity:0;pointer-events:none;z-index:5;
}
.headin{position:relative;transform-origin:50% 92%;
  animation:hopLoop 3.3s ease-in-out 2.2s infinite}
.head .art{filter:drop-shadow(0 10px 22px rgba(0,0,0,.55))}
body.on20 .head{animation:wordIn 1.1s var(--ease) 2.25s forwards}
@media (max-width:819px){
  .head{right:5%;top:17%;width:60px}
}
/* 生日皇冠：叠在苹果顶上 */
.crown{
  position:absolute;left:50%;top:-9%;width:56%;
  transform:translateX(-50%) rotate(-6deg);
  filter:drop-shadow(0 4px 10px rgba(255,186,88,.45)) drop-shadow(0 1px 2px rgba(0,0,0,.4));
  pointer-events:none;
}""")

# 2) 标记：head 从 celebration 里移出来，改成 #s2 的子元素
rep("""      <div class="head" aria-hidden="true"><span class="art art-4"></span></div>
      </div>
""", "      </div>\n")

crown = """  <div class="head" aria-hidden="true">
    <div class="headin">
      <span class="art art-4"></span>
      <svg class="crown" viewBox="0 0 100 66" aria-hidden="true">
        <defs>
          <linearGradient id="cwG" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#FFF6DC"/>
            <stop offset="46%" stop-color="#F9D689"/>
            <stop offset="100%" stop-color="#DDA45C"/>
          </linearGradient>
        </defs>
        <path d="M14 54 L10 24 L30 38 L50 12 L70 38 L90 24 L86 54 Z"
              fill="url(#cwG)" stroke="#B87A34" stroke-width="2.4" stroke-linejoin="round"/>
        <rect x="12" y="52" width="76" height="10" rx="5"
              fill="url(#cwG)" stroke="#B87A34" stroke-width="2.2"/>
        <circle cx="10" cy="20" r="4.4" fill="#FFF8E6" stroke="#B87A34" stroke-width="1.7"/>
        <circle cx="50" cy="9" r="4.8" fill="#FFF8E6" stroke="#B87A34" stroke-width="1.7"/>
        <circle cx="90" cy="20" r="4.4" fill="#FFF8E6" stroke="#B87A34" stroke-width="1.7"/>
        <circle cx="32" cy="57" r="2.6" fill="#FF8FB0"/>
        <circle cx="50" cy="57" r="3" fill="#FFE9A8"/>
        <circle cx="68" cy="57" r="2.6" fill="#8FD8FF"/>
      </svg>
    </div>
  </div>
"""

# 插到 #s2 内部、stage 之前（父级是 fixed 的 section，right/top 就是屏幕坐标）
rep("""  <section class="screen" id="s2" aria-label="二十岁" aria-hidden="true">
    <div class="cute s2"><span class="art art-2"></span></div>""",
    """  <section class="screen" id="s2" aria-label="二十岁" aria-hidden="true">
    <div class="cute s2"><span class="art art-2"></span></div>
""" + crown)

# 3) 无障碍：跳动的容器改名了
rep("  .bl,.cute .art,.cake .flame,.shot,.shot .sticker,.head .art{animation:none!important}",
    "  .bl,.cute .art,.cake .flame,.shot,.shot .sticker,.head .headin{animation:none!important}")

open(SRC, "w", encoding="utf-8", newline="\n").write(text)
print("ok")
