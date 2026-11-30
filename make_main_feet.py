# -*- coding: utf-8 -*-
"""从粗线条源图生成「带脚」主图，并合成雨后屋顶场景预览。

复用 v1.0 bold 的全部参数（LANCZOS + 阈值 140、人物宽 2400、x=47 y=420），
只把裁切从 y=0..1410 改成完整 y=0..1536，让靴子保留下来；
再把 bold-fixed 的嘴角补线 diff 原样贴回，避免五官倒退。
"""
import io
import numpy as np
import potrace
import resvg_py
from PIL import Image, ImageFilter

CW, CH = 2494, 4994
SRC = "assets/generated/Convert_this_exact_character_i_2026-11-28T04-10-56.png"
THRESH = 140
PERSON_W = 2400
X_OFF = (CW - PERSON_W) // 2
Y_OFF = 420

# ---- 1. 全高人物二值化 ----
src = Image.open(SRC).convert("L")
newh = int(src.height * PERSON_W / src.width)
hi = np.asarray(src.resize((PERSON_W, newh), Image.LANCZOS))
person = np.where(hi < THRESH, 0, 255).astype(np.uint8)

canvas = np.full((CH, CW), 255, dtype=np.uint8)
canvas[Y_OFF:Y_OFF + newh, X_OFF:X_OFF + PERSON_W] = person

# ---- 2. 贴回 v1.0 的嘴角修补（bold -> bold-fixed 的 73px diff）----
bold = np.asarray(Image.open("INK-claude-bold.png").convert("L"))
fixed = np.asarray(Image.open("INK-claude-bold-fixed.png").convert("L"))
patch = bold != fixed
canvas[patch] = fixed[patch]

assert set(np.unique(canvas)).issubset({0, 255})
Image.fromarray(canvas).save("INK-claude-main-feet.png")
ys, xs = np.where(canvas == 0)
print(f"INK saved | person=({PERSON_W},{newh}) x={X_OFF} y={Y_OFF} "
      f"bbox=({xs.min()},{ys.min()})-({xs.max()},{ys.max()}) patch={int(patch.sum())}")

# ---- 3. 矢量化（所有子路径合并到同一 path，evenodd 挖孔）----
paths = list(potrace.Bitmap(Image.fromarray(canvas)).trace(
    turdsize=2, alphamax=1.0, opticurve=True))

def pt_str(p):
    return f"{p.x:.2f} {p.y:.2f}"

def path_d(path):
    segs = list(path)
    if not segs:
        return ""
    d = ["M " + pt_str(path.start_point)]
    for s in segs:
        if hasattr(s, "c1") and s.c1 is not None:
            d.append(f"C {pt_str(s.c1)} {pt_str(s.c2)} {pt_str(s.end_point)}")
        else:
            d.append("L " + pt_str(s.end_point))
    d.append("Z")
    return " ".join(d)

d_all = " ".join(path_d(p) for p in paths if path_d(p))
svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" '
    f'viewBox="0 0 {CW} {CH}">'
    f'<path d="{d_all}" fill="#000000" stroke="none" fill-rule="evenodd"/></svg>'
)
with open("GOLD-claude-main-feet.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print(f"SVG saved | paths={len(paths)} size={len(svg)}")

# ---- 4. 合成预览 ----
png = resvg_py.svg_to_bytes(svg_string=svg, width=CW, height=CH)
gold = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[:, :, 3] > 127
silk = np.asarray(Image.open("SILK-claude-memes.png").convert("L")) > 127

line = np.asarray(Image.open("BG-claude-scene-line.png").convert("L")) > 0
block = np.asarray(Image.open("BG-claude-scene-block.png").convert("L")) > 0

base = np.full((CH, CW, 3), (12, 14, 12), dtype=np.uint8)
base[block] = (30, 32, 26)
base[line] = (72, 62, 44)

plain = base.copy()
plain[gold] = (216, 184, 110)
Image.fromarray(plain).save("PREVIEW-claude-scene-feet-main.png")

full = plain.copy()
full[silk] = (250, 250, 248)
Image.fromarray(full).save("PREVIEW-claude-scene-feet.png")

Image.fromarray(full).resize((748, 1498), Image.LANCZOS).save("_scene_feet_overview.png")
print("previews saved")
