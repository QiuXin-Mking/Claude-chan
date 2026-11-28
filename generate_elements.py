#!/usr/bin/env python3
"""生成 EVA 梗元素与小部件图层，并合成 PCB 艺术板预览。

输出：
  ELEMENTS-sheet.png      元素贴纸页（所有元素整齐排列，供挑选）
  PREVIEW-composite.png   人物 + 精选元素的配色合成预览（非生产层）

所有二值图层为 2494x4994、严格 0/255，可接入 pcb_art.py。
"""

from PIL import Image, ImageDraw, ImageFont
import math
import os

OUT = r"C:\Users\Administrator\WorkBuddy\2026-11-26-16-53-50\eva-lineart"
W, H = 2494, 4994
BLACK, WHITE = 0, 255

F = r"C:\Windows\Fonts"
fn_en = os.path.join(F, "arial.ttf")
fn_zh = os.path.join(F, "msyh.ttc")
fn_mono = os.path.join(F, "consola.ttf")

font_huge = ImageFont.truetype(fn_en, 280)
font_big = ImageFont.truetype(fn_en, 180)
font_mid = ImageFont.truetype(fn_en, 110)
font_small = ImageFont.truetype(fn_mono, 70)
font_zh = ImageFont.truetype(fn_zh, 120)
font_zh_sm = ImageFont.truetype(fn_zh, 75)


def hex_corners(cx, cy, r, rot=0):
    return [(cx + r * math.cos(math.radians(rot + 60 * i)),
             cy + r * math.sin(math.radians(rot + 60 * i))) for i in range(6)]


def nerv_logo(d, x, y, s=1.0, fill=BLACK, width=10):
    # 六边形外框 + 中央竖线 + NERV 文字
    pts = hex_corners(x, y, 150 * s, -30)
    d.polygon(pts, outline=fill)
    d.polygon(pts, outline=fill)
    d.line([(x, y - 150 * s), (x, y + 150 * s)], fill=fill, width=int(12 * s))
    d.text((x, y + 165 * s), "NERV", font=font_mid, fill=fill, anchor="ma")


def at_field(d, x, y, cols=7, rows=9, r=48, gap=6, fill=BLACK, width=5):
    # 六边形蜂窝网格（AT 力场）
    dx = 2 * r * math.cos(math.radians(30)) + gap
    dy = 1.5 * r + gap
    for row in range(rows):
        for col in range(cols):
            cx = x + col * dx + (dx / 2 if row % 2 else 0)
            cy = y + row * dy
            pts = hex_corners(cx, cy, r, -30)
            d.line(pts + [pts[0]], fill=fill, width=width, joint="curve")


def sync_rate(d, x, y, pct=400, fill=BLACK):
    d.text((x, y), "SYNC RATE", font=font_mid, fill=fill, anchor="la")
    d.text((x, y + 130), f"{pct}%", font=font_huge, fill=fill, anchor="la")
    # 进度条
    bx, by, bw, bh = x, y + 400, 900, 70
    d.rectangle([bx, by, bx + bw, by + bh], outline=fill, width=8)
    d.rectangle([bx + 6, by + 6, bx + int(bw * pct / 500), by + bh - 6], fill=fill)


def unit_no(d, x, y, no="01", fill=BLACK):
    pts = hex_corners(x + 260, y + 260, 300, -30)
    d.line(pts + [pts[0]], fill=fill, width=14, joint="curve")
    d.text((x + 260, y + 240), no, font=font_huge, fill=fill, anchor="mm")
    d.text((x + 260, y + 470), "UNIT", font=font_small, fill=fill, anchor="mm")


