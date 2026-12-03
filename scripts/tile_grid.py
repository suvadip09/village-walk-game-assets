#!/usr/bin/env python3
"""
tile_grid.py  -  Repeat a texture in an NxN grid to prove it tiles seamlessly.
A seamless tile shows no lines between cells; a bad tile shows a visible grid.

Usage:
    python3 scripts/tile_grid.py <tile> <output> [--n 3] [--cell 360]
"""
import argparse
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tile")
    ap.add_argument("output")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--cell", type=int, default=360)
    args = ap.parse_args()

    tile = Image.open(args.tile).convert("RGB").resize((args.cell, args.cell),
                                                       Image.LANCZOS)
    grid = Image.new("RGB", (args.cell * args.n, args.cell * args.n))
    for r in range(args.n):
        for c in range(args.n):
            grid.paste(tile, (c * args.cell, r * args.cell))
    grid.save(args.output)
    print(f"[tile_grid] {args.n}x{args.n} of {args.tile} -> {args.output} "
          f"({grid.width}x{grid.height})")


if __name__ == "__main__":
    main()
