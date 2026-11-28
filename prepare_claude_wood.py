"""Claude 娘 PCB 木刻版：头发内层/裙摆深褶皱用大面积实心黑块（=全沉金）。

源图：Convert_this_exact_character_i_2026-11-28T02-44-23.png
- 图生图以 p02-input.jpg 为输入、input_fidelity=high 锁定角色
- prompt 明确要求 woodcut 式大面积实心阴影块（黑块→PCB 全沉金），禁排线/网点/噪点
裁切 y=0..1395：保留完整裙摆荷叶边，去掉靴子（裙摆最低点约 y=1395）。
二值化沿用 LANCZOS 灰度放大 + 阈值 140；人物宽 2400，严格 0/255。
输出 INK-claude-wood.png（不覆盖其它版本）。
"""
import os
from PIL import Image
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "assets/generated/Convert_this_exact_character_i_2026-11-28T02-44-23.png")
CW, CH = 2494, 4994
CUT_Y = 1395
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
dst = os.path.join(OUT, "INK-claude-wood.png")
img.save(dst)
print(f"saved {dst} size={img.size} ink={float((canvas==0).mean()):.3f} "
      f"person=({PERSON_W},{newh}) x={X_OFF} y={Y_OFF} cut={CUT_Y}")
