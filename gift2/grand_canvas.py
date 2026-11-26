"""把「点击看烟花」的大场面从 DOM 覆盖层改成纯 canvas 绘制。

原因：在真实浏览器里只要给 body 加上 grand 这个类（哪怕覆盖层是空的、透明的），
Chromium 会整页停止绘制 —— CDP 逐帧截图证实：加类前 900KB，加类后 6KB 全空。
这种「新建一个全屏 fixed 合成层」的写法太脆，改成全部画在已经在正常工作的烟花画布上。
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "index.src.html")
text = open(SRC, encoding="utf-8").read()


def cut_between(start_marker, end_marker):
    global text
    i = text.find(start_marker)
    j = text.find(end_marker)
    if i < 0 or j < 0 or j <= i:
        sys.exit(f"[FAIL] 找不到区间: {start_marker[:40]!r} .. {end_marker[:40]!r}")
    removed = text[i:j]
    text = text[:i] + text[j:]
    return removed


# ---------- 1. 删掉大场面的 CSS（整段） ----------
cut_between("/* ============================================================\n   4.5 「点击看烟花」的大场面图层",
            "/* ============================================================\n   5. 声音开关")

# ---------- 2. 删掉 DOM 容器 ----------
text = text.replace('<div class="grand" id="grand" aria-hidden="true"></div>\n', '')

# ---------- 3. 用 canvas 版替换原来的 grandShow ----------
new_js = r'''/* ====== 大场面：全部画在烟花画布上 ======
   之前用 DOM 覆盖层，Chromium 会整页停止绘制（真机也复现），改成纯 canvas。 */
const grandState = { active: false, t0: 0, balloons: [], confetti: [] };

function startGrand() {
  if (grandState.active) return;
  grandState.active = true;
  grandState.t0 = performance.now();

  const balloonCols = [[255, 175, 205], [247, 217, 166], [169, 221, 248], [201, 184, 255], [255, 190, 214]];
  grandState.balloons = [];
  for (let i = 0; i < 7; i++) {
    grandState.balloons.push({
      x: rand(W * 0.06, W * 0.94), y: H + rand(20, H * 0.38),
      r: rand(13, 21), vy: rand(70, 130), sway: rand(0.5, 1.4), ph: rand(0, TAU),
      col: pick(balloonCols)
    });
  }

  const cfCols = ["#FFD9A8", "#FFB3CB", "#A9DDF8", "#C9B8FF", "#FFF3DC", "#9BEFB4"];
  grandState.confetti = [];
  for (let i = 0; i < 80; i++) {
    const ang = rand(0, TAU), sp = rand(160, 520);
    grandState.confetti.push({
      x: W / 2, y: H * 0.44, vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp - 40,
      life: rand(1.1, 2.1), rot: rand(0, TAU), vr: rand(-9, 9),
      w: rand(4, 8), h: rand(7, 13), col: pick(cfCols)
    });
  }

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

  clearTimeout(startGrand._t);
  startGrand._t = setTimeout(() => { grandState.active = false; }, 6800);
}

function drawGrand(dt) {
  if (!grandState.active) return;
  const t = performance.now() - grandState.t0;
  const k = Math.min(dt, 48) / 1000;
  const c2 = fwCtx;
  c2.save();
  c2.globalCompositeOperation = "source-over";

  /* 彩纸 */
  for (const c of grandState.confetti) {
    c.vy += 620 * k;
    c.vx *= 0.992;
    c.x += c.vx * k;
    c.y += c.vy * k;
    c.rot += c.vr * k;
    c.life -= k;
    if (c.life <= 0) continue;
    c2.globalAlpha = clamp(c.life, 0, 1);
    c2.fillStyle = c.col;
    c2.save();
    c2.translate(c.x, c.y);
    c2.rotate(c.rot);
    c2.fillRect(-c.w / 2, -c.h / 2, c.w, c.h);
    c2.restore();
  }

  /* 气球 */
  for (const b of grandState.balloons) {
    b.y -= b.vy * k;
    b.x += Math.sin(t * 0.001 + b.ph) * b.sway * 0.6;
    if (b.y < -100) continue;
    const [r, g, bl] = b.col;
    c2.globalAlpha = 0.94;
    const gr = c2.createRadialGradient(b.x - b.r * 0.32, b.y - b.r * 0.42, b.r * 0.12, b.x, b.y, b.r * 1.3);
    gr.addColorStop(0, "rgba(255,255,255,.88)");
    gr.addColorStop(0.45, `rgba(${r},${g},${bl},.96)`);
    gr.addColorStop(1, `rgba(${Math.round(r * 0.68)},${Math.round(g * 0.68)},${Math.round(bl * 0.68)},.94)`);
    c2.fillStyle = gr;
    c2.beginPath();
    c2.ellipse(b.x, b.y, b.r * 0.86, b.r, 0, 0, TAU);
    c2.fill();
    c2.strokeStyle = "rgba(255,255,255,.26)";
    c2.lineWidth = 1;
    c2.beginPath();
    c2.moveTo(b.x, b.y + b.r);
    c2.quadraticCurveTo(b.x + 7, b.y + b.r + 24, b.x, b.y + b.r + 44);
    c2.stroke();
  }

  /* 大金字 */
  const a = Math.min(clamp(t / 600, 0, 1), clamp((6800 - t) / 900, 0, 1));
  if (a > 0.01) {
    const fs = Math.min(W * 0.085, 92);
    const cy = H * 0.35;
    c2.globalAlpha = a;
    const halo = c2.createRadialGradient(W / 2, cy, fs * 0.2, W / 2, cy, fs * 4.4);
    halo.addColorStop(0, "rgba(4,5,11,.80)");
    halo.addColorStop(0.55, "rgba(4,5,11,.40)");
    halo.addColorStop(1, "rgba(4,5,11,0)");
    c2.fillStyle = halo;
    c2.fillRect(0, cy - fs * 4.4, W, fs * 8.8);

    c2.textAlign = "center";
    c2.textBaseline = "middle";
    c2.font = `600 ${fs}px "PingFang SC","Microsoft YaHei",system-ui,sans-serif`;
    try { c2.letterSpacing = "0.16em"; } catch (e) {}
    const lg = c2.createLinearGradient(0, cy - fs * 0.5, 0, cy + fs * 0.5);
    lg.addColorStop(0, "#FFF9EC");
    lg.addColorStop(0.45, "#FFE0AE");
    lg.addColorStop(1, "#E9A65C");
    c2.shadowColor = "rgba(255,178,110,.62)";
    c2.shadowBlur = 26;
    c2.fillStyle = lg;
    c2.fillText("生日快乐", W / 2, cy);
    c2.shadowBlur = 0;
  }

  c2.restore();
  c2.globalAlpha = 1;
}

$("#again").addEventListener("click", startGrand);
'''

# 定位旧的 dimForGrand..addEventListener 区间并替换
start = text.find("let dimmedEls = [];")
end = text.find('$("#again").addEventListener("click", grandShow);')
if start < 0 or end < 0:
    sys.exit("[FAIL] 找不到旧的 grandShow")
end += len('$("#again").addEventListener("click", grandShow);')
text = text[:start] + new_js + text[end:]

# ---------- 4. 在烟花绘制末尾接上 drawGrand ----------
if "drawGrand(dt);" not in text:
    text = text.replace(
        """  fwCtx.globalAlpha = 1;
  fwCtx.globalCompositeOperation = "source-over";
}""",
        """  fwCtx.globalAlpha = 1;
  fwCtx.globalCompositeOperation = "source-over";
  drawGrand(dt);
}""", 1)

open(SRC, "w", encoding="utf-8", newline="\n").write(text)
print("ok")
