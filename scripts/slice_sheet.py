#!/usr/bin/env python3
"""
slice_sheet.py  -  Automatically slice an asset sheet (several objects on a
plain background) into separate, trimmed, transparent PNGs.

Replaces the manual "cut each prop out in Photopea" step from the video.

Pipeline:
  1. rembg -> transparent alpha for the whole sheet (removes white bg).
  2. Binary mask from alpha; dilate so an object and its little grass tufts
     merge into ONE blob while distinct objects (big gaps) stay separate.
  3. OpenCV connected components -> one component per object.
  4. Drop tiny noise blobs; sort components in reading order (rows top->bottom,
     then left->right).
  5. Crop each object from the transparent sheet, trim, save with a name.

Usage:
    python3 scripts/slice_sheet.py <input> <out_dir> --names a b c ...
        [--min-area 2000] [--dilate 25]
"""
import os
import argparse
import numpy as np
import cv2
from PIL import Image
from rembg import remove


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("out_dir")
    ap.add_argument("--names", nargs="*", default=[])
    ap.add_argument("--min-area", type=int, default=2000,
                    help="ignore blobs smaller than this many pixels")
    ap.add_argument("--dilate", type=int, default=25,
                    help="merge radius: attach nearby bits (grass) to a prop")
    ap.add_argument("--row-tol", type=int, default=120,
                    help="y-centres within this are the same row")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    # 1. transparent sheet
    src = Image.open(args.input).convert("RGBA")
    cut = remove(src)
    rgba = np.array(cut)
    alpha = rgba[:, :, 3]

    # 2. binary mask + dilation to merge an object with its small nearby parts
    mask = (alpha > 20).astype(np.uint8)
    k = max(1, args.dilate)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    dil = cv2.dilate(mask, kernel, iterations=1)

    # 3. connected components
    n, labels, stats, _ = cv2.connectedComponentsWithStats(dil, connectivity=8)
    boxes = []
    for i in range(1, n):  # 0 = background
        area = stats[i, cv2.CC_STAT_AREA]
        if area < args.min_area:
            continue
        x = stats[i, cv2.CC_STAT_LEFT]
        y = stats[i, cv2.CC_STAT_TOP]
        w = stats[i, cv2.CC_STAT_WIDTH]
        h = stats[i, cv2.CC_STAT_HEIGHT]
        boxes.append((x, y, w, h))

    # 4. sort reading order: group into rows by y-centre, then sort x
    boxes.sort(key=lambda b: b[1])
    rows, cur = [], []
    cur_y = None
    for b in boxes:
        cy = b[1] + b[3] / 2
        if cur_y is None or abs(cy - cur_y) <= args.row_tol:
            cur.append(b)
            cur_y = cy if cur_y is None else (cur_y + cy) / 2
        else:
            rows.append(cur); cur = [b]; cur_y = cy
    if cur:
        rows.append(cur)
    ordered = []
    for r in rows:
        ordered.extend(sorted(r, key=lambda b: b[0]))

    print(f"[slice_sheet] detected {len(ordered)} objects")

    # 5. crop each from the TRANSPARENT sheet (not the dilated mask) + trim
    for idx, (x, y, w, h) in enumerate(ordered):
        name = args.names[idx] if idx < len(args.names) else f"prop_{idx+1:02d}"
        crop = cut.crop((x, y, x + w, y + h))
        # tight trim on real alpha
        a = np.array(crop)[:, :, 3]
        ys, xs = np.where(a > 10)
        if len(xs):
            crop = crop.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
        path = os.path.join(args.out_dir, f"{name}.png")
        crop.save(path)
        print(f"  {name}: {crop.size} -> {path}")


if __name__ == "__main__":
    main()
