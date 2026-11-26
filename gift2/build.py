"""把两张照片 + 三张玉桂狗贴纸内联进页面，产出单文件。

源文件 index.src.html 里用占位符（__PHOTO_A__ / __CUTE_1__ …），
构建时替换成 base64，成品零外部依赖。

用法：
    python build.py                     # → ../dist/生日快乐VQ.html
    python build.py --out index.html    # 指定输出（仓库里用这个）
"""
import base64
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
SRC = os.path.join(HERE, "index.src.html")
ASSETS = os.path.join(HERE, "assets")
DEFAULT_OUT = os.path.join(SITE, "dist", "生日快乐VQ.html")

# 占位符 -> (文件名, mime)
ASSET_MAP = [
    ("__PHOTO_A__", "photo-a.jpg", "image/jpeg"),   # 银杏树下的她（竖）
    ("__PHOTO_B__", "photo-b.jpg", "image/jpeg"),   # 拍立得和狗狗（横）
    ("__PHOTO_C__", "photo-c.jpg", "image/jpeg"),   # 夜景运河
    ("__PHOTO_D__", "photo-d.jpg", "image/jpeg"),   # 黄昏山顶
    ("__CUTE_1__", "cinnamo-1.png", "image/png"),   # 挥手
    ("__CUTE_2__", "cinnamo-2.png", "image/png"),   # 眯眼偷笑
    ("__CUTE_3__", "cinnamo-3.png", "image/png"),   # 招手（拍立得上的贴纸）
    ("__CUTE_4__", "head.png", "image/png"),        # 大头照贴纸
    ("__CUTE_5__", "dog-1.png", "image/png"),       # 西高地
    ("__CUTE_6__", "dog-2.png", "image/png"),       # 博美
    ("__CUTE_7__", "dog-3.png", "image/png"),       # 哈士奇
    ("__CUTE_8__", "dog-4.png", "image/png"),       # 萨摩耶 1
    ("__CUTE_9__", "dog-5.png", "image/png"),       # 萨摩耶 2
    ("__CUTE_10__", "dog-6.png", "image/png"),      # 贵宾
    ("__CUTE_11__", "dog-7.png", "image/png"),      # 柯基
    ("__CUTE_12__", "dog-8.png", "image/png"),      # 金毛
]


def data_uri(name, mime):
    raw = open(os.path.join(ASSETS, name), "rb").read()
    return f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}", len(raw)


def main():
    out = DEFAULT_OUT
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
        if not os.path.isabs(out):
            out = os.path.join(os.getcwd(), out)

    html = open(SRC, encoding="utf-8").read()
    total = 0
    for token, name, mime in ASSET_MAP:
        if html.count(token) != 1:
            sys.exit(f"[FAIL] {token} 出现 {html.count(token)} 次，应该正好 1 次")
        uri, size = data_uri(name, mime)
        total += size
        html = html.replace(token, uri)

    left = [t for t, _, _ in ASSET_MAP if t in html]
    if left:
        sys.exit(f"[FAIL] 还有没替换的占位符: {left}")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    # 原子写入：先写临时文件再替换，避免浏览器读到写了一半的文件
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, out)
    print(f"assets: {len(ASSET_MAP)} ({total/1024:.0f} KB raw)")
    print(f"out:    {out}")
    print(f"size:   {os.path.getsize(out)/1024:.0f} KB")


if __name__ == "__main__":
    main()
