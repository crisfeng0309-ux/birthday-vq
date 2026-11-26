"""把两张照片内联进页面，产出单文件 dist/生日快乐VQ.html。

源文件是 index.src.html（里面有 __PHOTO_A__ / __PHOTO_B__ 两个占位符），
这样源码保持可读，构建产物是一个零外部依赖的 HTML。
"""
import base64
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)                       # birthday-site/
SRC = os.path.join(HERE, "index.src.html")
ASSETS = os.path.join(HERE, "assets")
DEFAULT_OUT = os.path.join(SITE, "dist", "生日快乐VQ.html")

PHOTOS = {
    "__PHOTO_A__": "photo-a.jpg",                  # 银杏树下的她（竖）
    "__PHOTO_B__": "photo-b.jpg",                  # 拍立得和狗狗（横）
}


def data_uri(name):
    path = os.path.join(ASSETS, name)
    raw = open(path, "rb").read()
    return f"data:image/jpeg;base64,{base64.b64encode(raw).decode('ascii')}", len(raw)


def main():
    out = DEFAULT_OUT
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
        if not os.path.isabs(out):
            out = os.path.join(os.getcwd(), out)

    html = open(SRC, encoding="utf-8").read()
    total = 0
    for token, name in PHOTOS.items():
        if html.count(token) != 1:
            sys.exit(f"[FAIL] {token} 出现 {html.count(token)} 次，应该正好 1 次")
        uri, size = data_uri(name)
        total += size
        html = html.replace(token, uri)

    if "__PHOTO_" in html:
        sys.exit("[FAIL] 还有没替换的占位符")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8", newline="\n").write(html)
    print(f"photos: 2 ({total/1024:.0f} KB raw)")
    print(f"out:    {out}")
    print(f"size:   {os.path.getsize(out)/1024:.0f} KB")


if __name__ == "__main__":
    main()
