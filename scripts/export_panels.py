"""Export every <section class="s"> in a deck HTML as its own PNG, then build a PDF and zip.

Usage: python export_panels.py deck.html Name [--dpr 2] [--cover cover.html] [--notes "Behance post details.txt"]
Outputs: out/Name-NN.png (2800px wide at dpr 2), "Name Case Study - Behance.pdf",
"Name Behance HQ.zip" (panels/, cover, notes). Use --dpr 1 for quick review exports.
"""
import argparse, asyncio, glob, os, zipfile
from pathlib import Path
from playwright.async_api import async_playwright

ap = argparse.ArgumentParser()
ap.add_argument("deck"); ap.add_argument("name")
ap.add_argument("--dpr", type=float, default=2)
ap.add_argument("--cover"); ap.add_argument("--notes")
ap.add_argument("--no-package", action="store_true")
a = ap.parse_args()
deck = Path(a.deck).resolve(); out = deck.parent / "out"; out.mkdir(exist_ok=True)

async def shoot():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--force-color-profile=srgb"])
        pg = await b.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=a.dpr)
        await pg.goto(deck.as_uri()); await pg.wait_for_load_state("load")
        await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(800)
        n = await pg.evaluate("document.querySelectorAll('section.s').length")
        for i in range(n):
            await pg.locator("section.s").nth(i).screenshot(
                path=str(out / f"{a.name}-{i+1:02d}.png"), animations="disabled")
        if a.cover:
            cp = await b.new_page(viewport={"width": 808, "height": 632}, device_scale_factor=2)
            await cp.goto(Path(a.cover).resolve().as_uri()); await cp.wait_for_load_state("load")
            await cp.evaluate("document.fonts.ready"); await cp.wait_for_timeout(500)
            await cp.screenshot(path=str(deck.parent / f"{a.name}-Behance-Cover.png"))
        await b.close()
        return n

n = asyncio.run(shoot())
print(f"exported {n} panels")
if a.no_package:
    raise SystemExit
import img2pdf
fs = sorted(glob.glob(str(out / f"{a.name}-*.png")))
(deck.parent / f"{a.name} Case Study - Behance.pdf").write_bytes(img2pdf.convert(fs))
with zipfile.ZipFile(deck.parent / f"{a.name} Behance HQ.zip", "w", zipfile.ZIP_STORED) as z:
    for f in fs:
        z.write(f, "panels/" + os.path.basename(f))
    cov = deck.parent / f"{a.name}-Behance-Cover.png"
    if cov.exists(): z.write(cov, cov.name)
    if a.notes: z.write(a.notes, "Behance post details.txt")
for f in fs:
    mb = os.path.getsize(f) / 1e6
    if mb > 10: print(f"WARNING {os.path.basename(f)} is {mb:.1f}MB (Behance recommends <10MB)")
print("packaged")
