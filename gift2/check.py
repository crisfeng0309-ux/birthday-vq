"""静态检查：默认查构建产物 dist/生日快乐VQ.html（也可以传路径）。"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
CANDIDATES = [os.path.join(SITE, "dist", "生日快乐VQ.html"),
              os.path.join(SITE, "index.html")]
NODE = r"C:\Users\ni\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"

PAGE = sys.argv[1] if len(sys.argv) > 1 else next(
    (p for p in CANDIDATES if os.path.exists(p)), CANDIDATES[-1])
html = open(PAGE, encoding="utf-8").read()
ok = True


def check(label, cond, extra=""):
    global ok
    print(("  OK   " if cond else "  FAIL ") + label + (f"  [{extra}]" if extra else ""))
    ok = ok and bool(cond)


print(f"{os.path.basename(PAGE)}  {len(html)} chars  {os.path.getsize(PAGE)/1024:.0f} KB")
check("文件完整（以 </html> 结尾）", html.rstrip().endswith("</html>"), html.strip()[-20:].replace(chr(10), " "))
check("没有被写半截（页面主体在）", html.count("<body") == 1 and html.count("</body>") == 1)
check("两屏都在", html.count('class="screen"') == 2, html.count('class="screen"'))
check("没有城市/收集/相册的残留", not re.search(r"CITIES|s0\d-\d|走马灯|相册", html))
check("名字与日期", "VQ" in html and "2026 · 11 · 27" in html and "2006" in html)
check("六行祝福", html.count("--i:") == 6, html.count("--i:"))
check("20 字样", '<div class="num">20</div>' in html)
check("四张照片已内联", html.count("data:image/jpeg;base64,") == 4, html.count("data:image/jpeg;base64,"))
check("十二张卡通素材已内联", html.count("data:image/png;base64,") == 12, html.count("data:image/png;base64,"))
check("散落贴纸 42 个", html.count('class="dc') == 42, html.count('class="dc'))
check("照片上不再有贴纸", html.count('class="dgo') == 0 and html.count('class="sticker') == 0)
check("没有残留占位符", "__PHOTO_" not in html and "__CUTE_" not in html)
check("四张拍立得都在", all(html.count(f'class="shot {c}"') == 1 for c in "abcd"),
      [c for c in "abcd" if html.count(f'class="shot {c}"') != 1])
check("照片在 DOM 里", html.count('class="shot a"') == 1 and html.count('class="shot b"') == 1,
      f'{html.count(chr(34)+"shot a"+chr(34))}/{html.count(chr(34)+"shot b"+chr(34))}')
check("无外部请求", not re.search(r'(src|href)="https?://', html))
check("点击烟花挂在 document 上", 'document.addEventListener("pointerdown"' in html)

# CSS 括号配平（去掉注释与字符串后计数）
css = re.search(r"<style>(.*?)</style>", html, re.S).group(1)
flat = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
flat = re.sub(r'"[^"\n]*"', '""', flat)
check("CSS 大括号配平", flat.count("{") == flat.count("}"), f'{flat.count("{")}/{flat.count("}")}')

# JS 语法
js = "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))
tmp = os.path.join(HERE, "_check.js")
open(tmp, "w", encoding="utf-8").write(js)
r = subprocess.run([NODE, "--check", tmp], capture_output=True, text=True)
check("内联 JS 语法", r.returncode == 0, (r.stderr or "").strip()[:400])
os.remove(tmp)

try:
    from lxml import html as LH
    doc = LH.fromstring(html)
    check("lxml 可解析", doc is not None)
    check("两屏 id 正确",
          bool(doc.xpath('//section[@id="s1"]')) and bool(doc.xpath('//section[@id="s2"]')))
    check("按钮齐全",
          all(doc.xpath(f'//*[@id="{i}"]') for i in ("go", "again", "back", "snd")))
    check("两个 canvas",
          bool(doc.xpath('//canvas[@id="stars"]')) and bool(doc.xpath('//canvas[@id="fw"]')))
    check("两张图都有 src",
          all(doc.xpath(f'//figure[contains(@class,"shot {c}")]//img/@src') for c in ("a", "b")))
except Exception as e:  # noqa: BLE001
    check("lxml 可解析", False, repr(e))

print("\nRESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
