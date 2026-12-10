#!/usr/bin/env python3
"""Split book contact-sheet images into single panels.

Book gallery sheets (images/gallery/<crop>-b<page>.webp) hold several photos
side by side, each with a printed Arabic name band at the bottom of the panel.
This script:
  * finds panel boundaries by scanning for vertical background-gap columns
  * cuts the printed name band off each panel (keeps the photo whole)
  * saves the panel to images/gallery/split/<name>-p<i>.webp
  * saves the band itself to images/gallery/split/labels/<name>-p<i>.webp
    so the name can be read from a cheap label-only montage

Usage:
  python3 tools/split_panels.py images/gallery/potato-b319.webp [...]
"""
import os
import sys

from PIL import Image

OUT = "images/gallery/split"
LAB = os.path.join(OUT, "labels")


def is_bg(c):
    return c[0] > 185 and c[1] > 195 and c[2] > 170 and abs(c[0] - c[2]) < 60


def is_lightish(c):
    return c[0] > 165 and c[1] > 165 and c[2] > 150


def panel_bounds(im):
    w, h = im.size
    px = im.load()
    gap = [sum(1 for y in range(h) if is_bg(px[x, y])) / h > 0.9 for x in range(w)]
    runs, start = [], None
    for x, g in enumerate(gap):
        if g and start is None:
            start = x
        if not g and start is not None:
            runs.append((start, x - 1))
            start = None
    if start is not None:
        runs.append((start, w - 1))
    gaps = [r for r in runs if r[1] - r[0] >= 6 and r[0] > 5 and r[1] < w - 6]
    bounds, prev = [], 0
    for a, b in gaps:
        bounds.append((prev, a))
        prev = b + 1
    bounds.append((prev, w))
    return [(a, b) for a, b in bounds if b - a > 40]


def band_top(panel):
    """First row in the lower half that starts the printed name band."""
    w, h = panel.size
    px = panel.load()
    fr = [sum(1 for x in range(w) if is_lightish(px[x, y])) / w for y in range(h)]
    for y in range(int(h * 0.5), h - 2):
        if fr[y] > 0.5 and max(fr[y + 1:y + 10] or [0]) > 0.6:
            return y
    return h


def main(paths):
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(LAB, exist_ok=True)
    for path in paths:
        im = Image.open(path).convert("RGB")
        stem = os.path.basename(path).split(".")[0]
        for i, (a, b) in enumerate(panel_bounds(im), 1):
            panel = im.crop((a, 0, b, im.size[1]))
            cut = band_top(panel)
            photo = panel.crop((0, 0, panel.size[0], max(cut - 1, 10)))
            band = panel.crop((0, cut, panel.size[0], panel.size[1])) if cut < panel.size[1] else None
            pf = f"{OUT}/{stem}-p{i}.webp"
            bf = f"{LAB}/{stem}-p{i}.jpg"
            photo.save(pf, "WEBP", quality=88)
            if band is not None and band.size[1] > 2:
                band.save(bf, "JPEG", quality=85)
            else:
                bf = "-"
            print(f"{pf} {photo.size}  band {'-' if band is None else band.size}")


if __name__ == "__main__":
    main(sys.argv[1:])
