#!/usr/bin/env python3
"""
make_seamless.py  -  Make an image loop seamlessly by overlap cross-fading one
edge into the other. Horizontal (for parallax layers), vertical, or both
(for a tiling texture).

How horizontal works:
  Take the last `o` columns (the "tail") and cross-fade them onto the first `o`
  columns, then drop the tail. The new right edge then continues smoothly into
  the new left edge -> the tile loops with no visible seam.

Usage:
    python3 scripts/make_seamless.py <input> <output> [--axis x|y|both]
        [--overlap 0.12]   # fraction of width/height to blend
"""
import argparse
import numpy as np
from PIL import Image


def seam_h(arr, o):
    h, w = arr.shape[:2]
    o = max(1, min(o, w // 2))
    out = arr[:, : w - o].astype(np.float32).copy()
    tail = arr[:, w - o :].astype(np.float32)          # columns we remove
    t = np.linspace(0.0, 1.0, o).reshape(1, o, 1)       # 0 at start -> 1
    out[:, :o] = tail * (1 - t) + out[:, :o] * t
    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--axis", choices=["x", "y", "both"], default="x")
    ap.add_argument("--overlap", type=float, default=0.12)
    args = ap.parse_args()

    im = Image.open(args.input).convert("RGBA")
    arr = np.array(im)

    if args.axis in ("x", "both"):
        o = int(arr.shape[1] * args.overlap)
        arr = seam_h(arr, o)
    if args.axis in ("y", "both"):
        o = int(arr.shape[0] * args.overlap)
        arr = np.transpose(seam_h(np.transpose(arr, (1, 0, 2)), o), (1, 0, 2))

    Image.fromarray(arr, "RGBA").save(args.output)
    print(f"[make_seamless] {args.input} -> {args.output}  "
          f"axis={args.axis} size={arr.shape[1]}x{arr.shape[0]}")


if __name__ == "__main__":
    main()
