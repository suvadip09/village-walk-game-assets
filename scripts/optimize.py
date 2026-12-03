#!/usr/bin/env python3
"""
optimize.py  -  Compress every PNG in assets/ for low-end Android:
  1. optionally cap very large images to a sensible max dimension
  2. pngquant (lossy 8-bit palette, near-lossless on flat cartoon art)
  3. report total pack size against the 5 MB budget

Usage:
    python3 scripts/optimize.py [--budget-mb 5]
"""
import os
import glob
import subprocess
import argparse
from PIL import Image

# per-file max dimension caps (longest side). Textures/backgrounds don't need
# to be huge on a phone; the sprite sheet stays crisp.
CAPS = {
    "assets/textures/ground.png": 512,
    "assets/character/character_fullsheet.png": 900,
}
DEFAULT_CAP = 1600          # anything bigger than this gets scaled down
QUALITY = "60-88"            # pngquant quality window


def cap_size(path):
    # NEVER resize a sprite sheet: its JSON frame-map coordinates are in pixels,
    # so changing the sheet's dimensions would invalidate them. Compress only.
    if "spritesheet" in os.path.basename(path):
        return False
    cap = CAPS.get(path, DEFAULT_CAP)
    im = Image.open(path)
    if max(im.size) > cap:
        s = cap / max(im.size)
        im = im.convert("RGBA").resize((round(im.width * s), round(im.height * s)),
                                       Image.LANCZOS)
        im.save(path)
        return True
    return False


def pngquant(path):
    try:
        subprocess.run(["pngquant", "--quality", QUALITY, "--speed", "1",
                        "--force", "--strip", "--output", path, path],
                       check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        # pngquant exits non-zero if it can't hit quality; keep original
        return False
    except FileNotFoundError:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget-mb", type=float, default=5.0)
    args = ap.parse_args()

    files = sorted(glob.glob("assets/**/*.png", recursive=True))
    before = sum(os.path.getsize(f) for f in files)

    for f in files:
        b0 = os.path.getsize(f)
        resized = cap_size(f)
        pngquant(f)
        b1 = os.path.getsize(f)
        tag = " (resized)" if resized else ""
        print(f"  {f}: {b0//1024} KB -> {b1//1024} KB{tag}")

    after = sum(os.path.getsize(f) for f in files)
    mb = after / 1e6
    print(f"\n[optimize] pack: {before/1e6:.2f} MB -> {mb:.2f} MB "
          f"(budget {args.budget_mb} MB) "
          f"{'OK ✅' if mb <= args.budget_mb else 'OVER ❌'}")


if __name__ == "__main__":
    main()
