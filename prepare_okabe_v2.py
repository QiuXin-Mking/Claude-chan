"""把生成的凤凰院凶真线稿二值化配准到 PCB 画布（复用 v3 处理逻辑）。"""
import os
from PIL import Image
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "assets/generated/Clean_black_and_white_manga_li_2026-11-28T01-25-51.png")
CW, CH = 2494, 4994
THRESH = 210

src = Image.open(SRC).convert("L")
a = np.asarray(src)
img = Image.fromarray(np.where(a < THRESH, 0, 255).astype(np.uint8))

# 最近邻放大保线 + 配准到画布（顶部 3% 留白）
scale = CW / img.width
newh = int(img.height * scale)
img = img.resize((CW, newh), Image.NEAREST)
canvas = Image.new("L", (CW, CH), 255)
y = int(CH * 0.03)
canvas.paste(img, (0, y))

arr = np.asarray(canvas)
assert set(np.unique(arr)).issubset({0, 255})
dst = os.path.join(OUT, "INK-okabe-v2.png")
canvas.save(dst)
print(f"saved {dst} size={canvas.size} ink_fraction={float((arr==0).mean()):.3f} placed_y={y} newh={newh}")
