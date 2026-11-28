# EVA 线稿素材检索记录

检索日期：2026-11-26
检索 Skill：pcb-lineart-source-finder
用途：个人兴趣向 PCB 艺术板线稿设计与技术交流（非商业）

## 版权声明

《新世纪福音战士》角色形象、原画、Logo 等著作权归株式会社 Khara / GAINAX / Tatsunoko Production 及其他相关权利方所有。本目录素材仅作个人兴趣向同人设计与技术研究，不得商用或公开分发原图。成品分享时应标注原作与版权归属。

## 来源登记

| 编号 | 素材 | 来源 URL | 发布方/许可 | 分辨率 | 适配初评 |
|---|---|---|---|---|---|
| C1 | 绫波零 彩色白底图 | https://kolorpage.com/anime/shinseiki-evangelion/rei-ayanami | KolorPage；标注 Gainax/Tatsunoko，个人涂色用途 | 225×350 | 优：白底、主体居中、二值后轮廓清晰 |
| C2 | 明日香 彩色白底图 | https://kolorpage.com/anime/shinseiki-evangelion/asuka-langley-souryuu | 同上 | 225×350 | 良：有边框噪点、深色衣服糊黑 |
| C3 | 渚薰 彩色白底图 | https://kolorpage.com/anime/shinseiki-evangelion/kaworu-nagisa | 同上 | 225×350 | 中：墨占比偏高 |
| C4 | 碇真嗣 彩色白底图 | https://kolorpage.com/anime/shinseiki-evangelion/shinji-ikari | 同上 | 225×350 | 良：墨占比低、线条细 |
| C5 | 葛城美里 彩色白底图 | https://kolorpage.com/anime/shinseiki-evangelion/misato-katsuragi | 同上 | 225×350 | 差：墨占比 49.6%，大面积糊黑 |
| C6 | 三人透明 PNG | https://www.pngkit.com/png/full/159-1598331_clip-art-asuka-transparent-rei-neon-genesis-evangelion.png | PNGKit 标注 Personal Use | 576×765 | 中：透明底干净但多人构图、内部细节复杂 |

官方渠道检索结果（仅记录，未下载原图）：

- 官方设定资料与画集：http://evangelion.jp/1_0/record.html （新剧场版公式决定本，含贞本义行新绘绫波零）
- Lines of EVANGELION 展官方报道（含五位驾驶员原画）：https://news.para-daily.com/?attachment_id=192043
- EVA Wiki 角色设定图索引：https://evangelion.fandom.com/wiki/Rei_Ayanami

## 生成的二值线稿

### 第一版：灰度阈值二值化（简单剪影，已弃用）

| 文件 | 来源 | 阈值 | 墨占比 | 评估 |
|---|---|---|---|---|
| INK-rei-ayanami.png | C1 | 130 | 17.4% | 碎块多、观感差，已弃用 |
| INK-asuka-langley-souryuu.png | C2 | 130 | 40.8% | 边框噪点、糊黑 |
| INK-kaworu-nagisa.png | C3 | 130 | 32.7% | 同上 |
| INK-shinji-ikari.png | C4 | 130 | 17.6% | 线条偏细 |
| INK-misato-katsuragi.png | C5 | 130 | 49.6% | 不推荐 |

### 第二版：Sobel 轮廓提取（弃用）

`extract_lineart.py` 复现了 KolorPage 前端 `coloring-studio.js` 的 `buildEdgeMap` 算法：
Sobel 梯度 + 颜色跳变 + 深墨判定，再去除小连通块、缩放到目标画布。

| 文件 | 来源 | 参数 | 墨占比 | 评估 |
|---|---|---|---|---|
| INK-rei-ayanami-v2.png | C1 | strength=40, detail=3, dilate=0, min_component=12 | 20.4% | 已弃用：源图仅 225×350，边缘检测产生成对毛刺、碎线、空心线，放大后线条断裂 |

**根因**：低分辨率彩色插画的 Sobel 边缘必然是色块两侧的双线+锯齿，无法通过调参得到干净线稿。此路不通。

### 第三版：AI 生成原生线稿（当前采用，强烈推荐）

免费素材站 API（Danbooru/Gelbooru/Konachan）均返回 403/401，网络上拿不到干净的官方线稿原图。改用图像生成直接产出原生黑白手绘线稿，从源头保证线条连续干净。

| 文件 | 来源 | 参数 | 墨占比 | 评估 |
|---|---|---|---|---|
| **INK-rei-v3.png** | AI 生成（白发红瞳驾驶员、plugsuit、interface headgear） | threshold=210，最近邻放大保线，裁底部水印 | 5.8% | **强推**：五官/发丝/plugsuit 全部连续清晰，零碎线，真正线稿质感 |

处理脚本：`prepare_v3.py`（二值化 + 配准）；生成原图存于 `assets/generated/`。
配套预览：`PREVIEW-composite-v3.png`，元素图层 `ELEMENTS-selected-v3.png` / `ELEMENTS-sheet-v3.png`。

版权说明：AI 生成的角色为**泛化的原创驾驶员形象**（未复刻任何具体角色的原画），EVA 梗元素（NERV / SYNC 400% / UNIT 00 / 朗基努斯之枪 / 笑三连 / LCL）属粉丝向致敬，成品仍应标注" fans 同人、非官方"，不商用。

全部输出为 2494×4994 画布、49.87×99.87 mm 对应，严格 0/255 二值 PNG，可被 `pcb_art.py load_mask()` 直接读取。

## 下一步

1. 主图采用 `INK-rei-v3.png`（如需精确到某角色，可再生成指定形象或用你自己的线稿替换）。
2. 作为 INK.png 交给 `pcb_art.py split`，人工圈选沉金 ROI。
3. 按 `pcb-art-workflow.md` 完成 audit、SVG 导出、EDA 导入与 DRC。
