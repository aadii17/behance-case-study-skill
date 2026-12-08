"""Make a transparent-background QR code and verify it decodes.

Usage: python make_qr.py https://example.com out.png [--color white|black]
"""
import argparse
import numpy as np
import qrcode
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("url"); ap.add_argument("dst")
ap.add_argument("--color", default="white", choices=["white", "black"])
ap.add_argument("--box", type=int, default=20)
a = ap.parse_args()

q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=1, box_size=a.box)
q.add_data(a.url); q.make()
m = np.kron(np.array(q.get_matrix()), np.ones((a.box, a.box))) > 0
rgba = np.zeros((*m.shape, 4), "uint8")
rgba[m] = [255, 255, 255, 255] if a.color == "white" else [0, 0, 0, 255]
Image.fromarray(rgba, "RGBA").save(a.dst)

try:
    import cv2
    test = np.pad(np.where(m, 0, 255).astype("uint8"), 40, constant_values=255)
    decoded = cv2.QRCodeDetector().detectAndDecode(test)[0]
    print("decoded:", decoded)
    assert decoded == a.url, "QR did not decode to the URL"
except ImportError:
    print("opencv not installed; skipped decode check")
