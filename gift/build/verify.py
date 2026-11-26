"""Static checks on the built single-file gift page (no browser needed)."""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.join(os.path.dirname(os.path.dirname(HERE)), "dist")
NODE = r"C:\Users\ni\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"


def main():
    files = [f for f in os.listdir(DIST) if f.endswith(".html")]
    if len(files) != 1:
        sys.exit(f"expected 1 html in dist, got {files}")
    path = os.path.join(DIST, files[0])
    html = open(path, encoding="utf-8").read()
    ok = True

    def check(label, cond, extra=""):
        nonlocal ok
        print(("  OK   " if cond else "  FAIL ") + label + (f"  [{extra}]" if extra else ""))
        ok = ok and bool(cond)

    print(f"file: {files[0]}  {os.path.getsize(path) / 1024 / 1024:.2f} MB  {len(html)} chars")
    photos_dir = os.path.join(os.path.dirname(DIST), "gift", "photos")
    expected = len([f for f in os.listdir(photos_dir) if f.lower().endswith(".jpg")])
    check("every photo file inlined", html.count("data:image/") == expected,
          f"{html.count('data:image/')}/{expected}")
    check("only the pSrc fallback keeps photos/", html.count("photos/") == 1,
          html.count("photos/"))
    check("no hardcoded photo path joins", '"photos/" + ph' not in html)
    check("title personalised", "<title>生日快乐，VQ 🎂</title>" in html)
    check("20 on the finale", '<span>20</span>' in html, html.count("<span>20</span>"))
    check("date wired", html.count("2026 · 11 · 27") >= 2)
    check("five blessing lines", html.count('data-tk="f30.l') == 5)
    check("nth-child(5) stagger", "li:nth-child(5)" in html)
    check("window.ASSETS injected once", html.count("window.ASSETS = {") == 1)

    # --- 代码里引用的每个照片文件名，都必须真的内联进去了 ---
    keys = set(re.findall(r'^  "([^"]+)": "data:image', html, re.M))
    refs = set(re.findall(r'\bf:\s*"([^"]+)"', html)) | {"surprise.jpg"}
    missing = sorted(refs - keys)
    check("every referenced photo is inlined", not missing, missing)
    check("no orphan inlined photo", not sorted(keys - refs), sorted(keys - refs))

    # --- 十座城的 slug 必须和地球上的经纬度表对得上 ---
    slugs = re.findall(r'slug:\s*"(c\d\d)"', html)
    map_keys = re.findall(r"\b(c\d\d):\s*\{\s*lon", html)
    check("10 stations", len(slugs) == 10, len(slugs))
    check("station map matches", sorted(slugs) == sorted(map_keys),
          set(slugs) ^ set(map_keys))

    # --- 用 lxml 解析一遍，确认结构完整 ---
    try:
        from lxml import html as LH
        doc = LH.fromstring(html)
        check("parsed by lxml", doc is not None)
        check("sections present",
              all(doc.xpath(f'//*[@id="{i}"]') for i in
                  ("intro", "game", "finale", "fin30", "modal", "reel")))
        check("script tags balanced",
              html.count("<script") == html.count("</script>") >= 1,
              html.count("<script"))
    except Exception as e:  # noqa: BLE001
        check("parsed by lxml", False, repr(e))

    # --- 抽出主脚本做语法检查 ---
    blocks = re.findall(r"<script>(.*?)</script>", html, re.S)
    if not blocks:
        check("script block found", False)
    else:
        js = blocks[-1]
        tmp = os.path.join(HERE, "_syntax_check.js")
        open(tmp, "w", encoding="utf-8").write(js)
        r = subprocess.run([NODE, "--check", tmp], capture_output=True, text=True)
        check("inline JS parses", r.returncode == 0, (r.stderr or "").strip()[:300])
        os.remove(tmp)

    print("\nRESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
