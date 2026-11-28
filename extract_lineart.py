#!/usr/bin/env python3
"""从彩色白底图提取真正的轮廓线稿。

复现 kolorpage coloring-studio.js 的 buildEdgeMap：
Sobel 梯度 + 颜色跳变 + 深墨判定，再按需膨胀连接断线、去小连通块、缩放到目标画布。

用法：
  python extract_lineart.py input.jpg output.png --strength 72 --detail 3 --dilate 1
"""

import argparse
import hashlib
import json
import os
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter


def sobel_lineart(im, strength=72, detail=3, dilate=1, min_component=12):
    rgb = np.asarray(im.convert("RGB"), dtype=np.float64)
    h, w = rgb.shape[:2]
    gray = rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114

    gx = np.zeros_like(gray)
    gy = np.zeros_like(gray)
    gx[1:-1, 1:-1] = (
        -gray[:-2, :-2] + gray[:-2, 2:]
        - 2 * gray[1:-1, :-2] + 2 * gray[1:-1, 2:]
        - gray[2:, :-2] + gray[2:, 2:]
    )
    gy[1:-1, 1:-1] = (
        -gray[:-2, :-2] - 2 * gray[:-2, 1:-1] - gray[:-2, 2:]
        + gray[2:, :-2] + 2 * gray[2:, 1:-1] + gray[2:, 2:]
    )
    grad = np.sqrt(gx * gx + gy * gy)

    threshold = max(18, 225 - strength * 0.82 - detail * 8.5)
    color_threshold = max(18, 92 - strength * 0.13 - detail * 5.5)
    dark_threshold = 54 + detail * 2

    # 颜色跳变（右、下邻域 RGB 差）
    jump = np.zeros((h, w), dtype=np.float64)
    d_right = np.abs(rgb[:, :-1] - rgb[:, 1:]).sum(axis=2)
    d_down = np.abs(rgb[:-1] - rgb[:-1]).sum(axis=2)  # placeholder
    d_down = np.abs(rgb[:-1] - rgb[1:]).sum(axis=2)
    jump[:, :-1] = np.maximum(jump[:, :-1], d_right)
    jump[:-1] = np.maximum(jump[:-1], d_down)

    is_dark = gray < dark_threshold
    edge = ((is_dark & (grad > max(12, 28 - detail))) |
            (grad > threshold) |
            (jump > color_threshold))
    edge[0, :] = edge[-1, :] = False
    edge[:, 0] = edge[:, -1] = False

    # 去小连通块（8 邻域）
    if min_component:
        visited = np.zeros_like(edge, dtype=bool)
        out = np.zeros_like(edge)
        for y in range(h):
            for x in range(w):
                if not edge[y, x] or visited[y, x]:
                    continue
                q = deque([(y, x)])
                visited[y, x] = True
                comp = []
                while q:
                    cy, cx = q.popleft()
                    comp.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and edge[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
                if len(comp) >= min_component:
                    for cy, cx in comp:
                        out[cy, cx] = True
        edge = out

    # 膨胀连接断线
    if dilate:
        e = Image.fromarray((edge * 255).astype("uint8"))
        e = e.filter(ImageFilter.MaxFilter(2 * dilate + 1))
        edge = np.asarray(e) > 127

    return edge


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--strength", type=float, default=72)
    p.add_argument("--detail", type=float, default=3)
    p.add_argument("--dilate", type=int, default=1)
    p.add_argument("--min-component", type=int, default=12)
    p.add_argument("--canvas-px", default="2494x4994")
    p.add_argument("--width-mm", type=float, default=49.87)
    p.add_argument("--height-mm", type=float, default=99.87)
    p.add_argument("--prior-threshold", type=int, default=None,
                   help="可选：先按灰度阈值裁掉浅色背景区域")
    p.add_argument("--report", default=None)
    args = p.parse_args()

    if os.path.exists(args.output):
        print(f"ERROR: 拒绝覆盖 {args.output}", file=sys.stderr)
        sys.exit(2)

    src = Image.open(args.input).convert("RGB")
    if args.prior_threshold is not None:
        g = np.asarray(src.convert("L"))
        mask = g < args.prior_threshold
        src = Image.fromarray(np.where(mask, np.asarray(src), 255).astype("uint8"))

    edge = sobel_lineart(src, args.strength, args.detail, args.dilate, args.min_component)

    cw, ch = (int(v) for v in args.canvas_px.lower().split("x"))
    e_img = Image.fromarray(np.where(edge, 0, 255).astype("uint8"))
    scale = min(cw / e_img.width, ch / e_img.height)
    nw, nh = int(round(e_img.width * scale)), int(round(e_img.height * scale))
    e_img = e_img.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("L", (cw, ch), 255)
    canvas.paste(e_img, ((cw - nw) // 2, (ch - nh) // 2))
    canvas = canvas.point(lambda v: 0 if v < 128 else 255, mode="L")
    canvas.save(args.output)

    ink = int((np.asarray(canvas) == 0).sum())
    report = {
        "input": args.input,
        "input_sha256": hashlib.sha256(open(args.input, "rb").read()).hexdigest(),
        "strength": args.strength, "detail": args.detail,
        "dilate": args.dilate, "min_component": args.min_component,
        "canvas_px": [cw, ch], "board_mm": [args.width_mm, args.height_mm],
        "ink_pixels": ink, "ink_fraction": ink / (cw * ch),
        "output": args.output,
    }
    if args.report:
        with open(args.report, "w", encoding="utf8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
