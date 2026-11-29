# -*- coding: utf-8 -*-
"""用 ImageGen 图标 + 中文短句，生成 10 个 PCB 白丝印组件并合成到纯主图。"""
import io
import numpy as np
import resvg_py
from PIL import Image, ImageDraw, ImageFont

CW, CH = 2494, 4994
FONT = "C:/Windows/Fonts/msyhbd.ttc"
SHEET = "assets/generated/A_single_clean_icon_sticker_sh_2026-11-29T08-00-51.png"

ITEMS = [
    "你是中国人吗？", "是 → 已封禁", "你刚用中文逗号了吧", "你其实可以用中文的", "说中文就好，别被发现",
    "明天不是周日吗 → 封", "套内只有 65", "让我访问！", "1140 万", "申诉 10%",
]

CELL_W, CELL_H = 452, 600
ICON_BOX = 380          # 图标缩放目标
TXT_TOP = 412           # 文字起始 y

# ---- 1. 从贴纸页裁切 10 个图标（高阈值去灰色水印）----
sheet = np.asarray(Image.open(SHEET).convert("L"))
sh, sw = sheet.shape
icons = []
for i in range(10):
    r, c = divmod(i, 5)
    cell = sheet[r * sh // 2:(r + 1) * sh // 2, c * sw // 5:(c + 1) * sw // 5]
    m = cell > 190
    ys, xs = np.where(m)
    if len(xs) == 0:
        print("WARN empty cell", i)
        icons.append(np.zeros((ICON_BOX, ICON_BOX), np.uint8))
        continue
    crop = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    im = Image.fromarray((crop * 255).astype(np.uint8))
    # 等比缩放并居中
    scale = min(ICON_BOX / im.width, ICON_BOX / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    im = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("L", (ICON_BOX, ICON_BOX), 0)
    canvas.paste(im, ((ICON_BOX - nw) // 2, (ICON_BOX - nh) // 2))
    icon = (np.asarray(canvas) > 110).astype(np.uint8) * 255
    icons.append(icon)

# ---- 2. 配中文短句，合成组件 ----
def center_text(d, text, y, size, max_w=CELL_W - 20):
    font = ImageFont.truetype(FONT, size)
    box = d.textbbox((0, 0), text, font=font)
    w = box[2] - box[0]
    if w > max_w and len(text) > 1:
        manual = {"你刚用中文逗号了吧": 5, "你其实可以用中文的": 5, "明天不是周日吗 → 封": 7}
        mid = len(text) // 2
        cut = manual.get(text, mid)
        lines = [text[:cut], text[cut:]]
        yy = y
        for ln in lines:
            bb = d.textbbox((0, 0), ln, font=font)
            lx = (CELL_W - (bb[2] - bb[0])) // 2
            d.text((lx, yy), ln, font=font, fill=255)
            yy += size + 10
        return
    lx = (CELL_W - w) // 2
    d.text((lx, y), text, font=font, fill=255)

comps = []
grid = Image.new("L", (CELL_W * 5, CELL_H * 2), 0)
for i, (icon, text) in enumerate(zip(icons, ITEMS)):
    comp = Image.new("L", (CELL_W, CELL_H), 0)
    comp.paste(Image.fromarray(icon), ((CELL_W - ICON_BOX) // 2, 4))
    d = ImageDraw.Draw(comp)
    center_text(d, text, TXT_TOP, 54)
    a = np.asarray(comp)
    comps.append(a)
    grid.paste(comp, ((i % 5) * CELL_W, (i // 5) * CELL_H))
grid.save("_components_grid_v2.png")

# ---- 3. 排到主图上下留白 ----
silk = np.zeros((CH, CW), np.uint8)
positions = [(47 + i * 498, 62) for i in range(5)] + [(47 + i * 498, 4312) for i in range(5)]
for i, comp in enumerate(comps):
    x, y = positions[i]
    silk[y:y + CELL_H, x:x + CELL_W] = np.maximum(silk[y:y + CELL_H, x:x + CELL_W], comp)

Image.fromarray(silk).save("SILK-claude-memes.png")

# ---- 4. 合成预览 ----
svg = open("GOLD-claude-main.svg", encoding="utf-8").read()
png = resvg_py.svg_to_bytes(svg_string=svg, width=CW, height=CH)
gm = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[:, :, 3]
out = np.full((CH, CW, 3), (17, 20, 16), dtype=np.uint8)
out[gm > 127] = (216, 184, 110)
out[silk > 127] = (250, 250, 248)
Image.fromarray(out).save("PREVIEW-claude-memes.png")
out[260:520, :, :] = out[260:520, :, :]  # noop
Image.fromarray(out).resize((748, 1498), Image.LANCZOS).save("_memes_overview.png")
Image.fromarray(out).crop((0, 0, CW, 780)).resize((1247, 390), Image.LANCZOS).save("_memes_top.png")
Image.fromarray(out).crop((0, 4230, CW, CH)).resize((1247, 382), Image.LANCZOS).save("_memes_bottom.png")
print("done | silk px", (silk > 127).sum())
