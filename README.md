# 生日快乐，VQ 🎂

给 VQ 的 20 岁生日礼物：一片会下雪的星空，每收集 3 朵雪花点亮一座城市，十座城全部点亮后走进地球终章，最后是烟花和「20 岁」。

改自 [lydiamtier-design/starry-birthday](https://github.com/lydiamtier-design/starry-birthday)（MIT），原生 HTML/CSS/JS，零依赖、零构建工具、离线可看。

## 打开它

**`dist/生日快乐VQ.html`** —— 双击就开。不联网、不开服务器、不装任何东西。所有照片都内联在这一个文件里，拷 U 盘、发微信、丢手机里都能直接看。

每一站的样子：

| 开场 | 收集雪花 | 城市照片 | 20 岁 |
| --- | --- | --- | --- |
| ![](预览/01-开场.png) | ![](预览/03-城市照片.png) | | ![](预览/05-二十岁.png) |

## 流程

1. 一颗牡蛎，点「撬开它」进星空
2. 天上一直飘雪，点一下收一朵（顶部计数 + 进度条）
3. 每收 3 朵点亮一座城（10 座城 = 30 朵），点卡片看照片和一段话
4. 全部点亮 → 照片走马灯
5. 地球终章：莎士比亚那句「世界是我的牡蛎」+ 生日祝福 + 落款
6. 二十岁：金色「20」+ 祝福语 + 烟花
7. 角落里藏着两处彩蛋，不提示

手机竖屏优先，桌面也适配；尊重 `prefers-reduced-motion`。

## 目录

```
├─ dist/生日快乐VQ.html   ← 交付物（单文件，照片全部内联）
├─ gift/
│  ├─ content.json        ← 所有文案的唯一来源（名字/日期/十座城/便签）
│  ├─ src.html            ← 源码版（照片走 photos/ 相对路径，方便改）
│  ├─ photos/             ← 处理后的图（s01-1 … s10-3 + surprise）
│  └─ build/
│     ├─ src.orig.html    ← 上游模板原件（只读）
│     ├─ ingest.py        ← 原始照片 → photos/（转向、缩放、去 EXIF、均摊到十站）
│     ├─ personalize.py   ← 从 content.json 生成 src.html
│     ├─ build_single.py  ← photos/ 内联 → dist 单文件
│     ├─ verify.py        ← 17 项自检
│     └─ make_placeholders.py
└─ 预览/                  ← 无头浏览器实拍截图
```

## 改文案

只改 `gift/content.json`：

- `name` / `bday` / `bdayNum` / `birthYear` → 名字、日期、年龄、出生年
- `stations[]` → 每站的 `name`（城名）、`sub`、`note`、`date`、`need`（第几朵雪花解锁）
- `notes[]` → 收雪花时随机飘出来的便签

然后跑 `personalize.py` + `build_single.py`。

改城名之后要顺手改 `src.html` 里 `const MAP` 的经纬度，不然地球上的点和城名对不上。

## 换照片

原始照片放进 `照片原图/`（该目录已在 `.gitignore` 里，不进版本库），然后：

```powershell
cd gift/build
& $py ingest.py        # 处理照片并均摊：N 张 → 每站 base~base+1 张，上限 3
& $py personalize.py   # 重新生成 src.html
& $py build_single.py  # 重新打包单文件
& $py verify.py        # 自检必须 PASS
```

- 任意比例、任意文件名（`.jpg/.png/.webp`），按文件名自然排序分配
- 指定某张放第几站：`照片原图/顺序.txt` 里写 `3 02_xxx.jpg`
- 文件名带 `surprise` / `彩蛋` / `藏` 的进隐藏彩蛋位（大雪花）
- 照片按最长边 1600px 重编码，**EXIF / 手机定位一并丢掉**
- 站数固定 10；照片不足 30 张时按每站 1～3 张均摊，空的站留一张标注「把这张照片换成你们的一张」的占位卡

## 相对上游模板改了什么

1. 标题 / 开场 / 终章换成她的名字和日期，年份 `2006 → 至今 → 第 20 年`
2. 结尾大数字 `30` → `20`，注释里的「三十岁」全改「二十岁」
3. 祝福语 5 行（英文拆两行、末行金色高亮）
4. 模板只给前 4 行写入场动画 → 第 5 行会永远透明，补了 `nth-child(5)`
5. 模板有 3 处图片地址硬拼 `"photos/" + 文件名`，单文件版会碎图 → 改走 `pSrc()`
6. 第十站前的「解锁之前」闸门：模板是占位文案「这里放一段你写给对方的话」→ 换成「最后一站，慢一点」
7. 烟花底下的祝福语加暗色垫层 + 文字投影（原来糊在烟花上）
8. 十座城文案全部重写
9. 收雪花时的便签换成真正想说的话

每一条都在 `personalize.py` 的 `EDITS` 里，带断言，模板变了会立刻报错而不是悄悄产出半成品。

## 声音

模板不含背景音乐（避免版权），只有交互音效：收雪花、点亮城市、烟花、终章空灵音，全部浏览器实时合成，零音频文件。要加自己的歌，在 `initBgm` 里把 `window.ASSETS["audio/voice"]` 指向音频即可。

## 自检

`verify.py` 17 项：照片全部内联、代码引用的每个文件都真的内联了、没有孤立图、城名与经纬度表对得上、10 站齐全、`20` 在终章、日期、5 行祝福 + 动画、内联 JS 过 `node --check`、lxml 可解析、关键 section 齐全。

另外用无头 Edge（Chromium）真机渲染过 6 屏，`预览/` 里的截图就是从那上面拍的。

## 来源与许可

- 模板：[starry-birthday](https://github.com/lydiamtier-design/starry-birthday) © 2026 lydiamtier-design，MIT
- 本仓库的修改同样以 MIT 发布，见 [LICENSE](LICENSE)

照片属于私人内容，未随模板一起分发。
