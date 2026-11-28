"""Claude 娘 PCB 高密度排版：Claude 主题白丝印元素 + 黑金配色预览。

人物居中铺满（x=187..2307, y=480..3660），UI 放顶部标题区、底部信息区
和左右窄边，避开人物主体。黑底 + 金色人物线稿 + 白色丝印 UI。
"""
import os
import math
import random
from PIL import Image, ImageDraw, ImageFont
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
CW, CH = 2494, 4994
WHITE, BLACK = 255, 0
FONT_DIR = r"C:\Windows\Fonts"

def font(size, bold=False, name=None, jp=False):
    if jp:
        p = os.path.join(FONT_DIR, "msgothic.ttc")
    elif name:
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
F_TITLE  = font(120, bold=True)
F_NUM    = font(100, bold=True, name="consolab.ttf")
F_MONO   = font(30, name="consola.ttf")
F_MONOS  = font(24, name="consola.ttf")
F_LATIN  = font(110, bold=True, name="arialbd.ttf")
F_JP     = font(46, jp=True)

layer = Image.new("L", (CW, CH), WHITE)
d = ImageDraw.Draw(layer)

def line(xy, fill=BLACK, width=4):
    d.line(xy, fill=fill, width=width, joint="curve")

def rect(xy, outline=BLACK, width=4, fill=None, radius=0):
    if radius:
        d.rounded_rectangle(xy, radius=radius, outline=outline, width=width, fill=fill)
    else:
        d.rectangle(xy, outline=outline, width=width, fill=fill)

def text(xy, s, f=F_SMALL, fill=BLACK, anchor=None, spacing=6):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, spacing=spacing)

# ══ 板框 ══
rect((16, 16, CW-16, CH-16), width=6, radius=48)
rect((34, 34, CW-34, CH-34), width=3, radius=40)
for cx, cy in [(110, 110), (CW-110, 110), (110, CH-110), (CW-110, CH-110)]:
    d.ellipse((cx-42, cy-42, cx+42, cy+42), outline=BLACK, width=6)
    d.ellipse((cx-16, cy-16, cx+16, cy+16), outline=BLACK, width=4)
rect((700, 44, 1794, 152), width=6, radius=52)

