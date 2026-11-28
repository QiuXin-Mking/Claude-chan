"""Claude 娘 PCB 干净线稿版：用图生图重新生成的纯黑白线稿（无网点/排线噪点）。

源图：Convert_this_exact_character_i_2026-11-28T02-25-53.png
- 图生图以原图 p02-input.jpg 为输入、input_fidelity=high 锁定角色
- prompt 明确禁止 screentone/hatching/stippling/noise，阴影只用实心黑块
裁切 y=0..1460：保留完整裙摆荷叶边，去掉靴子与腿。
二值化沿用 LANCZOS 灰度放大 + 阈值 140；人物宽 2300，严格 0/255。
输出 INK-claude-clean.png（不覆盖旧版）。
"""
import os
from PIL import Image
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "assets/generated/Convert_this_exact_character_i_2026-11-28T02-25-53.png")
CW, CH = 2494, 4994
CUT_Y = 1460      # 裁掉靴子，保留完整裙摆
PERSON_W = 2300
X_OFF = (CW - PERSON_W) // 2
Y_OFF = 390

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
dst = os.path.join(OUT, "INK-claude-clean.png")
img.save(dst)
print(f"saved {dst} size={img.size} ink={float((canvas==0).mean()):.3f} "
      f"person=({PERSON_W},{newh}) x={X_OFF} y={Y_OFF} cut={CUT_Y}")
