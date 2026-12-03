#!/usr/bin/env python3
"""
chroma_key.py  -  Remove a magenta (#FF00FF) chroma background -> transparent,
with soft edges and magenta-fringe de-spill.

Used for the parallax layers, which are generated with a flat magenta area
above their content (because DALL-E can't export real transparency).

"magenta-ness" of a pixel  m = min(R, B) - G
  - true magenta  -> m is very high  -> alpha 0
  - greens/blues  -> m is negative   -> kept
Soft ramp between thresholds gives clean anti-aliased edges; de-spill then
subtracts the leftover magenta cast from edge pixels.

Usage:
    python3 scripts/chroma_key.py <input> <output.png>
        [--t-low 40] [--t-high 120]
"""
import argparse
import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--t-low", type=float, default=40.0)
    ap.add_argument("--t-high", type=float, default=120.0)
    args = ap.parse_args()

    im = Image.open(args.input).convert("RGB")
    arr = np.array(im).astype(np.float32)
    R, G, B = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    m = np.minimum(R, B) - G                      # magenta-ness

    # soft alpha: m>=t_high -> 0 ; m<=t_low -> 255 ; linear between
    alpha = np.clip((args.t_high - m) / (args.t_high - args.t_low), 0, 1)
    alpha = (alpha * 255).astype(np.uint8)

    # de-spill: remove magenta excess from kept (edge) pixels
    excess = np.clip(np.minimum(R, B) - G, 0, None)
    R = np.clip(R - excess, 0, 255)
    B = np.clip(B - excess, 0, 255)

    out = np.dstack([R, G, B, alpha]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(args.output)
    kept = (alpha > 10).mean() * 100
    print(f"[chroma_key] {args.input} -> {args.output}  kept {kept:.1f}% opaque")


if __name__ == "__main__":
    main()
