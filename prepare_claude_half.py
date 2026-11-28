"""Claude 娘半身版：裁掉膝盖以下（源图 y>=1350 的腿脚），人物放大到宽 2300。

沿用 v2 的二值化（先 LANCZOS 放大灰度 → 全局阈值 140），保证五官与花纹清晰。
裁切位置 1350：保留完整裙摆荷叶边，去掉下方腿脚，是长裙角色"膝盖以下"的自然切点。
不覆盖全身版，输出 INK-claude-half.png。
"""
import os
from PIL import Image
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "assets/generated/Convert_this_exact_character_i_2026-11-28T02-00-24.png")
CW, CH = 2494, 4994
CUT_Y = 1350        # 源图裁切：0..1350，去掉下方腿脚
PERSON_W = 2494     # 再放大一档：铺满板宽，人物更聚焦
X_OFF = (CW - PERSON_W) // 2   # = 0
Y_OFF = 360         # 顶部让出标题区后尽量上提，底部距信息框仍有余量

THRESH = 140

src = Image.open(SRC).convert("L")
crop = src.crop((0, 0, src.width, CUT_Y))
scale = PERSON_W / crop.width
newh = int(crop.height * scale)

# 先 LANCZOS 放大灰度 → 再全局阈值二值化（v2 修正方案）
hi = np.asarray(crop.resize((PERSON_W, newh), Image.LANCZOS))
person = np.where(hi < THRESH, 0, 255).astype(np.uint8)

canvas = np.full((CH, CW), 255, dtype=np.uint8)
canvas[Y_OFF:Y_OFF + newh, X_OFF:X_OFF + PERSON_W] = person

img = Image.fromarray(canvas)
assert set(np.unique(canvas)).issubset({0, 255})
dst = os.path.join(OUT, "INK-claude-half.png")
img.save(dst)
print(f"saved {dst} size={img.size} ink={float((canvas==0).mean()):.3f} "
      f"person=({PERSON_W},{newh}) x={X_OFF} y={Y_OFF} cut={CUT_Y}")
