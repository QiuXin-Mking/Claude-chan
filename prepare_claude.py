"""Claude 娘精细线稿：二值化配准到 PCB 画布。全身竖版，居中铺满。"""
import os
from PIL import Image
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "assets/generated/Convert_this_exact_character_i_2026-11-28T02-00-24.png")
CW, CH = 2494, 4994
THRESH = 180
PERSON_W = 2120          # 全身立绘铺满主体宽度，两侧各留约 187px 给 UI
X_OFF = (CW - PERSON_W) // 2
Y_OFF = 480              # 顶部留标题区，人物主体约 3770px 高

src = Image.open(SRC).convert("L")
a = np.asarray(src)
img = Image.fromarray(np.where(a < THRESH, 0, 255).astype(np.uint8))

scale = PERSON_W / img.width
newh = int(img.height * scale)
img = img.resize((PERSON_W, newh), Image.NEAREST)

canvas = Image.new("L", (CW, CH), 255)
canvas.paste(img, (X_OFF, Y_OFF))

arr = np.asarray(canvas)
assert set(np.unique(arr)).issubset({0, 255})
dst = os.path.join(OUT, "INK-claude.png")
canvas.save(dst)
print(f"saved {dst} size={canvas.size} ink_fraction={float((arr==0).mean()):.3f} person_wh=({PERSON_W},{newh}) x={X_OFF} y={Y_OFF}")