# ══ 顶部标题区 (y<460) ══
# 中央大标题 CLAUDE
text((CW//2, 168), "CLAUDE", F_TITLE, anchor="mm")
line([(700, 258), (1794, 258)], width=4)
text((CW//2, 290), "ANTHROPIC // CONSTITUTIONAL AI", F_MONOS, anchor="mm")
text((CW//2, 340), "HELPFUL · HONEST · HARMLESS", F_SMALL, anchor="mm")
# 左侧花饰标记
d.ellipse((90, 200, 210, 320), outline=BLACK, width=5)
for k in range(8):
    a = math.radians(k*45)
    d.ellipse((150+40*math.cos(a)-14, 260+40*math.sin(a)-14,
               150+40*math.cos(a)+14, 260+40*math.sin(a)+14), outline=BLACK, width=3)
d.ellipse((136, 246, 164, 274), fill=BLACK)
# 右侧 NERV 式圆标
d.ellipse((2284, 200, 2404, 320), outline=BLACK, width=5)
line([(2344, 214), (2344, 306)], width=5)
line([(2298, 260), (2390, 260)], width=5)

# ══ 左侧窄边 (x<180) 竖排小字（加大字号） ══
F_VJP = font(34, jp=True)
for i, ch in enumerate("助けになる"):
    text((72, 700 + i*64), ch, F_VJP)
for i, ch in enumerate("正直に"):
    text((72, 1120 + i*64), ch, F_VJP)

# ══ 右侧窄边 (x>2310) 竖排小字 ══
for i, ch in enumerate("無害である"):
    text((2368, 700 + i*64), ch, F_VJP)
for i, ch in enumerate("会話の記録"):
    text((2368, 1120 + i*64), ch, F_VJP)

# ══ 两侧小仪表（加大加粗） ══
rect((44, 1480, 180, 1940), width=6, radius=8)
text((60, 1500), "CTX", F_SMALL)
text((56, 1560), "200K", F_MEDB)
for i in range(10):
    x = 58 + i*12
    vh = 30 if i < 8 else 12
    d.rectangle((x, 1760-vh, x+7, 1760), fill=BLACK)
text((56, 1790), "TOKENS", F_MONOS)
text((56, 1860), "87%", F_MEDB)

rect((2314, 1480, 2450, 1940), width=6, radius=8)
text((2330, 1500), "SYNC", F_SMALL)
text((2326, 1560), "400%", F_MEDB)
for i in range(10):
    x = 2328 + i*12
    vh = 34 if i < 9 else 14
    d.rectangle((x, 1760-vh, x+7, 1760), fill=BLACK)
text((2326, 1790), "RATE", F_MONOS)
text((2326, 1860), "OK", F_MEDB)

# ══ 底部信息区 (y>3720) ══
rect((120, 3760, CW-120, 4790), width=6, radius=16)
text((160, 3790), "CONSTITUTIONAL AI // PROFILE", F_MEDB)
line([(160, 3852), (CW-160, 3852)], width=4)

rows = [
    ("Name",    "Claude"),
    ("Role",    "Helpful Assistant"),
    ("Context", "200K tokens"),
    ("Model",   "claude-3-7-sonnet"),
    ("Motto",   "Helpful / Honest / Harmless"),
    ("Skill",   "Reasoning · Coding · Writing"),
    ("Trait",   "说 '我编的，别信' 也不是不行"),
]
for i, (k, v) in enumerate(rows):
    yy = 3890 + i*82
    text((170, yy), k + " :", F_MED)
    text((640, yy), v, F_MED)
line([(160, 4470), (CW-160, 4470)], width=3)

# 底部左：终端窗口梗
rect((150, 4510, 1180, 4740), width=4, radius=10)
rect((150, 4510, 1180, 4570), width=4)
text((170, 4524), "$ claude-code --help", F_MONOS)
text((170, 4590), "> analyzing repository...", F_MONOS)
text((170, 4640), "> 1024 files, 3 issues found", F_MONOS)
text((170, 4690), "> done. try /review", F_MONOS)

# 底部右：对话气泡梗
rect((1320, 4510, 2340, 4740), width=4, radius=16)
text((1350, 4540), "“我编的，别信。”", F_SMALL)
text((1350, 4600), "“上下文丢了？”", F_SMALL)
text((1350, 4660), "“你说得对。”", F_SMALL)
# 气泡尾巴
line([(1420, 4740), (1470, 4790), (1520, 4740)], width=4)

# ══ 最底部签名与条码 ══
text((160, 4840), "DESIGNED FOR PCB // NON-COMMERCIAL FAN ART", F_MONOS)
text((160, 4890), "Art by ZipZipPipe · Claude is a trademark of Anthropic", F_MONOS)
random.seed(7)
x = 1750
while x < 2350:
    w = random.choice([3, 5, 8, 12])
    d.rectangle((x, 4830, x+w, 4930), fill=BLACK)
    x += w + random.choice([4, 7, 11])

# ══ 严格二值化 ══
layer = layer.point(lambda v: 0 if v < 128 else 255)
dst = os.path.join(OUT, "ELEMENTS-claude-clean.png")
layer.save(dst)

# ══ 合成预览 ══
ink = np.asarray(Image.open(os.path.join(OUT, "INK-claude-clean.png")).convert("L"))
el = np.asarray(layer)
bg = (17, 20, 16); gold = (216, 184, 110); silk = (250, 250, 248)
out = np.full((*ink.shape, 3), bg, dtype=np.uint8)
out[ink == 0] = gold
out[el == 0] = silk
Image.fromarray(out).save(os.path.join(OUT, "PREVIEW-claude-clean.png"))

arr = np.asarray(layer)
assert set(np.unique(arr)).issubset({0, 255})
print(f"saved ELEMENTS-claude-clean.png ink={float((arr==0).mean()):.3f}; preview saved")
