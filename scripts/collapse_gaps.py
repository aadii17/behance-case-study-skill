"""Collapse tall empty (near-black) bands left by scroll animations in full-page screenshots.

Usage: python collapse_gaps.py in.jpg out.png [--limit 110] [--threshold 28]
Rows with fewer than 3 pixels brighter than THRESHOLD count as empty; any empty run
longer than LIMIT px is cut down to LIMIT px. Use ~110 for desktop, ~70 for mobile.
"""
import argparse
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--limit", type=int, default=None)
ap.add_argument("--threshold", type=int, default=28)
a = ap.parse_args()

im = Image.open(a.src).convert("RGB")
px = np.asarray(im).astype(int)
limit = a.limit or (110 if im.width > 800 else 70)
empty = (px.max(axis=2) > a.threshold).sum(axis=1) < 3
keep, run = [], 0
for y, e in enumerate(empty):
    run = run + 1 if e else 0
    if not (e and run > limit):
        keep.append(y)
Image.fromarray(px[keep].astype("uint8")).save(a.dst)
print(f"{a.src} {im.size} -> {(im.width, len(keep))}")
