#!/usr/bin/env python3
"""
build_parallax.py  -  Turn the 4 raw parallax layers into finished, seamlessly
looping, transparent PNGs scaled to a common height, plus a JSON manifest with
per-layer scroll speeds.

Steps per layer:
  - sky:            keep opaque, make horizontally seamless
  - far/mid/near:   chroma-key the magenta -> transparent, make seamless
  - all:            scale to a common height
Writes assets/parallax/<name>.png and assets/parallax/layers.json.

Usage:
    python3 scripts/build_parallax.py
"""
import os
import json
import numpy as np
from PIL import Image

import sys
sys.path.insert(0, os.path.dirname(__file__))
from make_seamless import seam_h

RAW = "raw_uploads/parallax"
OUT = "assets/parallax"
HEIGHT = 600          # common layer height in px
OVERLAP = 0.12        # seamless cross-fade fraction

# name, raw file, needs chroma key, scroll speed (relative)
LAYERS = [
    ("sky",  "1_sky.webp",  False, 0.15),
    ("far",  "2_far.webp",  True,  0.35),
    ("mid",  "3_mid.webp",  True,  0.60),
    ("near", "4_near.webp", True,  1.00),
]


def chroma_key_magenta(arr_rgb, t_low=40.0, t_high=120.0):
    R, G, B = (arr_rgb[:, :, i].astype(np.float32) for i in range(3))
    m = np.minimum(R, B) - G
    alpha = np.clip((t_high - m) / (t_high - t_low), 0, 1) * 255
    excess = np.clip(np.minimum(R, B) - G, 0, None)
    R = np.clip(R - excess, 0, 255)
    B = np.clip(B - excess, 0, 255)
    return np.dstack([R, G, B, alpha]).astype(np.uint8)


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = {"height": HEIGHT, "layers": []}

    for name, raw, keyed, speed in LAYERS:
        im = Image.open(os.path.join(RAW, raw))
        if keyed:
            arr = chroma_key_magenta(np.array(im.convert("RGB")))
        else:
            arr = np.array(im.convert("RGBA"))

        # seamless horizontal loop
        o = int(arr.shape[1] * OVERLAP)
        arr = seam_h(arr, o)

        # scale to common height
        img = Image.fromarray(arr, "RGBA")
        w = int(img.width * HEIGHT / img.height)
        img = img.resize((w, HEIGHT), Image.LANCZOS)

        path = os.path.join(OUT, f"{name}.png")
        img.save(path)
        manifest["layers"].append({"name": name, "file": f"{name}.png",
                                   "width": w, "speed": speed})
        print(f"[parallax] {name}: {img.size}  speed={speed}  -> {path}")

    with open(os.path.join(OUT, "layers.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"[parallax] manifest -> {OUT}/layers.json")


if __name__ == "__main__":
    main()
