"""Claude 娘 PCB 粗线条版：从源头解决细发丝放大断裂与噪点。

源图：Convert_this_exact_character_i_2026-11-28T04-10-56.png
- 图生图 prompt 要求 THICK/BOLD/SMOOTH/CONTINUOUS 线条、头发用大块面粗曲线
  （不是细碎发丝）、阴影用实心黑块、禁一切细线/网点/噪点
- 粗线放大 2.3 倍不会断，从根本上避免木刻版细发丝断裂的问题
裁切 y=0..1410：保留完整裙摆荷叶边，去掉靴子。
二值化 LANCZOS + 阈值 140；人物宽 2400，严格 0/255。
输出 INK-claude-bold.png（不覆盖其它版本）。
"""
import os
from PIL import Image
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "assets/generated/Convert_this_exact_character_i_2026-11-28T04-10-56.png")
CW, CH = 2494, 4994
CUT_Y = 1410
PERSON_W = 2400
X_OFF = (CW - PERSON_W) // 2
Y_OFF = 420

THRESH = 140

src = Image.open(SRC).convert("L")
crop = src.crop((0, 0, src.width, CUT_Y))
scale = PERSON_W / crop.width
newh = int(crop.height * scale)

hi = np.asarray(crop.resize((PERSON_W, newh), Image.LANCZOS))
person = np.where(hi < THRESH, 0, 255).astype(np.uint8)

canvas = np.full((CH, CW), 255, dtype=np.uint8)
canvas[Y_OFF:Y_OFF + newh, X_OFF:X_OFF + PERSON_W] = person

img = Image.fromarray(canvas)
assert set(np.unique(canvas)).issubset({0, 255})
dst = os.path.join(OUT, "INK-claude-bold.png")
img.save(dst)
print(f"saved {dst} size={img.size} ink={float((canvas==0).mean()):.3f} "
      f"person=({PERSON_W},{newh}) x={X_OFF} y={Y_OFF} cut={CUT_Y}")
# 边界检查
ys, xs = np.where(canvas == 0)
print(f"bbox x={xs.min()}..{xs.max()} y={ys.min()}..{ys.max()}")
