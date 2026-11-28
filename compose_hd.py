"""高密度 EVA PCB 排版：参照原版 STEINS;GATE 板的信息密度，
程序化绘制白丝印 UI 层（数字屏/仪表/设备堆栈/日文标题/信息框/条码/波形），
合成精细线稿凶真的 PCB 配色预览。

约定：ELEMENTS 图层黑(0)=有丝印，白(255)=空。
"""
import os
import math
import random
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
CW, CH = 2494, 4994
WHITE, BLACK = 255, 0

FONT_DIR = r"C:\Windows\Fonts"
def font(size, bold=False, name=None):
    if name:
        p = os.path.join(FONT_DIR, name)
    elif bold:
        p = os.path.join(FONT_DIR, "msyhbd.ttc")
    else:
        p = os.path.join(FONT_DIR, "msyh.ttc")
    if not os.path.exists(p):
        p = os.path.join(FONT_DIR, "simhei.ttf")
    return ImageFont.truetype(p, size)

F_TINY   = font(20)
F_SMALL  = font(28)
F_MED    = font(38)
F_MEDB   = font(38, bold=True)
F_BIG    = font(64, bold=True)
F_TITLE  = font(96, bold=True)
F_NUM    = font(110, bold=True, name="consolab.ttf")
F_MONO   = font(30, name="consola.ttf")
F_MONOS  = font(24, name="consola.ttf")
F_JP     = font(52, name="msgothic.ttc")
F_JPS    = font(32, name="msgothic.ttc")
F_LATIN  = font(120, bold=True, name="arialbd.ttf")

layer = Image.new("L", (CW, CH), WHITE)
d = ImageDraw.Draw(layer)

def line(xy, fill=BLACK, width=4, joint="curve"):
    d.line(xy, fill=fill, width=width, joint=joint)

def rect(xy, outline=BLACK, width=4, fill=None, radius=0):
    if radius:
        d.rounded_rectangle(xy, radius=radius, outline=outline, width=width, fill=fill)
    else:
        d.rectangle(xy, outline=outline, width=width, fill=fill)

def text(xy, s, f=F_SMALL, fill=BLACK, anchor=None, spacing=6):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, spacing=spacing)

# ── 板框：外层圆角 + 切角 + 螺丝孔圈 ──────────────────────────
rect((16, 16, CW-16, CH-16), width=6, radius=48)
rect((34, 34, CW-34, CH-34), width=3, radius=40)
for cx, cy in [(110, 110), (CW-110, 110), (110, CH-110), (CW-110, CH-110)]:
    d.ellipse((cx-42, cy-42, cx+42, cy+42), outline=BLACK, width=6)
    d.ellipse((cx-16, cy-16, cx+16, cy+16), outline=BLACK, width=4)
# 顶部长槽
rect((760, 44, 1730, 152), width=6, radius=52)

# ── 左上：NERV 标志 + 系列名 ────────────────────────────────
d.ellipse((100, 210, 246, 356), outline=BLACK, width=7)
line([(173, 224), (173, 342)], width=7)
line([(112, 283), (234, 283)], width=7)
text((266, 232), "NERV", F_MEDB)
text((106, 380), "HUMAN", F_MONOS)
text((106, 412), "INSTRUMENTALITY", F_MONOS)
text((106, 444), "SERIES", F_MONOS)

# ── 顶部：SYNC RATE 数码屏（手工七段数码管） ────────────────
rect((500, 180, 1440, 660), width=6, radius=18)
rect((520, 200, 1420, 500), width=4, radius=10)
text((540, 212), "SYNC RATE // 同期率", F_MONOS)

