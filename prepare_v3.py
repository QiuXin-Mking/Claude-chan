"""把 AI 生成的干净线稿二值化并配准到 PCB 画布。"""
import os
from PIL import Image
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "assets/generated/Clean_black_and_white_anime_li_2026-11-28T01-15-46.png")
CW, CH = 2494, 4994          # 目标画布
THRESH = 210                 # 二值阈值（线条=黑，背景=白）
BOTTOM_CROP = 90             # 裁掉右下角 AI 水印所在的底部条带

src = Image.open(SRC).convert("L")
w, h = src.size
src = src.crop((0, 0, w, h - BOTTOM_CROP))
a = np.asarray(src)

# 二值化：暗于阈值的像素 = 墨(0)，背景=白(255)
img = Image.fromarray(np.where(a < THRESH, 0, 255).astype(np.uint8))

# 关键：二值图用最近邻放大，保持线条连续（LANCZOS 会把细线插值成灰点）
scale = CW / img.width
newh = int(img.height * scale)
img = img.resize((CW, newh), Image.NEAREST)

canvas = Image.new("L", (CW, CH), 255)
x = 0
y = int(CH * 0.03)                            # 顶部留 3%
canvas.paste(img, (x, y))

arr = np.asarray(canvas)
assert set(np.unique(arr)).issubset({0, 255}), "非严格二值"

dst = os.path.join(OUT, "INK-rei-v3.png")
canvas.save(dst)
ink_frac = float((arr == 0).mean())
print(f"saved {dst}  size={canvas.size}  ink_fraction={ink_frac:.3f}")
print(f"placed at ({x},{y}) size=({CW},{newh}) threshold={THRESH}")
