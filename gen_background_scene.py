# -*- coding: utf-8 -*-
"""把 AI 生成的雨后屋顶场景转成 PCB 背景层，并合成新预览。

输出：
- BG-claude-scene-line.png   场景线稿层（0/255，细线沉金）
- BG-claude-scene-block.png  场景暗块层（0/255，大面积实心沉金）
- PREVIEW-claude-scene-main.png  场景背景 + 亮金人物（无丝印组件）
- PREVIEW-claude-scene.png       上面再加白丝印组件
"""
import io
import numpy as np
import resvg_py
from PIL import Image, ImageFilter

CW, CH = 2494, 4994
SRC = "assets/generated/Vertical_monochrome_anime_back_2026-11-30T01-23-54.png"

# ---- 1. 裁掉水印，按 1:2 裁切并铺满画布 ----
im = Image.open(SRC).convert("L")
w, h = im.size
crop_h = h - 96          # 底部水印条
crop_w = crop_h // 2     # 1:2
left = (w - crop_w) // 2
scene = im.crop((left, 0, left + crop_w, crop_h)).resize((CW, CH), Image.LANCZOS)
g = np.asarray(scene).astype(np.float32)

# ---- 2. 提取场景线稿 ----
# 用高斯高通抓云边、楼群、围栏、水洼反光；再膨胀到可蚀刻线宽
blur = np.asarray(
    Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.0))
).astype(np.float32)
edge = np.abs(g - blur)
line = (edge > 18).astype(np.uint8) * 255
line = np.asarray(Image.fromarray(line).filter(ImageFilter.MaxFilter(5)))
Image.fromarray(line).save("BG-claude-scene-line.png")

# ---- 3. 提取大块暗面，作为极暗金底块 ----
# 先腐蚀去掉细线噪声，再膨胀回大块云/水面阴影
block = (g < 72).astype(np.uint8) * 255
block = np.asarray(
    Image.fromarray(block)
    .filter(ImageFilter.MinFilter(11))
    .filter(ImageFilter.MaxFilter(11))
)
Image.fromarray(block).save("BG-claude-scene-block.png")

print("scene line ink %.2f%% | block ink %.2f%%" % (
    (line > 0).mean() * 100, (block > 0).mean() * 100))

# ---- 4. 合成预览 ----
svg = open("GOLD-claude-main.svg", encoding="utf-8").read()
png = resvg_py.svg_to_bytes(svg_string=svg, width=CW, height=CH)
gold = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[:, :, 3] > 127
silk = np.asarray(Image.open("SILK-claude-memes.png").convert("L")) > 127

# 板底近黑；场景暗块极暗金；场景线稿中等暗金；人物亮金；组件白丝印
base = np.full((CH, CW, 3), (12, 14, 12), dtype=np.uint8)
base[block > 0] = (30, 32, 26)
base[line > 0] = (72, 62, 44)
main = base.copy()
main[gold] = (216, 184, 110)
Image.fromarray(main).save("PREVIEW-claude-scene-main.png")

full = main.copy()
full[silk] = (250, 250, 248)
Image.fromarray(full).save("PREVIEW-claude-scene.png")

Image.fromarray(full).resize((748, 1498), Image.LANCZOS).save("_scene_overview.png")
print("previews saved")