def smile_tutorial(d, x, y, fill=BLACK):
    # 绫波零「笑」教程：三张渐进笑脸
    d.text((x, y - 100), "笑", font=font_zh, fill=fill, anchor="la")
    labels = ["1", "2", "3"]
    for i, lab in enumerate(labels):
        cx = x + 120 + i * 300
        cy = y + 300
        d.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], outline=fill, width=10)
        # 眼睛
        d.ellipse([cx - 60, cy - 45, cx - 35, cy - 20], fill=fill)
        d.ellipse([cx + 35, cy - 45, cx + 60, cy - 20], fill=fill)
        # 嘴巴逐渐上扬
        if i == 0:
            d.line([(cx - 40, cy + 60), (cx + 40, cy + 60)], fill=fill, width=9)
        elif i == 1:
            d.arc([cx - 50, cy + 20, cx + 50, cy + 80], 0, 180, fill=fill, width=9)
        else:
            d.arc([cx - 60, cy + 10, cx + 60, cy + 90], 20, 160, fill=fill, width=12)
        d.text((cx, cy + 150), lab, font=font_small, fill=fill, anchor="mm")


def lance(d, x, y, length=900, fill=BLACK):
    # 朗基努斯之枪：双头长矛
    d.line([(x, y - length // 2), (x, y + length // 2)], fill=fill, width=16)
    # 枪尖
    d.polygon([(x, y - length // 2 - 120), (x - 55, y - length // 2 + 40),
               (x + 55, y - length // 2 + 40)], outline=fill)
    d.polygon([(x, y + length // 2 + 120), (x - 55, y + length // 2 - 40),
               (x + 55, y + length // 2 - 40)], outline=fill)
    # 中段双翼
    d.polygon([(x - 40, y - 80), (x - 220, y - 180), (x - 60, y + 30)], outline=fill)
    d.polygon([(x + 40, y - 80), (x + 220, y - 180), (x + 60, y + 30)], outline=fill)


def lcl(d, x, y, fill=BLACK):
    d.text((x, y), "LCL", font=font_huge, fill=fill, anchor="la")
    # 水滴
    cx, cy = x + 750, y + 130
    d.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], outline=fill, width=10)
    d.polygon([(cx, cy - 200), (cx - 90, cy - 40), (cx + 90, cy - 40)], outline=fill)


def hip(d, x, y, fill=BLACK):
    d.text((x, y), "H.I.P", font=font_huge, fill=fill, anchor="la")
    d.text((x, y + 330), "HUMAN INSTRUMENTALITY", font=font_small, fill=fill, anchor="la")
    d.text((x, y + 420), "PROJECT / 人类补完计划", font=font_zh_sm, fill=fill, anchor="la")


def angel(d, x, y, fill=BLACK):
    pts = hex_corners(x + 300, y + 250, 280, -30)
    d.line(pts + [pts[0]], fill=fill, width=14, joint="curve")
    d.text((x + 300, y + 230), "ANGEL", font=font_big, fill=fill, anchor="mm")
    d.text((x + 300, y + 380), "使徒", font=font_zh_sm, fill=fill, anchor="mm")


def q_mark(d, x, y, fill=BLACK):
    d.text((x, y), "Q", font=font_huge, fill=fill, anchor="mm")
    d.text((x, y + 200), "You Can (Not) Redo", font=font_small, fill=fill, anchor="mm")


# ---------- 小部件 ----------
def ic_chip(d, x, y, w=520, h=520, pins=8, fill=BLACK):
    d.rectangle([x, y, x + w, y + h], outline=fill, width=12)
    d.ellipse([x + 30, y + 30, x + 70, y + 70], fill=fill)
    for i in range(pins):
        py = y + int(h * (i + 0.5) / pins)
        d.line([(x - 90, py), (x, py)], fill=fill, width=10)
        d.line([(x + w, py), (x + w + 90, py)], fill=fill, width=10)
    d.text((x + w // 2, y + h // 2), "IC", font=font_mid, fill=fill, anchor="mm")


def resistor(d, x, y, fill=BLACK):
    d.rectangle([x, y, x + 320, y + 140], outline=fill, width=12)
    d.rectangle([x - 90, y + 30, x, y + 110], fill=fill)
    d.rectangle([x + 320, y + 30, x + 410, y + 110], fill=fill)
    d.text((x + 160, y + 180), "R", font=font_small, fill=fill, anchor="mm")


def capacitor(d, x, y, fill=BLACK):
    d.line([(x + 60, y), (x + 60, y + 260)], fill=fill, width=18)
    d.line([(x + 190, y), (x + 190, y + 260)], fill=fill, width=18)
    d.line([(x - 80, y + 130), (x + 60, y + 130)], fill=fill, width=12)
    d.line([(x + 190, y + 130), (x + 330, y + 130)], fill=fill, width=12)
    d.text((x + 125, y + 300), "C", font=font_small, fill=fill, anchor="mm")


def vias(d, x, y, cols=4, rows=3, pitch=130, fill=BLACK):
    for r in range(rows):
        for c in range(cols):
            cx, cy = x + c * pitch, y + r * pitch
            d.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], outline=fill, width=10)
            d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=fill)


def gold_fingers(d, x, y, n=8, fill=BLACK):
    for i in range(n):
        fx = x + i * 105
        d.rectangle([fx, y, fx + 60, y + 400], outline=fill, width=10)


def connector(d, x, y, fill=BLACK):
    d.rectangle([x, y, x + 520, y + 220], outline=fill, width=12)
    for i in range(8):
        px = x + 45 + i * 60
        d.rectangle([px, y + 40, px + 30, y + 180], fill=fill)
    d.text((x + 260, y + 260), "CN", font=font_small, fill=fill, anchor="mm")


def gear(d, x, y, r=180, teeth=12, fill=BLACK):
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        x1 = x + (r - 20) * math.cos(a)
        y1 = y + (r - 20) * math.sin(a)
        x2 = x + (r + 45) * math.cos(a)
        y2 = y + (r + 45) * math.sin(a)
        d.line([(x1, y1), (x2, y2)], fill=fill, width=25)
    d.ellipse([x - r, y - r, x + r, y + r], outline=fill, width=12)
    d.ellipse([x - 55, y - 55, x + 55, y + 55], outline=fill, width=12)


def target(d, x, y, r=200, fill=BLACK):
    for rr in [r, r * 0.65, r * 0.3]:
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=fill, width=10)
    d.line([(x - r - 50, y), (x + r + 50, y)], fill=fill, width=8)
    d.line([(x, y - r - 50), (x, y + r + 50)], fill=fill, width=8)


def build_sheet():
    img = Image.new("L", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    d.text((W // 2, 120), "EVA MEMES & WIDGETS", font=font_big, fill=BLACK, anchor="mm")

    d.text((160, 320), "MEMES", font=font_big, fill=BLACK, anchor="la")
    # 梗元素两列排布
    nerv_logo(d, 500, 700, 1.6)
    at_field(d, 1100, 500, cols=5, rows=4, r=50)
    sync_rate(d, 150, 1250)
    unit_no(d, 1600, 1150, "01")
    smile_tutorial(d, 150, 2050)
    lance(d, 1900, 2250, 900)
    lcl(d, 150, 2850)
    hip(d, 150, 3450)
    angel(d, 150, 4100)
    q_mark(d, 1850, 3750)

    d.text((160, 4550), "WIDGETS", font=font_big, fill=BLACK, anchor="la")
    ic_chip(d, 150, 4750, 400, 400, 6)
    resistor(d, 800, 4800)
    capacitor(d, 1300, 4780)
    vias(d, 1800, 4780, 4, 3, 110)
    gold_fingers(d, 150, 5300, 8)
    connector(d, 1200, 5250)
    gear(d, 2000, 5420, 130, 10)
    target(d, 1200, 5700, 150)

    # PIL 绘制带抗锯齿灰度，二值化为严格 0/255
    img = img.point(lambda v: BLACK if v < 128 else WHITE, mode="L")
    img.save(os.path.join(OUT, "ELEMENTS-sheet.png"))
    print("saved ELEMENTS-sheet.png")


def build_composite():
    base = Image.open(os.path.join(OUT, "INK-rei-ayanami.png")).convert("L")
    elems = Image.new("L", (W, H), WHITE)
    d = ImageDraw.Draw(elems)

    # 预览专用小字号，避免元素压住人物主体
    fp_mid = ImageFont.truetype(fn_en, 90)
    fp_big = ImageFont.truetype(fn_en, 150)
    fp_zh = ImageFont.truetype(fn_zh, 80)

    # 左上：NERV 标志与 AT 力场蜂窝
    nerv_logo(d, 330, 380, 0.9)
    at_field(d, 2000, 240, cols=3, rows=4, r=30)

    # 右上：SYNC RATE 400% 与小进度条
    d.text((2120, 1080), "SYNC", font=fp_mid, fill=BLACK, anchor="ma")
    d.text((2120, 1210), "400%", font=fp_big, fill=BLACK, anchor="ma")
    d.rectangle([1980, 1370, 2200, 1410], outline=BLACK, width=6)
    d.rectangle([1986, 1376, 2185, 1404], fill=BLACK)

    # 左侧：UNIT 00 编号
    pts = hex_corners(300, 1000, 180, -30)
    d.line(pts + [pts[0]], fill=BLACK, width=8, joint="curve")
    d.text((300, 965), "00", font=fp_big, fill=BLACK, anchor="mm")
    d.text((300, 1110), "UNIT", font=fp_mid, fill=BLACK, anchor="mm")

    # 右侧：朗基努斯之枪（竖长）与 IC 小部件
    lance(d, 2300, 2450, 560)
    ic_chip(d, 2080, 3150, 240, 240, 6)

    # 左中：齿轮与过孔阵列
    gear(d, 220, 2400, 90, 10)
    vias(d, 150, 3500, 4, 3, 90)

    # 底部：「笑」教程三连与 LCL 标记、靶心
    d.text((620, 4400), "笑", font=fp_zh, fill=BLACK, anchor="la")
    for i in range(3):
        cx, cy = 700 + i * 170, 4620
        d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], outline=BLACK, width=7)
        d.ellipse([cx - 35, cy - 25, cx - 20, cy - 10], fill=BLACK)
        d.ellipse([cx + 20, cy - 25, cx + 35, cy - 10], fill=BLACK)
        if i == 0:
            d.line([(cx - 25, cy + 35), (cx + 25, cy + 35)], fill=BLACK, width=6)
        elif i == 1:
            d.arc([cx - 40, cy + 10, cx + 40, cy + 60], 0, 180, fill=BLACK, width=6)
        else:
            d.arc([cx - 45, cy + 5, cx + 45, cy + 70], 20, 160, fill=BLACK, width=8)
    d.text((1700, 4520), "LCL", font=fp_big, fill=BLACK, anchor="la")
    target(d, 1900, 4800, 100)

    # 合成配色预览：黑板底 + 沉金(人物) + 白丝印(元素)
    board = (17, 20, 16)
    gold = (216, 184, 110)
    silk = (255, 255, 255)
    rgb = Image.new("RGB", (W, H), board)
    px = rgb.load()
    b = base.load()
    e = elems.load()
    for yy in range(H):
        for xx in range(W):
            if b[xx, yy] == BLACK:
                px[xx, yy] = gold
            elif e[xx, yy] == BLACK:
                px[xx, yy] = silk
    rgb.save(os.path.join(OUT, "PREVIEW-composite.png"))
    # 二值元素图层单独保存，供后续 split
    elems = elems.point(lambda v: BLACK if v < 128 else WHITE, mode="L")
    elems.save(os.path.join(OUT, "ELEMENTS-selected.png"))
    print("saved PREVIEW-composite.png, ELEMENTS-selected.png")


if __name__ == "__main__":
    build_sheet()
    build_composite()
