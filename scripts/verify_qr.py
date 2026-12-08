"""Decode a QR code inside an exported panel to confirm it survived rendering.

Usage: python verify_qr.py panel.png x0 y0 x1 y1 [--invert]
Use --invert for white-on-dark codes.
"""
import argparse
import cv2
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("png"); ap.add_argument("box", nargs=4, type=int)
ap.add_argument("--invert", action="store_true")
a = ap.parse_args()
g = np.asarray(Image.open(a.png).convert("L"))
x0, y0, x1, y1 = a.box
crop = g[y0:y1, x0:x1]
if a.invert:
    crop = 255 - crop
print(cv2.QRCodeDetector().detectAndDecode(np.pad(crop, 40, constant_values=255))[0] or "NOT DECODED")
