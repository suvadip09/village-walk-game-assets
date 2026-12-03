#!/usr/bin/env python3
"""
split_views.py  -  Split a transparent PNG that contains several figures
side-by-side into separate, tightly-trimmed PNGs.

Detects vertical "empty" columns (fully transparent) that separate the
figures, then crops each figure out. Used to split the front + side
character views into individual files.

Usage:
    python3 scripts/split_views.py <input.png> <out_dir> [name1 name2 ...]
"""
import sys
import os
import numpy as np
from PIL import Image


def find_figure_columns(alpha, min_gap=20, thresh=10):
    """Return (x0,x1) ranges for each run of non-empty columns."""
    col_has = (alpha > thresh).any(axis=0)
    ranges = []
    x = 0
    n = len(col_has)
    while x < n:
        if col_has[x]:
            start = x
            while x < n and col_has[x]:
                x += 1
            ranges.append([start, x])
        else:
            x += 1
    # merge ranges separated by a gap smaller than min_gap
    merged = []
    for r in ranges:
        if merged and r[0] - merged[-1][1] < min_gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return merged


def trim_rows(img):
    arr = np.array(img)
    ys = np.where((arr[:, :, 3] > 10).any(axis=1))[0]
    if len(ys) == 0:
        return img
    return img.crop((0, ys.min(), img.width, ys.max() + 1))


def main():
    inp = sys.argv[1]
    out_dir = sys.argv[2]
    names = sys.argv[3:]
    os.makedirs(out_dir, exist_ok=True)

    img = Image.open(inp).convert("RGBA")
    alpha = np.array(img)[:, :, 3]
    cols = find_figure_columns(alpha)
    print(f"[split_views] found {len(cols)} figures")

    for i, (x0, x1) in enumerate(cols):
        name = names[i] if i < len(names) else f"part{i+1}"
        piece = img.crop((x0, 0, x1, img.height))
        piece = trim_rows(piece)
        path = os.path.join(out_dir, f"{name}.png")
        piece.save(path)
        print(f"  {name}: {piece.size} -> {path}")


if __name__ == "__main__":
    main()
