"""凤凰院凶真线稿的 EVA 元素布局 + PCB 配色预览。

人物占据画布上半部（y≈149~3890），元素全部安排在顶部/底部留白区，不压人物。
元素绘制函数复用 compose_v3.py。
"""
import os
import sys
from PIL import Image, ImageDraw
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, OUT)
from compose_v3 import (
    W, H, WHITE, BLACK, draw_nerv, hexgrid, draw_sync, draw_unit,
    draw_lance, draw_smile, draw_lcl, draw_ic, draw_vias, draw_gear,
    draw_target, binarize,
)

def build_elements():
    elems = Image.new("L", (W, H), WHITE)
    d = ImageDraw.Draw(elems)
    # 顶部留白区（y < 800，人物头顶约在 y=800）
    draw_nerv(d, 180, 220, 1.0)
    hexgrid(d, 2280, 240, 3, 4, 34, BLACK)
    draw_unit(d, 180, 500, "00", 0.95)
    draw_sync(d, 1800, 470, 0.95)
    # 底部留白区（y > 3900）
    draw_smile(d, 200, 4020, 1.5)
    draw_lcl(d, 1780, 4060, 1.3)
    draw_lance(d, 240, 4480, 460, 1.0)
    draw_ic(d, 200, 4680, 260, 240, 5, 0.85)
    draw_vias(d, 700, 4700, 3, 2, 80, 0.9)
    draw_gear(d, 1180, 4720, 110, 12, 0.95)
    draw_target(d, 2180, 4700, 90, 1.0)
    return binarize(elems)

def main():
    ink = Image.open(os.path.join(OUT, "INK-okabe-v2.png")).convert("L")
    elems = build_elements()
    elems.save(os.path.join(OUT, "ELEMENTS-okabe.png"))

    bg = (17, 20, 16); gold = (216, 184, 110); silk = (255, 255, 255)
    a = np.asarray(ink); e = np.asarray(elems)
    out = np.full((H, W, 3), bg, dtype=np.uint8)
    out[a == 0] = gold
    out[e == 0] = silk
    Image.fromarray(out).save(os.path.join(OUT, "PREVIEW-okabe-final.png"))
    print("saved ELEMENTS-okabe.png, PREVIEW-okabe-final.png")

if __name__ == "__main__":
    main()
