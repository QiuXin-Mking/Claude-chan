"""图生图版凶真线稿：二值化配准到 PCB 画布。"""
import os
from PIL import Image
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "assets/generated/Convert_this_exact_character_i_2026-11-28T01-33-46.png")
CW, CH = 2494, 4994
THRESH = 200

src = Image.open(SRC).convert("L")
a = np.asarray(src)
img = Image.fromarray(np.where(a < THRESH, 0, 255).astype(np.uint8))

# 图是方形 1024x1024，按宽度放大到画布宽，高度约 2494
scale = CW / img.width
newh = int(img.height * scale)
img = img.resize((CW, newh), Image.NEAREST)

canvas = Image.new("L", (CW, CH), 255)
y = (CH - newh) // 2          # 垂直居中，上下各约 1250px 留白放元素
canvas.paste(img, (0, y))

arr = np.asarray(canvas)
assert set(np.unique(arr)).issubset({0, 255})
dst = os.path.join(OUT, "INK-okabe-v3.png")
canvas.save(dst)
print(f"saved {dst} size={canvas.size} ink_fraction={float((arr==0).mean()):.3f} placed_y={y} newh={newh}")
