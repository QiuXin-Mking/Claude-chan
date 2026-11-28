"""在源图分辨率(1024px)矢量化人物，再放大渲染到板尺寸——五官细线不断裂。

原理：之前流程是「源图放大2.3倍→二值化→矢量化」，细发丝/睫毛在放大后的
二值化中被切断。改为「源图分辨率下直接矢量化→SVG曲线放大」，细线在追踪时
仍连续，曲线缩放无损，五官（睫毛/瞳孔/嘴巴）与发丝都保持完整流畅。

用法: python vectorize_source.py
输出: GOLD-claude-source.svg  PREVIEW-claude-source-vector.png
"""
import os
import io
import numpy as np
import potrace
from PIL import Image
import resvg_py

OUT = os.path.dirname(os.path.abspath(__file__))
CW, CH = 2494, 4994
CUT_Y = 1410
PERSON_W = 2400
X_OFF = (CW - PERSON_W) // 2
Y_OFF = 420
PERSON_H = int(CUT_Y * PERSON_W / 1024)

SRC = os.path.join(OUT, "assets/generated/Convert_this_exact_character_i_2026-11-28T04-10-56.png")


def pt_str(p):
    return f"{p.x:.2f} {p.y:.2f}"


def path_d(path):
    segs = list(path)
    if not segs:
        return ""
    d = ["M " + pt_str(path.start_point)]
    for s in segs:
        if hasattr(s, "c1") and s.c1 is not None:
            d.append(f"C {pt_str(s.c1)} {pt_str(s.c2)} {pt_str(s.end_point)}")
        else:
            d.append("L " + pt_str(s.end_point))
    d.append("Z")
    return " ".join(d)


def main():
    # 1. 源图分辨率下矢量化（turdsize 小=保留细线, alphamax 小=更贴合原线）
    src = Image.open(SRC).convert("L").crop((0, 0, 1024, CUT_Y))
    paths = list(potrace.Bitmap(src).trace(turdsize=1, alphamax=0.8, opticurve=True))
    d_all = " ".join(path_d(p) for p in paths if path_d(p))
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="{CUT_Y}" '
        f'viewBox="0 0 1024 {CUT_Y}">'
        f'<path d="{d_all}" fill="#000000" stroke="none" fill-rule="evenodd"/></svg>'
    )
    p_svg = os.path.join(OUT, "GOLD-claude-source.svg")
    with open(p_svg, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"saved {p_svg} paths={len(paths)} size={len(svg)}")

    # 2. 放大渲染到人物尺寸
    png = resvg_py.svg_to_bytes(svg_string=svg, width=PERSON_W, height=PERSON_H)
    person = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[:, :, 3]
    person_mask = person > 127
    ph, pw = person_mask.shape

    # 3. 贴到板画布
    canvas = np.full((CH, CW), 255, dtype=np.uint8)
    region = canvas[Y_OFF:Y_OFF + ph, X_OFF:X_OFF + pw]
    region[person_mask] = 0
    p_ink = os.path.join(OUT, "INK-claude-source.png")
    Image.fromarray(canvas).save(p_ink)
    print(f"saved {p_ink} ink={float((canvas==0).mean()):.3f}")

    # 4. 合成预览（丝印层用位图）
    el = np.asarray(Image.open(os.path.join(OUT, "ELEMENTS-claude-bold.png")).convert("L"))
    out = np.full((CH, CW, 3), (17, 20, 16), dtype=np.uint8)
    out[canvas == 0] = (216, 184, 110)
    out[el == 0] = (250, 250, 248)
    pv = os.path.join(OUT, "PREVIEW-claude-source-vector.png")
    Image.fromarray(out).save(pv)
    print(f"saved {pv}")


if __name__ == "__main__":
    main()
