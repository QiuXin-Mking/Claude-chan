# -*- coding: utf-8 -*-
"""把 AI 生成的星芒纹理做成 PCB 底图（细线沉金），平铺到整板并合成预览。"""
import io
import numpy as np
import resvg_py
from PIL import Image, ImageFilter

CW, CH = 2494, 4994
SRC = "assets/generated/A_seamless_repeating_backgroun_2026-11-30T00-49-07.png"

# ---- 1. 读取纹理，裁掉右下角水印，取干净的一块作为 tile ----
im = Image.open(SRC).convert("L")
a = np.asarray(im)
print("src", im.size)
# 水印在右下角约 x>900,y>900；取左上 0:900 的干净区域，且要能无缝平铺
tile = a[:900, :900]

# ---- 2. 二值化提取细线，并适度加粗到可蚀刻线宽 ----
# 线条是亮色，背景近黑。阈值 60 提取
line = (tile > 55).astype(np.uint8) * 255
line_im = Image.fromarray(line)
# 膨胀让线宽从 ~1px 增至 ~5px（≈4mil，满足多数板厂最小蚀刻线宽）
line_im = line_im.filter(ImageFilter.MaxFilter(5))
line = (np.asarray(line_im) > 127).astype(np.uint8) * 255
print("tile ink %.2f%%" % ((line > 0).mean() * 100))

# ---- 3. 平铺到整板 ----
bg = np.zeros((CH, CW), np.uint8)
th, tw = line.shape
for y in range(0, CH, th):
    for x in range(0, CW, tw):
        h = min(th, CH - y)
        w = min(tw, CW - x)
        bg[y:y + h, x:x + w] = np.maximum(bg[y:y + h, x:x + w], line[:h, :w])
Image.fromarray(bg).save("BG-claude-starburst.png")
print("bg saved | ink %.2f%%" % ((bg > 0).mean() * 100))

# ---- 4. 合成预览：黑底 + 暗金底纹 + 亮金人物 + 白丝印组件 ----
svg = open("GOLD-claude-main.svg", encoding="utf-8").read()
png = resvg_py.svg_to_bytes(svg_string=svg, width=CW, height=CH)
gm = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[:, :, 3] > 127
silk = np.asarray(Image.open("SILK-claude-memes.png").convert("L")) > 127

out = np.full((CH, CW, 3), (17, 20, 16), dtype=np.uint8)
out[bg > 0] = (78, 66, 45)      # 底纹：暗金，压低亮度做层次
out[gm] = (216, 184, 110)       # 人物：亮金
out[silk] = (250, 250, 248)     # 组件：白丝印
Image.fromarray(out).save("PREVIEW-claude-layered.png")

# 缩略 & 局部
Image.fromarray(out).resize((748, 1498), Image.LANCZOS).save("_layered_overview.png")
Image.fromarray(out).crop((0, 900, CW, 2400)).resize((1247, 750), Image.LANCZOS).save("_layered_mid.png")
print("preview saved")
