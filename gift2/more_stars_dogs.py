"""三件事：星星更密、流星改成定时多颗、再多撒一圈小狗贴纸。"""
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


# ---------- 1. 星星变密 ----------
rep("  const n = Math.round(clamp((W * H) / 9000, 90, 240));",
    "  const n = Math.round(clamp((W * H) / 4600, 170, 460));")
rep("    const bright = Math.random() < 0.06;",
    "    const bright = Math.random() < 0.05;")

# ---------- 2. 流星：单颗改多颗 + 定时 ----------
rep("""let stars = [], dust = [], shoot = null, shootAt = 0;""",
    """let stars = [], dust = [], meteors = [], nextMeteorAt = 0;""")

rep("""  shootAt = performance.now() + rand(2600, 5200);""",
    """  nextMeteorAt = performance.now() + rand(1200, 2600);""")

old_shoot = text[text.find("  /* 偶尔一颗流星 */"):text.find("/* ============================================================\n   2. 烟花")]
new_shoot = """  /* 流星：隔几秒就来一颗，偶尔两颗一起 */
  if (!REDUCED) {
    if (t > nextMeteorAt) {
      const count = Math.random() < 0.28 ? 2 : 1;
      for (let i = 0; i < count; i++) {
        const fromLeft = Math.random() < 0.72;
        meteors.push({
          x: fromLeft ? rand(-0.12 * W, W * 0.72) : rand(W * 0.28, W * 1.12),
          y: rand(-0.08 * H, H * 0.42),
          vx: (fromLeft ? 1 : -1) * rand(0.55, 0.95),
          vy: rand(0.26, 0.6),
          life: 1, decay: rand(0.00028, 0.00052),
          len: rand(150, 320), w: rand(1.1, 2.3)
        });
      }
      nextMeteorAt = t + rand(2300, 4800);
    }
    for (let i = meteors.length - 1; i >= 0; i--) {
      const m = meteors[i];
      m.x += m.vx * dt;
      m.y += m.vy * dt;
      m.life -= m.decay * dt;
      if (m.life <= 0 || m.x < -320 || m.x > W + 320 || m.y > H + 220) {
        meteors.splice(i, 1);
        continue;
      }
      const tailX = m.x - m.vx * m.len;
      const tailY = m.y - m.vy * m.len;
      const g = starCtx.createLinearGradient(m.x, m.y, tailX, tailY);
      g.addColorStop(0, `rgba(255,252,244,${0.95 * m.life})`);
      g.addColorStop(0.35, `rgba(255,234,200,${0.45 * m.life})`);
      g.addColorStop(1, "rgba(255,234,200,0)");
      starCtx.strokeStyle = g;
      starCtx.lineWidth = m.w;
      starCtx.lineCap = "round";
      starCtx.beginPath();
      starCtx.moveTo(m.x, m.y);
      starCtx.lineTo(tailX, tailY);
      starCtx.stroke();
      /* 流星头一点亮 */
      starCtx.fillStyle = `rgba(255,253,246,${0.9 * m.life})`;
      starCtx.beginPath();
      starCtx.arc(m.x, m.y, 1.6, 0, TAU);
      starCtx.fill();
    }
  }
}

"""
if "  /* 偶尔一颗流星 */" not in text:
    sys.exit("[FAIL] 找不到流星代码块")
text = text.replace(old_shoot, new_shoot)

# ---------- 3. 两屏各再散一层小狗 ----------
EXTRA_S1 = """      <span class="dc" style="left:17%;top:8%;width:42px;--d:-4.1s"><span class="art art-9"></span></span>
      <span class="dc" style="left:26%;top:30%;width:34px;--d:-2.9s"><span class="art art-2"></span></span>
      <span class="dc" style="right:17%;top:10%;width:40px;--d:-3.6s"><span class="art art-6"></span></span>
      <span class="dc" style="right:27%;top:32%;width:34px;--d:-1.3s"><span class="art art-5"></span></span>
      <span class="dc" style="left:20%;bottom:30%;width:38px;--d:-.6s"><span class="art art-7"></span></span>
      <span class="dc" style="right:21%;bottom:32%;width:36px;--d:-2.2s"><span class="art art-8"></span></span>
"""
EXTRA_S2 = """      <span class="dc" style="left:16%;top:20%;width:40px;--d:-1.7s"><span class="art art-5"></span></span>
      <span class="dc" style="right:16%;top:22%;width:38px;--d:-2.8s"><span class="art art-9"></span></span>
      <span class="dc" style="left:24%;top:40%;width:30px;--d:-3.9s"><span class="art art-3"></span></span>
      <span class="dc" style="right:24%;top:42%;width:30px;--d:-.9s"><span class="art art-2"></span></span>
      <span class="dc" style="left:17%;bottom:24%;width:36px;--d:-2.5s"><span class="art art-6"></span></span>
      <span class="dc" style="right:18%;bottom:26%;width:34px;--d:-4.4s"><span class="art art-7"></span></span>
"""

rep("""      <span class="dc" style="right:33%;top:19%;width:46px;--d:-1.9s"><span class="art art-6"></span></span>
    </div>""",
    """      <span class="dc" style="right:33%;top:19%;width:46px;--d:-1.9s"><span class="art art-6"></span></span>
""" + EXTRA_S1 + """    </div>""")

rep("""      <span class="dc" style="left:15%;top:27%;width:46px;--d:-2.7s"><span class="art art-3"></span></span>
    </div>""",
    """      <span class="dc" style="left:15%;top:27%;width:46px;--d:-2.7s"><span class="art art-3"></span></span>
""" + EXTRA_S2 + """    </div>""")

open(SRC, "w", encoding="utf-8", newline="\n").write(text)
print("ok")