# 七段数码：每个字符 7 段，段号 a,b,c,d,e,f,g
SEG = {
 "0":"abcdef", "1":"bc", "2":"abged", "3":"abgcd", "4":"fgbc",
 "5":"afgcd", "6":"afgecd", "7":"abc", "8":"abcdefg", "9":"abfgcd",
 ".":"p", "%":"pct", "-":"g",
}
def seven_digit(cx, cy, ch, w=52, h=110, t=9):
    on = SEG.get(ch, "")
    # 竖段坐标：左(f,e) 右(b,c)
    segs = {
      "a": ((cx, cy), (cx+w, cy)),
      "g": ((cx, cy+h//2), (cx+w, cy+h//2)),
      "d": ((cx, cy+h), (cx+w, cy+h)),
      "f": ((cx, cy), (cx, cy+h//2)),
      "b": ((cx+w, cy), (cx+w, cy+h//2)),
      "e": ((cx, cy+h//2), (cx, cy+h)),
      "c": ((cx+w, cy+h//2), (cx+w, cy+h)),
    }
    for k in on:
        if k in segs:
            line(list(segs[k]), width=t)
    if ch == ".":
        d.ellipse((cx, cy+h-14, cx+14, cy+h), fill=BLACK)

digits = "400.0"
x0 = 590
for i, ch in enumerate(digits):
    seven_digit(x0 + i*122, 280, ch)
text((x0 + len(digits)*122 - 20, 268), "%", F_NUM)

for i in range(14):
    x = 540 + i*62
    line([(x, 470), (x+28, 470)], width=3)
text((540, 520), "DIVERGENCE METER", F_SMALL)
text((540, 564), "NERV // MAGI SYSTEM // LINK", F_MONOS)
rect((540, 610, 1400, 644), width=4)
d.rectangle((544, 614, 1230, 640), fill=BLACK)

# ── 右上：圆形雷达/同步仪表 ────────────────────────────────
rcx, rcy, rr = 1960, 410, 250
d.ellipse((rcx-rr, rcy-rr, rcx+rr, rcy+rr), outline=BLACK, width=6)
d.ellipse((rcx-rr+30, rcy-rr+30, rcx+rr-30, rcy+rr-30), outline=BLACK, width=3)
d.ellipse((rcx-100, rcy-100, rcx+100, rcy+100), outline=BLACK, width=3)
line([(rcx-rr, rcy), (rcx+rr, rcy)], width=3)
line([(rcx, rcy-rr), (rcx, rcy+rr)], width=3)
for k in range(24):
    ang = math.radians(k*15)
    r1 = rr - (34 if k % 3 == 0 else 16)
    x1 = rcx + r1*math.cos(ang); y1 = rcy + r1*math.sin(ang)
    x2 = rcx + rr*math.cos(ang);  y2 = rcy + rr*math.sin(ang)
    line([(x1, y1), (x2, y2)], width=4 if k % 3 == 0 else 2)
# 指针
ang = math.radians(-48)
line([(rcx, rcy), (rcx+190*math.cos(ang), rcy+190*math.sin(ang))], width=9)
d.ellipse((rcx-16, rcy-16, rcx+16, rcy+16), fill=BLACK)
text((rcx, rcy-rr-46), "AT FIELD", F_MONOS, anchor="mm")

# ── 右上竖排日文 ───────────────────────────────────────────
for i, ch in enumerate("使徒迎撃作戦"):
    text((2396, 760 + i*66), ch, F_JPS)

# ── 左侧：竖排大标题 NEON GENESIS ──────────────────────────
big = Image.new("L", (1, 1))
bt = F_LATIN
tmp = d.textbbox((0, 0), "EVANGELION", font=bt)
tw = tmp[2]-tmp[0]
big = Image.new("L", (tw+20, 150), WHITE)
bd = ImageDraw.Draw(big)
bd.text((0, -6), "EVANGELION", font=bt, fill=BLACK)
big = big.rotate(90, expand=True)
layer.paste(big, (100, 980))

# ── 左侧：设备堆栈（参照原版 Future Gadget Laboratory 屏） ──
def device_box(y, label, sub, wave=False, bars=False):
    x0, x1 = 120, 500
    rect((x0, y, x1, y+330), width=5, radius=12)
    rect((x0+18, y+18, x1-18, y+100), width=3)
    text((x0+30, y+34), label, F_SMALL)
    if wave:
        pts = []
        for i in range(140):
            xx = x0+24+i*2.5
            vv = math.sin(i*0.28)*22 + math.sin(i*0.07)*12
            pts.append((xx, y+230+vv))
        line(pts, width=4)
        line([(x0+24, y+230), (x1-24, y+230)], width=2)
    elif bars:
        for i in range(16):
            hh = 14 + ((i*37) % 60)
            d.rectangle((x0+30+i*20, y+280-hh, x0+44+i*20, y+280), fill=BLACK)
    else:
        text((x0+30, y+130), sub, F_MONOS)
        for r in range(2):
            for c in range(4):
                d.ellipse((x0+40+c*80, y+230+r*52, x0+64+c*80, y+254+r*52), outline=BLACK, width=3)
    text((x0+30, y+300), "NERV // " + label.split()[0], F_MONOS)

device_box(2140, "MAGI SYSTEM", "SYNC // LINK", bars=True)
device_box(2520, "AT FIELD", "A.T. // FIELD", wave=True)
device_box(2900, "LCL LINK", "LCL // FLUID", wave=True)

# ── 左侧：使徒标记 + 条形码 ────────────────────────────────
d.ellipse((170, 3320, 450, 3600), outline=BLACK, width=6)
for k in range(8):
    a = math.radians(k*45)
    line([(310+70*math.cos(a), 3460+70*math.sin(a)),
          (310+118*math.cos(a), 3460+118*math.sin(a))], width=5)
d.ellipse((288, 3438, 332, 3482), fill=BLACK)
random.seed(4)
x = 120
while x < 490:
    w = random.choice([3, 5, 8, 12])
    d.rectangle((x, 3660, x+w, 3830), fill=BLACK)
    x += w + random.choice([4, 7, 11])

# ── 底部：日文大标题 ───────────────────────────────────────
text((120, 3980), "残酷な天使のテーゼ", F_JP)
text((120, 4060), "NEON GENESIS EVANGELION", F_MONO)

# ── 底部：信息框（参照原版 Lab Member 表） ─────────────────
rect((120, 4160, 1120, 4820), width=5, radius=10)
text((150, 4190), "LCL // PILOT REGISTRY", F_MEDB)
line([(150, 4250), (1090, 4250)], width=4)
rows = [
    ("Position", "Pilot"),
    ("Pilot No.", "First Children"),
    ("Name", "Rei Ayanami"),
    ("Unit", "EVA-00"),
    ("Theme", "Human Instrumentality"),
    ("World Line", "1.048596"),
    ("Quote", "I am myself, that's all."),
]
for i, (k, v) in enumerate(rows):
    yy = 4280 + i*72
    text((150, yy), k + " :", F_MONOS)
    text((470, yy), v, F_MONOS)

# ── 底部：签名（斜体近似） ─────────────────────────────────
sig = Image.new("L", (1, 1))
sf = font(78, bold=True, name="arialbi.ttf")
bb = d.textbbox((0, 0), "NERV", font=sf)
sig = Image.new("L", (bb[2]-bb[0]+20, 120), WHITE)
sd = ImageDraw.Draw(sig)
sd.text((0, -10), "NERV", font=sf, fill=BLACK)
sig = sig.rotate(-8, expand=True)
layer.paste(sig, (1400, 4240))

# ── 底部：波形 + 沙漏/标志 ─────────────────────────────────
rect((1400, 4440, 2380, 4700), width=4, radius=8)
pts = []
for i in range(380):
    xx = 1420 + i*2.5
    env = 1 if (i//24) % 2 == 0 else 0.35
    vv = math.sin(i*0.9)*58*env + math.sin(i*0.21)*18
    pts.append((xx, 4570+vv))
line(pts, width=4)
text((1400, 4720), "COMMAND LINE // WORLD LINE", F_MONOS)

# ── 右下：靶心 + 编号 ──────────────────────────────────────
for r in (34, 68, 102):
    d.ellipse((2240-r, 4880-r, 2240+r, 4880+r), outline=BLACK, width=4)
line([(2240-130, 4880), (2240+130, 4880)], width=4)
line([(2240, 4880-130), (2240, 4880+130)], width=4)
text((120, 4880), "STEINS;GATE // EVANGELION", F_MONOS)

# ── 严格二值化（去抗锯齿） ─────────────────────────────────
layer = layer.point(lambda v: 0 if v < 128 else 255)
dst = os.path.join(OUT, "ELEMENTS-hd.png")
layer.save(dst)

# ── 合成预览 ───────────────────────────────────────────────
import numpy as np
ink = np.asarray(Image.open(os.path.join(OUT, "INK-okabe-detailed.png")).convert("L"))
el = np.asarray(layer)
bg = (17, 20, 16); gold = (216, 184, 110); silk = (250, 250, 248)
out = np.full((*ink.shape, 3), bg, dtype=np.uint8)
out[ink == 0] = gold
out[el == 0] = silk
Image.fromarray(out).save(os.path.join(OUT, "PREVIEW-okabe-hd.png"))

arr = np.asarray(layer)
assert set(np.unique(arr)).issubset({0, 255})
print(f"saved ELEMENTS-hd.png ink={float((arr==0).mean()):.3f}; preview saved")
