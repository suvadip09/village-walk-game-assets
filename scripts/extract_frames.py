#!/usr/bin/env python3
"""
extract_frames.py  -  Extract N evenly-spaced frames from an animation video
and remove the background from each -> transparent, trimmed PNG frames.

Replaces the "export frames in Blender / a video editor" step from the video.

Usage:
    python3 scripts/extract_frames.py <video> <out_dir> [--count 8]
        [--start 0.0] [--end 1.0]   # fraction of the clip to sample within

--start/--end let you skip a bad intro/outro and sample only the clean middle.
"""
import os
import argparse
import numpy as np
import cv2
from PIL import Image
from rembg import remove, new_session

_SESSION = new_session("u2net")   # reused across frames for speed/consistency


def trim(img, pad=2):
    a = np.array(img)[:, :, 3]
    ys, xs = np.where(a > 10)
    if len(xs) == 0:
        return img
    x0, y0 = max(0, xs.min() - pad), max(0, ys.min() - pad)
    x1, y1 = min(img.width, xs.max() + pad + 1), min(img.height, ys.max() + pad + 1)
    return img.crop((x0, y0, x1, y1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out_dir")
    ap.add_argument("--count", type=int, default=8)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=1.0)
    ap.add_argument("--frames", default=None,
                    help="explicit comma-separated frame indices (overrides "
                         "--count/--start/--end); use to grab one clean cycle")
    ap.add_argument("--prefix", default="frame")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    cap = cv2.VideoCapture(args.video)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total <= 0:
        raise SystemExit(f"Could not read frames from {args.video}")
    if args.frames:
        idxs = np.array([int(x) for x in args.frames.split(",")])
    else:
        lo, hi = int(total * args.start), int(total * args.end) - 1
        idxs = np.linspace(lo, max(lo, hi), args.count).astype(int)
    print(f"[extract_frames] {args.video}: {total} frames, sampling {list(idxs)}")

    for i, fidx in enumerate(idxs):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(fidx))
        ok, bgr = cap.read()
        if not ok:
            continue
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        cut = remove(Image.fromarray(rgb), session=_SESSION)
        cut = trim(cut.convert("RGBA"))
        path = os.path.join(args.out_dir, f"{args.prefix}_{i:02d}.png")
        cut.save(path)
        print(f"  frame {i}: src#{fidx} -> {cut.size} {path}")
    cap.release()


if __name__ == "__main__":
    main()
