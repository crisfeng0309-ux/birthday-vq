"""Turn the raw photos in gift/照片原图/ into web-ready images in gift/photos/.

- respects EXIF orientation, resizes to a sane long edge, re-encodes (which also
  drops EXIF/GPS metadata — 别把定位一起送出去)
- spreads N photos evenly over the 10 stations (max 3 per station)
- a station with no photo keeps one labelled placeholder, so nothing breaks
- an optional 顺序.txt can pin a file to a station:  "3 02_xxx.jpg"
"""
import os
import re
import sys

from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
GIFT = os.path.dirname(HERE)
RAW = os.path.join(os.path.dirname(GIFT), "照片原图")
PHOTOS = os.path.join(GIFT, "photos")
MAX_EDGE = 1600
QUALITY = 86
STATIONS = 10
PER_STATION = 3
EXTS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")

sys.path.insert(0, HERE)
import make_placeholders  # noqa: E402


def natural_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def load_explicit():
    """顺序.txt: 每行  "<站点编号> <文件名>" """
    path = os.path.join(RAW, "顺序.txt")
    mapping = {}
    if not os.path.exists(path):
        return mapping
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"(\d+)\s+(.+)$", line)
        if not m:
            print(f"  [skip 顺序.txt] 看不懂这一行: {line}")
            continue
        slot = int(m.group(1))
        if not 1 <= slot <= STATIONS:
            print(f"  [skip 顺序.txt] 站点编号超过 {STATIONS}: {line}")
            continue
        mapping[m.group(2).strip()] = slot
    return mapping


def prepare(src, dst):
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        im = im.convert("RGB")
        w, h = im.size
        scale = min(1.0, MAX_EDGE / max(w, h))
        if scale < 1.0:
            im = im.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
        im.save(dst, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    return os.path.getsize(dst)


def main():
    os.makedirs(RAW, exist_ok=True)
    sources = [f for f in sorted(os.listdir(RAW), key=natural_key)
               if f.lower().endswith(EXTS)]
    explicit = load_explicit()

    surprise = None
    station_files = {}
    loose = []
    for f in sources:
        if re.search(r"(?i)surprise|彩蛋|藏", os.path.splitext(f)[0]):
            surprise = f
        elif f in explicit:
            station_files.setdefault(explicit[f], []).append(f)
        else:
            loose.append(f)

    total = len([f for f in sources])
    real = total - (1 if surprise else 0)
    if real == 0 and station_files == {}:
        print("没有找到照片，photos/ 保持占位图不动")
        return

    # 均摊：先每站 base 张，余数给前几站，上限 3 张
    base, rem = divmod(min(real, STATIONS * PER_STATION), STATIONS)
    plan = {i: base + (1 if i <= rem else 0) for i in range(1, STATIONS + 1)}
    for i in range(1, STATIONS + 1):
        plan[i] = min(plan[i], PER_STATION)
        plan[i] = max(plan[i], len(station_files.get(i, [])))

    # 显式指定的先放，剩下的按顺序补齐
    assign = {i: list(station_files.get(i, [])) for i in range(1, STATIONS + 1)}
    queue = list(loose)
    for i in range(1, STATIONS + 1):
        room = plan[i] - len(assign[i])
        assign[i].extend(queue[:room])
        queue = queue[room:]
    if queue:
        print(f"  [warn] 还有 {len(queue)} 张没排进去（每站最多 {PER_STATION} 张）")

    # 重建 photos/
    os.makedirs(PHOTOS, exist_ok=True)
    for f in os.listdir(PHOTOS):
        if f.lower().endswith(".jpg"):
            os.remove(os.path.join(PHOTOS, f))

    total_bytes = 0
    summary = []
    for i in range(1, STATIONS + 1):
        files = assign[i]
        if files:
            for k, f in enumerate(files, start=1):
                dst = os.path.join(PHOTOS, f"s{i:02d}-{k}.jpg")
                total_bytes += prepare(os.path.join(RAW, f), dst)
            summary.append(f"c{i:02d}:{len(files)}")
        else:
            # 没照片的站：留一张好看的占位
            dst = os.path.join(PHOTOS, f"s{i:02d}-1.jpg")
            make_placeholders.slot(1, PER_STATION, i, i - 1).save(
                dst, "JPEG", quality=88, optimize=True)
            total_bytes += os.path.getsize(dst)
            summary.append(f"c{i:02d}:占位")

    if surprise:
        dst = os.path.join(PHOTOS, "surprise.jpg")
        total_bytes += prepare(os.path.join(RAW, surprise), dst)
        print(f"  大雪花（彩蛋位）用的是: {surprise}")
    else:
        dst = os.path.join(PHOTOS, "surprise.jpg")
        make_placeholders.surprise().save(dst, "JPEG", quality=88, optimize=True)
        total_bytes += os.path.getsize(dst)

    print("station photos:", "  ".join(summary))
    print(f"written: {total_bytes / 1024:.0f} KB into {PHOTOS}")


if __name__ == "__main__":
    main()
