"""Find layout breakage in a deck before exporting.

Usage: python check_layout.py deck.html
Checks each <section class="s">:
  - blocks (absolutely positioned children of the section) that run past the panel's right or bottom edge
  - blocks that overlap each other (ignored: .tag, .pin, svg, and anything with data-overlap="ok")
  - text that overflows its own box (clipped or spilling)
  - template placeholders still in the text (sample names, emails, URLs)
Mark intentional overlaps (rotated cover frames, callouts sitting on a screen) with data-overlap="ok".
Exit code 1 if problems are found.
"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright

JS = r"""
() => {
  const out = [];
  const skip = el => el.matches('.tag,.pin,svg,script,style') || el.closest('[data-overlap="ok"]');
  const label = el => (el.className && typeof el.className==='string' ? '.'+el.className.split(' ')[0] : el.tagName.toLowerCase()) + ' "' + (el.innerText||'').trim().slice(0,40).replace(/\s+/g,' ') + '"';
  document.querySelectorAll('section.s').forEach((s, si) => {
    const sr = s.getBoundingClientRect();
    const all = [...s.children].filter(el => getComputedStyle(el).position === 'absolute' && !el.matches('.tag,svg,script,style'));
    const blocks = all.filter(el => !skip(el));
    const rects = blocks.map(el => el.getBoundingClientRect());
    all.filter(el => skip(el)).forEach(el => { const r = el.getBoundingClientRect(); if (r.bottom > sr.bottom + 1) out.push(`panel ${si+1}: ${label(el)} runs ${Math.round(r.bottom - sr.bottom)}px past the bottom (raise panel height)`); });
    blocks.forEach((el, i) => {
      const r = rects[i];
      if (r.bottom > sr.bottom + 1) out.push(`panel ${si+1}: ${label(el)} runs ${Math.round(r.bottom - sr.bottom)}px past the bottom (raise panel height)`);
      if (r.right > sr.right + 1 && !el.matches('.bw,.ph')) out.push(`panel ${si+1}: ${label(el)} runs ${Math.round(r.right - sr.right)}px past the right edge`);
      for (let j = i + 1; j < blocks.length; j++) {
        const q = rects[j];
        const ox = Math.min(r.right, q.right) - Math.max(r.left, q.left), oy = Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top);
        if (ox > 4 && oy > 4) out.push(`panel ${si+1}: overlap ${Math.round(ox)}x${Math.round(oy)}px between ${label(el)} and ${label(blocks[j])}`);
      }
    });
    s.querySelectorAll('*').forEach(el => {
      if (skip(el) || el.matches('.crop,.crop *,img')) return;
      const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
      if (!hasText) return;
      if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).display !== 'inline') out.push(`panel ${si+1}: text overflows its box: ${label(el)}`);
    });
    const gap = sr.bottom - Math.max(...all.map(el => el.getBoundingClientRect().bottom), sr.top);
    if (gap > 180) out.push(`panel ${si+1}: ${Math.round(gap)}px empty at the bottom (trim height)`);
  });
  const PH = /YOUR NAME|YOUR-PORTFOLIO|you@email\.com|LINKEDIN\.COM\/IN\/YOU|BEHANCE\.NET\/YOU|WWW\.SITE\.COM|SITE\.COM|example\.com|PROJECT NAME|CHALLENGE HEADLINE|STATEMENT HEADLINE|PLACEHOLDER|FONT NAME|CHILD \d|PAGE [A-D]\b/;
  document.querySelectorAll('section.s').forEach((s, si) => {
    const m = (s.innerText || '').match(PH);
    if (m) out.push(`panel ${si+1}: template placeholder left: "${m[0]}" (fill with this user's real details or delete the row)`);
  });
  return out;
}
"""

async def main(deck):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1400, "height": 1000})
        await pg.goto(Path(deck).resolve().as_uri()); await pg.wait_for_load_state("load")
        await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(600)
        issues = await pg.evaluate(JS); await b.close()
    print("\n".join(issues) if issues else "No layout problems found.")
    sys.exit(1 if issues else 0)

asyncio.run(main(sys.argv[1]))
