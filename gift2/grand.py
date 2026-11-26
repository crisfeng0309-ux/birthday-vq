"""把「再看一遍烟花」改成「点击看烟花」：点下去来一场大场面。

大场面 = 九连发大烟花 + 金色柳枝 + 46 片彩纸从中心炸开 + 6 只气球升空 + 大金字「生日快乐」,
7 秒后自动收场，期间画面不被遮挡（全部 pointer-events:none）。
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


# ---------- 1. 按钮文案 ----------
rep('<button class="btn" id="again" type="button">再看一遍烟花</button>',
    '<button class="btn" id="again" type="button">点击看烟花</button>')

# ---------- 2. CSS：大场面图层 ----------
rep("""/* ============================================================
   5. 声音开关
   ============================================================ */""",
"""/* ============================================================
   4.5 「点击看烟花」的大场面图层
   ============================================================ */
.grand{
  position:fixed;inset:0;z-index:8;pointer-events:none;overflow:hidden;
  opacity:0;transition:opacity .5s ease;
}
body.grand .grand{opacity:1}
.g-word{
  position:absolute;left:0;right:0;top:33%;margin:0;text-align:center;
  font-size:clamp(30px,6.2vw,58px);font-weight:600;
  letter-spacing:.3em;padding-left:.3em;line-height:1.1;
  background:linear-gradient(168deg,#FFF9EC 0%,#FFE0AE 44%,#EFAE63 74%,#D9903F 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 12px 34px rgba(255,176,104,.5));
  opacity:0;transform:translateY(16px) scale(.96);
}
body.grand .g-word{animation:gWord 1.2s var(--ease) .2s forwards}
@keyframes gWord{to{opacity:1;transform:none}}

.g-bl{
  position:absolute;bottom:-90px;width:34px;height:43px;
  border-radius:50% 50% 47% 47%/56% 56% 44% 44%;
  background:
    radial-gradient(circle at 34% 26%, rgba(255,255,255,.5) 0 9%, rgba(255,255,255,0) 40%),
    radial-gradient(circle at 44% 38%, var(--b1), var(--b2) 62%, var(--b3));
  box-shadow:inset -4px -6px 12px rgba(0,0,0,.16), 0 10px 22px rgba(0,0,0,.25);
}
body.grand .g-bl{animation:gRise 4.4s cubic-bezier(.32,.06,.42,1) forwards}
@keyframes gRise{
  0%{transform:translateY(0) rotate(-4deg);opacity:0}
  10%{opacity:1}
  100%{transform:translateY(-118vh) rotate(9deg);opacity:0}
}

.g-cf{position:absolute;left:50%;top:47%;width:7px;height:11px;border-radius:1px}
body.grand .g-cf{animation:gBang 1.9s cubic-bezier(.16,.9,.3,1) forwards}
@keyframes gBang{
  0%{transform:translate(-50%,-50%) rotate(0deg) scale(1);opacity:1}
  65%{opacity:1}
  100%{transform:translate(calc(-50% + var(--tx)),calc(-50% + var(--ty))) rotate(var(--rot)) scale(.85);opacity:0}
}

/* ============================================================
   5. 声音开关
   ============================================================ */""")

# ---------- 3. 标记：大场面容器 ----------
rep('<button class="sound" id="snd" type="button" aria-label="开/关声音">🔊</button>',
    '<div class="grand" id="grand" aria-hidden="true"></div>\n'
    '<button class="sound" id="snd" type="button" aria-label="开/关声音">🔊</button>')

# ---------- 4. JS：金色柳枝 + 大场面 ----------
rep("""/* 点画面：在指尖炸一朵""",
"""/* 金色柳枝：落得慢、拖得长，跟主爆炸叠在一起更像真烟花 */
function willow(x, y) {
  for (let i = 0; i < 44; i++) {
    const ang = rand(0, TAU), sp = rand(0.8, 2.5);
    sparks.push({
      x, y, vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp - 0.3,
      life: rand(1.6, 2.7), decay: rand(0.003, 0.005), size: rand(0.7, 1.6),
      col: pick(["#FFE3A8", "#FFD07A", "#FFF3D6"]), drag: 0.996, g: 0.011
    });
  }
}

/* 点画面：在指尖炸一朵""")

rep("""$("#again").addEventListener("click", () => {
  const spots = [
    { x: W * 0.5, y: H * 0.30 },
    { x: W * 0.24, y: H * 0.44 },
    { x: W * 0.76, y: H * 0.42 }
  ];
  spots.forEach((p, i) => setTimeout(() => {
    burst(p.x, p.y, rand(4.6, 6.0), true);
    Sound.pop(0.06);
  }, i * 320));
});""",
"""/* 点击看烟花：九连发 + 柳枝 + 彩纸炸开 + 气球升空 + 大金字 */
function grandShow() {
  if (body.classList.contains("grand")) return;
  const g = $("#grand");
  if (g) {
    const blCols = ["rose", "gold", "ice", "violet", "rose", "gold"];
    let html = '<p class="g-word">生日快乐</p>';
    for (let i = 0; i < 6; i++) {
      html += `<span class="g-bl ${blCols[i]}" style="left:${rand(4, 92).toFixed(1)}%;` +
              `animation-delay:${(i * 0.18 + rand(0, 0.35)).toFixed(2)}s"></span>`;
    }
    const cols = ["#FFD9A8", "#FFB3CB", "#A9DDF8", "#C9B8FF", "#FFF3DC", "#9BEFB4"];
    for (let i = 0; i < 46; i++) {
      const ang = rand(0, TAU);
      const dist = rand(90, Math.max(W, H) * 0.55);
      html += `<i class="g-cf" style="--tx:${(Math.cos(ang) * dist).toFixed(0)}px;` +
              `--ty:${(Math.sin(ang) * dist).toFixed(0)}px;--rot:${rand(-540, 540).toFixed(0)}deg;` +
              `background:${pick(cols)};animation-delay:${rand(0, 0.4).toFixed(2)}s"></i>`;
    }
    g.innerHTML = html;
  }
  body.classList.add("grand");
  fwOn = true;

  let n = 0;
  const seq = setInterval(() => {
    const p = freeSpot();
    burst(p.x, p.y, rand(5.4, 7.6), true);
    if (n % 2 === 1) willow(p.x, p.y);
    Sound.pop(0.07);
    if (++n >= 9) {
      clearInterval(seq);
      setTimeout(() => {
        burst(W * 0.3, H * 0.32, 7.4, true);
        burst(W * 0.7, H * 0.30, 7.2, true);
        willow(W * 0.5, H * 0.26);
        Sound.pop(0.09);
      }, 260);
    }
  }, 280);

  setTimeout(() => body.classList.remove("grand"), 6800);
}

$("#again").addEventListener("click", grandShow);""")

open(SRC, "w", encoding="utf-8", newline="\n").write(text)
print("ok")
