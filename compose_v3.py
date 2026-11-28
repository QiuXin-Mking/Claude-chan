"""用 v3 干净线稿合成 EVA PCB 艺术板配色预览 + 生成元素二值图层。"""
import os
from PIL import Image, ImageDraw, ImageFont
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 2494, 4994
WHITE, BLACK = 255, 0

FONT_REG = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_CJK = r"C:\Windows\Fonts\simhei.ttf"

def load_font(path, size):
    return ImageFont.truetype(path, size)

def binarize(im):
    return im.point(lambda v: 0 if v < 128 else 255)

def hexgrid(d, cx, cy, cols, rows, r, fill=BLACK):
    dx, dy = r * 1.73, r * 1.5
    for row in range(rows):
        for col in range(cols):
            x = cx + col * dx + (r * 0.86 if row % 2 else 0)
            y = cy + row * dy
            d.ellipse([x - r, y - r, x + r, y + r], outline=fill, width=max(2, r // 5))

def draw_nerv(d, x, y, s=1.0):
    f = load_font(FONT_BOLD, int(70 * s))
    d.text((x, y), "NERV", font=f, fill=BLACK)
    d.line([(x, y + int(95*s)), (x + int(310*s), y + int(95*s))], fill=BLACK, width=max(2,int(5*s)))

def draw_sync(d, x, y, s=1.0):
    f = load_font(FONT_BOLD, int(58 * s))
    f2 = load_font(FONT_BOLD, int(90 * s))
    d.text((x, y), "SYNC", font=f, fill=BLACK)
    d.text((x, y + int(70*s)), "400%", font=f2, fill=BLACK)
    bw, bh = int(360*s), int(26*s)
    d.rectangle([x, y + int(180*s), x + bw, y + int(180*s) + bh], outline=BLACK, width=max(2,int(4*s)))
    d.rectangle([x, y + int(180*s), x + int(bw*0.9), y + int(180*s) + bh], fill=BLACK)

def draw_unit(d, x, y, txt="00", s=1.0):
    f = load_font(FONT_BOLD, int(150 * s))
    d.rounded_rectangle([x, y, x + int(300*s), y + int(230*s)], radius=int(30*s), outline=BLACK, width=max(2,int(6*s)))
    bb = d.textbbox((0,0), txt, font=f)
    tw, th = bb[2]-bb[0], bb[3]-bb[1]
    d.text((x + (int(300*s)-tw)//2, y + (int(230*s)-th)//2 - int(th*0.1)), txt, font=f, fill=BLACK)
    f2 = load_font(FONT_BOLD, int(44*s))
    d.text((x + int(40*s), y + int(250*s)), "UNIT", font=f2, fill=BLACK)

def draw_lance(d, x, y, length=560, s=1.0):
    # 朗基努斯之枪：双头长矛
    d.line([(x, y), (x + length, y)], fill=BLACK, width=max(3,int(8*s)))
    # 两端箭头
    for dx, sign in [(0, 1), (length, -1)]:
        d.polygon([(x+dx, y), (x+dx+sign*int(70*s), y-int(30*s)), (x+dx+sign*int(70*s), y+int(30*s))], fill=BLACK)
    # 中段环
    for k in (0.35, 0.65):
        cx = x + int(length*k)
        d.ellipse([cx-int(22*s), y-int(22*s), cx+int(22*s), y+int(22*s)], outline=BLACK, width=max(2,int(5*s)))

def draw_smile(d, x, y, s=1.0):
    f = load_font(FONT_CJK, int(52 * s))
    d.text((x, y), "笑", font=f, fill=BLACK)
    r = int(42*s)
    for i, mouth_y in enumerate((18, 0, -18)):
        cx = x + int(20*s) + i * int(130*s)
        cy = y + int(150*s)
        d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=BLACK, width=max(2,int(4*s)))
        # 眼睛
        d.ellipse([cx-int(16*s), cy-int(12*s), cx-int(6*s), cy-int(2*s)], fill=BLACK)
        d.ellipse([cx+int(6*s), cy-int(12*s), cx+int(16*s), cy-int(2*s)], fill=BLACK)
        # 嘴
        my = cy + int(mouth_y*s) + int(16*s)
        if i == 0:
            d.arc([cx-int(16*s), my-int(14*s), cx+int(16*s), my+int(14*s)], 200, 340, fill=BLACK, width=max(2,int(3*s)))
        elif i == 1:
            d.line([(cx-int(14*s), my), (cx+int(14*s), my)], fill=BLACK, width=max(2,int(3*s)))
        else:
            d.arc([cx-int(16*s), my-int(20*s), cx+int(16*s), my+int(14*s)], 20, 160, fill=BLACK, width=max(2,int(3*s)))

def draw_lcl(d, x, y, s=1.0):
    f = load_font(FONT_BOLD, int(72 * s))
    d.text((x, y), "LCL", font=f, fill=BLACK)
    # 靶心
    cx, cy = x + int(90*s), y + int(180*s)
    r = int(80*s)
    for rr in (r, int(r*0.66), int(r*0.33)):
        d.ellipse([cx-rr, cy-rr, cx+rr, cy+rr], outline=BLACK, width=max(2,int(4*s)))
    d.line([(cx-r-20, cy), (cx+r+20, cy)], fill=BLACK, width=max(2,int(3*s)))
    d.line([(cx, cy-r-20), (cx, cy+r+20)], fill=BLACK, width=max(2,int(3*s)))

def draw_ic(d, x, y, w, h, pins, s=1.0):
    d.rectangle([x, y, x+w, y+h], outline=BLACK, width=max(2,int(5*s)))
    pin = w // (pins*2+1)
    for i in range(pins):
        px = x + pin*(2*i+1)
        d.line([(px, y-int(28*s)), (px, y)], fill=BLACK, width=max(2,int(4*s)))
        d.line([(px, y+h), (px, y+h+int(28*s))], fill=BLACK, width=max(2,int(4*s)))
    f = load_font(FONT_BOLD, int(48*s))
    d.text((x+w//2-40, y+h//2-24), "EVA", font=f, fill=BLACK)

def draw_vias(d, x, y, cols, rows, gap, s=1.0):
    r = int(22*s)
    for i in range(cols):
        for j in range(rows):
            cx, cy = x+i*gap, y+j*gap
            d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=BLACK, width=max(2,int(4*s)))
            d.ellipse([cx-int(8*s), cy-int(8*s), cx+int(8*s), cy+int(8*s)], fill=BLACK)

def draw_gear(d, cx, cy, r, teeth, s=1.0):
    import math
    pts = []
    for i in range(teeth*2):
        ang = 2*math.pi*i/(teeth*2)
        rr = r if i%2==0 else int(r*0.82)
        pts.append((cx+rr*math.cos(ang), cy+rr*math.sin(ang)))
    d.polygon(pts, outline=BLACK)
    d.ellipse([cx-int(r*0.35), cy-int(r*0.35), cx+int(r*0.35), cy+int(r*0.35)], outline=BLACK, width=max(2,int(4*s)))

def draw_target(d, cx, cy, r, s=1.0):
    for rr in (r, int(r*0.7), int(r*0.4)):
        d.ellipse([cx-rr, cy-rr, cx+rr, cy+rr], outline=BLACK, width=max(2,int(4*s)))
    d.line([(cx-r-20,cy),(cx+r+20,cy)], fill=BLACK, width=max(2,int(3*s)))
    d.line([(cx,cy-r-20),(cx,cy+r+20)], fill=BLACK, width=max(2,int(3*s)))

def build_elements():
    """返回精选元素二值图层（黑=图形）。人物占 3%~73% 高度，元素放两侧与底部。"""
    elems = Image.new("L", (W, H), WHITE)
    d = ImageDraw.Draw(elems)
    # 顶部两侧
    draw_nerv(d, 180, 260, 1.0)
    hexgrid(d, 2280, 300, 3, 4, 34, BLACK)
    draw_unit(d, 180, 620, "00", 1.0)
    draw_sync(d, 2060, 900, 1.0)
    # 中部两侧
    draw_lance(d, 1960, 1900, 460, 1.0)
    draw_gear(d, 300, 2100, 110, 12, 1.0)
    draw_ic(d, 2100, 2380, 300, 300, 6, 1.0)
    draw_vias(d, 200, 2650, 4, 3, 90, 1.0)
    # 底部元素（人物结束于 ~3670，底部留白充足）
    draw_smile(d, 260, 4020, 1.6)
    draw_lcl(d, 1900, 4080, 1.4)
    draw_target(d, 1200, 4620, 90, 1.0)
    return binarize(elems)

def build_sheet():
    """全部元素贴纸页。"""
    sheet = Image.new("L", (1400, 2600), WHITE)
    d = ImageDraw.Draw(sheet)
    draw_nerv(d, 120, 100, 1.4)
    hexgrid(d, 1120, 120, 4, 5, 34, BLACK)
    draw_sync(d, 120, 340, 1.4)
    draw_unit(d, 1120, 360, "00", 1.2)
    draw_lance(d, 120, 720, 560, 1.2)
    draw_smile(d, 120, 1050, 1.5)
    draw_lcl(d, 1000, 1080, 1.3)
    draw_ic(d, 120, 1450, 300, 300, 6, 1.2)
    draw_vias(d, 700, 1480, 4, 3, 90, 1.2)
    draw_gear(d, 1150, 1600, 110, 12, 1.2)
    draw_target(d, 1150, 2050, 90, 1.2)
    return binarize(sheet)

def main():
    ink = Image.open(os.path.join(OUT, "INK-rei-v3.png")).convert("L")
    elems = build_elements()
    elems.save(os.path.join(OUT, "ELEMENTS-selected-v3.png"))
    build_sheet().save(os.path.join(OUT, "ELEMENTS-sheet-v3.png"))

    # 配色预览：黑板底 + 金色人物线 + 白色丝印元素
    bg = (17, 20, 16); gold = (216, 184, 110); silk = (255, 255, 255)
    a = np.asarray(ink); e = np.asarray(elems)
    out = np.full((H, W, 3), bg, dtype=np.uint8)
    out[a == 0] = gold
    out[e == 0] = silk
    Image.fromarray(out).save(os.path.join(OUT, "PREVIEW-composite-v3.png"))
    print("saved ELEMENTS-selected-v3.png, ELEMENTS-sheet-v3.png, PREVIEW-composite-v3.png")

if __name__ == "__main__":
    main()
