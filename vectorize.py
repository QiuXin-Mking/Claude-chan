"""把人物层位图矢量追踪成平滑 SVG 曲线（贝塞尔），缩放无损、消除台阶锯齿。

用法: python vectorize.py <版本名>
例:   python vectorize.py bold   -> 读 INK-claude-bold.png, 输出 GOLD-claude-bold.svg
      python vectorize.py wood   -> 读 INK-claude-wood.png, 输出 GOLD-claude-wood.svg

丝印 UI 层不矢量化（闭合轮廓的文字/边框追踪后会填实），保持位图。
输出 GOLD-<版本>.svg + PREVIEW-<版本>-vector.png
"""
import os
import sys
import io
import numpy as np
import potrace
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
CW, CH = 2494, 4994

VERSION = sys.argv[1] if len(sys.argv) > 1 else "bold"


def trace_to_svg(src_img, fill_color, turdsize=2, alphamax=1.0):
    bmp = potrace.Bitmap(src_img)
    paths = list(bmp.trace(turdsize=turdsize, alphamax=alphamax, opticurve=True))

    def pt_str(p):
        return f"{p.x:.2f} {p.y:.2f}"   # potracer 坐标原点左上，与 SVG 一致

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

    # 所有子路径合并进同一个 <path>，fill-rule 才能正确挖出孔洞
    d_all = " ".join(path_d(p) for p in paths if path_d(p))
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" '
        f'viewBox="0 0 {CW} {CH}">'
        f'<path d="{d_all}" fill="{fill_color}" stroke="none" fill-rule="evenodd"/></svg>'
    )
    return svg, len(paths)


def main():
    ink = Image.open(os.path.join(OUT, f"INK-claude-{VERSION}.png")).convert("L")
    el = Image.open(os.path.join(OUT, f"ELEMENTS-claude-{VERSION}.png")).convert("L")

    gold_svg, n = trace_to_svg(ink, "#000000")
    p_svg = os.path.join(OUT, f"GOLD-claude-{VERSION}.svg")
    with open(p_svg, "w", encoding="utf-8") as f:
        f.write(gold_svg)
    print(f"saved {p_svg} paths={n} size={len(gold_svg)}")

    try:
        import resvg_py
        gold_png = resvg_py.svg_to_bytes(svg_string=gold_svg, width=CW, height=CH)
        gm = np.asarray(Image.open(io.BytesIO(gold_png)).convert("RGBA"))[:, :, 3]
        el_arr = np.asarray(el)
        out = np.full((CH, CW, 3), (17, 20, 16), dtype=np.uint8)
        out[gm > 127] = (216, 184, 110)
        out[el_arr == 0] = (250, 250, 248)
        pv = os.path.join(OUT, f"PREVIEW-claude-{VERSION}-vector.png")
        Image.fromarray(out).save(pv)
        print(f"saved {pv}")
        # 保真度
        b = np.asarray(Image.open(os.path.join(OUT, f"PREVIEW-claude-{VERSION}.png")).convert("RGB"))
        gm_v = (np.abs(out[:,:,0].astype(int)-216)<12) & (np.abs(out[:,:,1].astype(int)-184)<12)
        gm_b = (np.abs(b[:,:,0].astype(int)-216)<12) & (np.abs(b[:,:,1].astype(int)-184)<12)
        inter = (gm_v & gm_b).sum(); union = (gm_v | gm_b).sum()
        print(f"gold shape IoU = {inter/union:.4f}" if union else "no gold")
    except (ImportError, ValueError) as e:
        print("vector preview skipped:", e)


if __name__ == "__main__":
    main()
