"""Write a project's design language into a deck's :root tokens.

Usage: python apply_theme.py theme.json deck.html [--font-file path/to/font.woff2]

theme.json comes from extract_theme.js (live site), from a Framer project's
ColorStyleTokenNode / TextStylePresetNode values, or is written by hand from
screenshots or a Figma file. Keys: mode, bg, surface, ink, muted, accent,
optional accent2, fontHeading, fontBody, radiusCard, radiusButton.
Derived tokens (lines, dim text, glow, grid) are computed so light and dark
projects both work. Prints contrast ratios and warns below WCAG AA.
"""
import argparse, json, re

def rgb(h): h = h.lstrip('#'); return [int(h[i:i+2], 16) for i in (0, 2, 4)]
def hexs(c): return '#' + ''.join(f'{max(0,min(255,round(v))):02x}' for v in c)
def mix(a, b, t): return hexs([x + (y - x) * t for x, y in zip(rgb(a), rgb(b))])
def lum(h):
    f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = [f(v / 255) for v in rgb(h)]; return .2126 * r + .7152 * g + .0722 * b
def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True); return (la + .05) / (lb + .05)

ap = argparse.ArgumentParser()
ap.add_argument('theme'); ap.add_argument('deck'); ap.add_argument('--font-file')
a = ap.parse_args()
t = json.load(open(a.theme)); dark = t.get('mode', 'dark' if lum(t['bg']) < .2 else 'light') == 'dark'
bg, ink, acc = t['bg'], t['ink'], t['accent']
surface = t.get('surface') or (mix(bg, '#ffffff', .06) if dark else '#ffffff')
muted = t.get('muted') or mix(ink, bg, .38)
# accent used for text must pass AA on the background; nudge it if not
acc2 = t.get('accent2') or acc
for _ in range(20):
    if contrast(acc2, bg) >= 4.5: break
    acc2 = mix(acc2, '#ffffff' if dark else '#000000', .12)
line = 'rgba(255,255,255,.09)' if dark else 'rgba(0,0,0,.09)'
grid = 'rgba(255,255,255,.035)' if dark else 'rgba(0,0,0,.045)'
glow = ','.join(str(v) for v in rgb(acc))
tokens = {
    '--bg': bg, '--s1': surface, '--ln': line, '--grid': grid, '--ink': ink, '--mu': muted,
    '--dim': mix(muted, bg, .25), '--acc': acc, '--acc2': acc2, '--glow': glow,
    '--on-acc': '#ffffff' if contrast('#ffffff', acc) >= contrast('#111111', acc) else '#111111',
    '--r-card': t.get('radiusCard') or '18px', '--r-btn': t.get('radiusButton') or '10px',
    '--frame': '#0B0B0B' if dark else '#1B1C18', '--glow-a': '.16' if dark else '.35',
    '--qr-filter': 'none' if dark else 'invert(1)',
}
font = t.get('fontHeading') or t.get('fontBody') or 'system-ui'
root = ':root{' + ';'.join(f'{k}:{v}' for k, v in tokens.items()) + '}'
h = open(a.deck).read()
h = re.sub(r':root\{[^}]*\}', root, h, count=1)
h = re.sub(r'font-family:Deck,[^;]*;', f'font-family:Deck,"{font}",system-ui,sans-serif;', h, count=1)
if a.font_file:
    h = re.sub(r'src:url\([^)]*\) format\("woff2"\)', f'src:url({a.font_file}) format("woff2")', h, count=1)
open(a.deck, 'w').write(h)
print(root)
for name, fg in [('ink', ink), ('muted', muted), ('accent text', acc2)]:
    r = contrast(fg, bg); print(f'{name:12s} {fg} on {bg}: {r:.2f}:1' + ('' if r >= 4.5 else '  <-- below AA, adjust'))
