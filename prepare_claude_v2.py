"""Claude 娘线稿二值化 v2：修正两处缺陷。

v1 问题（见 diag-threshold-face.png / diag-scaling.png）：
  1) 阈值 180 太高，源图 20% 中间灰被填实，脸部糊成金块；
  2) 先在 1024px 二值化再 NEAREST 放大，线条呈阶梯锯齿。

v2 改进（参数网格对比见 diag-cand-face.png / diag-cand-skirt.png）：
  1) 先 LANCZOS 放大灰度到目标尺寸，再二值化 -> 消除 NEAREST 阶梯锯齿；
  2) 阈值从 180 降到 140 -> 脸部不再糊成金块，五官与裙摆花纹都保住。
     试过对比拉伸(1.2/1.3)，反而吃掉浅灰细花纹，故放弃，用纯全局阈值。
不覆盖 v1，输出 INK-claude-v2.png。
"""
import os
from PIL import Image
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "assets/generated/Convert_this_exact_character_i_2026-11-28T02-00-24.png")
CW, CH = 2494, 4994
PERSON_W = 2120
X_OFF = (CW - PERSON_W) // 2
Y_OFF = 480

THRESH = 140    # 全局阈值：脸部清晰、裙摆花纹完整、不糊成金块的平衡点

src = Image.open(SRC).convert("L")
scale = PERSON_W / src.width
newh = int(src.height * scale)

# ── 改进 1：先在灰度域高分辨率放大（LANCZOS），消除 NEAREST 阶梯锯齿 ──
hi = np.asarray(src.resize((PERSON_W, newh), Image.LANCZOS))

# ── 改进 2：阈值 180->140，避免浅灰排线被填实糊成金块 ──
person = np.where(hi < THRESH, 0, 255).astype(np.uint8)  # 0=墨, 255=空

canvas = np.full((CH, CW), 255, dtype=np.uint8)
canvas[Y_OFF:Y_OFF + newh, X_OFF:X_OFF + PERSON_W] = person

img = Image.fromarray(canvas)
assert set(np.unique(canvas)).issubset({0, 255})
dst = os.path.join(OUT, "INK-claude-v2.png")
img.save(dst)
print(f"saved {dst} size={img.size} ink={float((canvas==0).mean()):.3f} "
      f"person=({PERSON_W},{newh}) thresh={THRESH}")
