"""带 screentone 阴影的凶真线稿：二值化配准到 PCB 画布。"""
import os
from PIL import Image
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "assets/generated/Convert_this_exact_character_i_2026-11-28T01-39-03.png")
CW, CH = 2494, 4994
THRESH = 180

src = Image.open(SRC).convert("L")
a = np.asarray(src)
img = Image.fromarray(np.where(a < THRESH, 0, 255).astype(np.uint8))

scale = CW / img.width
newh = int(img.height * scale)
img = img.resize((CW, newh), Image.NEAREST)

canvas = Image.new("L", (CW, CH), 255)
y = (CH - newh) // 2
canvas.paste(img, (0, y))

arr = np.asarray(canvas)
assert set(np.unique(arr)).issubset({0, 255})
dst = os.path.join(OUT, "INK-okabe-shaded.png")
canvas.save(dst)
print(f"saved {dst} size={canvas.size} ink_fraction={float((arr==0).mean()):.3f} placed_y={y}")
