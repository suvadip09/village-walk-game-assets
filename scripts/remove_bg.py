#!/usr/bin/env python3
"""
remove_bg.py  -  Remove the background from an image -> clean transparent PNG.

Replaces the manual "erase background" step done in Photopea in the video.
Uses rembg (AI subject segmentation) so that WHITE parts of the subject
(e.g. white pants/shoes) are kept, instead of naive white-colour keying.

Usage:
    python3 scripts/remove_bg.py <input> <output.png> [--trim]

--trim : crop the result tightly to the subject (remove empty margins).
"""
import sys
import argparse
from PIL import Image
import numpy as np
from rembg import remove


def trim_transparent(img: Image.Image, pad: int = 4) -> Image.Image:
    """Crop away fully-transparent margins, leaving a few px of padding."""
    arr = np.array(img)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 10)
    if len(xs) == 0:
        return img
    x0, x1 = xs.min(), xs.max()
    y0, y1 = ys.min(), ys.max()
    x0 = max(0, x0 - pad); y0 = max(0, y0 - pad)
    x1 = min(img.width, x1 + pad + 1); y1 = min(img.height, y1 + pad + 1)
    return img.crop((x0, y0, x1, y1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--trim", action="store_true", help="crop to subject")
    args = ap.parse_args()

    src = Image.open(args.input).convert("RGBA")
    out = remove(src)                 # AI background removal -> RGBA w/ alpha
    if args.trim:
        out = trim_transparent(out)
    out.save(args.output)
    print(f"[remove_bg] {args.input} -> {args.output}  size={out.size}")


if __name__ == "__main__":
    main()
