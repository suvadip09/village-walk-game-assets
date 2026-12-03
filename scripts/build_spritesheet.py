#!/usr/bin/env python3
"""
build_spritesheet.py  -  Pack transparent animation frames into a single sprite
sheet (uniform grid) and write a JSON frame map. One row per animation.

Replaces the Blender sprite-export step from the video.

Each frame is placed in a uniform cell: centered horizontally and
bottom-aligned (feet on the cell floor) so the character does not jitter
vertically between frames.

Usage:
    python3 scripts/build_spritesheet.py <out.png> <out.json> \
        --anim walk:assets/sprites/walk_frames \
        --anim wave:assets/sprites/wave_frames
"""
import os
import json
import glob
import argparse
import numpy as np
from PIL import Image


def load_frames(d):
    files = sorted(glob.glob(os.path.join(d, "*.png")))
    return [Image.open(f).convert("RGBA") for f in files]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_png")
    ap.add_argument("out_json")
    ap.add_argument("--anim", action="append", required=True,
                    help="name:dir  (repeatable)")
    ap.add_argument("--pad", type=int, default=6)
    ap.add_argument("--fps", type=int, default=10)
    ap.add_argument("--max-h", type=int, default=320,
                    help="scale frames so each is at most this tall (keeps the "
                         "sheet small enough for phones)")
    args = ap.parse_args()

    anims = []
    for spec in args.anim:
        name, d = spec.split(":", 1)
        frames = load_frames(d)
        if not frames:
            raise SystemExit(f"no PNG frames in {d}")
        # downscale tall video frames so the sheet stays phone-friendly
        scaled = []
        for fr in frames:
            if fr.height > args.max_h:
                s = args.max_h / fr.height
                fr = fr.resize((max(1, round(fr.width * s)), args.max_h),
                               Image.LANCZOS)
            scaled.append(fr)
        anims.append((name, scaled))

    # uniform cell size = max frame dims (+ padding) across every animation
    cw = max(f.width for _, fs in anims for f in fs) + args.pad * 2
    ch = max(f.height for _, fs in anims for f in fs) + args.pad * 2
    cols = max(len(fs) for _, fs in anims)
    rows = len(anims)

    sheet = Image.new("RGBA", (cols * cw, rows * ch), (0, 0, 0, 0))
    manifest = {"image": os.path.basename(args.out_png),
                "frameWidth": cw, "frameHeight": ch,
                "fps": args.fps, "animations": {}}

    for r, (name, frames) in enumerate(anims):
        rects = []
        for c, fr in enumerate(frames):
            x = c * cw + (cw - fr.width) // 2          # centre horizontally
            y = r * ch + (ch - args.pad - fr.height)    # bottom-align feet
            sheet.alpha_composite(fr, (x, y))
            rects.append({"x": c * cw, "y": r * ch, "w": cw, "h": ch})
        manifest["animations"][name] = {"row": r, "count": len(frames),
                                        "frames": rects}
        print(f"[spritesheet] {name}: {len(frames)} frames, row {r}")

    sheet.save(args.out_png)
    with open(args.out_json, "w") as f:
        json.dump(manifest, f, indent=2)
    # also emit a .js wrapper the single-file demo can load via <script src>
    # (works under file://, where fetch() of local JSON is blocked)
    js_path = os.path.splitext(args.out_json)[0] + ".js"
    with open(js_path, "w") as f:
        f.write("window.SPRITE_JSON = " + json.dumps(manifest) + ";\n")
    print(f"[spritesheet] cell {cw}x{ch}, grid {cols}x{rows} -> {args.out_png}")
    print(f"[spritesheet] frame map -> {args.out_json} (+ {js_path})")


if __name__ == "__main__":
    main()
