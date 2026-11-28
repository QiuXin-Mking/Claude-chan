"""把木刻版位图矢量追踪成平滑 SVG（贝塞尔曲线，缩放无锯齿）。

potrace 把位图的暗像素（墨=0）拟合为贝塞尔曲线路径，从根本上消除
「位图放大 2.25 倍 + 二值化」产生的台阶锯齿，线条真正流畅。

输出：
  GOLD-claude-wood.svg   沉金图形层（黑底上的金色图形）
  SILK-claude-wood.svg   白色丝印 UI 层
  PREVIEW-claude-wood-vector.png  矢量回渲预览（用 cairosvg）

注意 potrace 的坐标系原点在左下，SVG 在左上，需要 y 翻转。
"""
import os
import potrace
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
CW, CH = 2494, 4994


def trace_to_svg(src_img, fill_color, turdsize=2, alphamax=1.0):
    """把灰度/位图里暗的像素追踪成平滑 SVG 路径。y 坐标翻转到 SVG 坐标系。"""
    bmp = potrace.Bitmap(src_img)
    paths = list(bmp.trace(turdsize=turdsize, alphamax=alphamax, opticurve=True))

    def pt_str(p):
        # potracer 的坐标系与 SVG 一致（原点左上），无需翻转 y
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

    # 所有子路径必须合并进同一个 <path> 的 d 属性，fill-rule 才能正确挖出孔洞
    d_all = " ".join(path_d(p) for p in paths if path_d(p))
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" '
        f'viewBox="0 0 {CW} {CH}">'
        f'<path d="{d_all}" fill="{fill_color}" stroke="none" fill-rule="evenodd"/></svg>'
    )
    return svg, len(paths)


def main():
    ink = Image.open(os.path.join(OUT, "INK-claude-wood.png")).convert("L")
    el = Image.open(os.path.join(OUT, "ELEMENTS-claude-wood.png")).convert("L")

    gold_svg, n_gold = trace_to_svg(ink, "#000000")

    p_gold = os.path.join(OUT, "GOLD-claude-wood.svg")
    with open(p_gold, "w", encoding="utf-8") as f:
        f.write(gold_svg)
    print(f"saved {p_gold} paths={n_gold} size={len(gold_svg)}")
    print("silk UI layer kept as bitmap (closed-outline text/frames fill badly when vectorized)")

    # 回渲预览（用 resvg_py，无 cairo 依赖）。人物层用矢量，丝印层用原位图。
    try:
        import io
        import numpy as np
        import resvg_py
        gold_png = resvg_py.svg_to_bytes(svg_string=gold_svg, width=CW, height=CH)
        gm = np.asarray(Image.open(io.BytesIO(gold_png)).convert("RGBA"))[:, :, 3]
        el_arr = np.asarray(el)
        out = np.full((CH, CW, 3), (17, 20, 16), dtype=np.uint8)
        out[gm > 127] = (216, 184, 110)
        out[el_arr == 0] = (250, 250, 248)
        pv = os.path.join(OUT, "PREVIEW-claude-wood-vector.png")
        Image.fromarray(out).save(pv)
        print(f"saved {pv}")
    except (ImportError, ValueError) as e:
        print("vector preview skipped:", e)


if __name__ == "__main__":
    main()
