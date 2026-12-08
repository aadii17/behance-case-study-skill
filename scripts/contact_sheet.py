"""Make 2x2 review sheets from exported panels so every panel can be eyeballed quickly.

Usage: python contact_sheet.py out/ /tmp/sheet
"""
import glob, sys
from PIL import Image
src, prefix = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(f"{src}/*.png"))
for g in range(0, len(fs), 4):
    ims = [Image.open(f) for f in fs[g:g+4]]
    ims = [i.resize((700, int(i.height * 700 / i.width))) for i in ims]
    while len(ims) < 4: ims.append(Image.new("RGB", (700, 10)))
    h1 = max(ims[0].height, ims[1].height); h2 = max(ims[2].height, ims[3].height)
    c = Image.new("RGB", (1400, h1 + h2), "white")
    for k, im in enumerate(ims): c.paste(im, ((k % 2) * 700, 0 if k < 2 else h1))
    c.save(f"{prefix}{g//4}.png"); print(f"{prefix}{g//4}.png")
