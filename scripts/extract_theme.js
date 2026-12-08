// Run this in the project's live site (browser javascript tool / devtools console).
// It reads the site's real design language and returns a theme JSON for apply_theme.py.
(() => {
  const cs = el => el ? getComputedStyle(el) : null;
  const rgb = s => { const m = (s||'').match(/[\d.]+/g); return m ? m.slice(0,4).map(Number) : null; };
  const opaque = c => c && (c.length < 4 || c[3] > 0.05);
  const hex = c => '#' + c.slice(0,3).map(v => Math.round(v).toString(16).padStart(2,'0')).join('');
  const lum = c => { const f = v => { v/=255; return v<=.03928? v/12.92 : ((v+.055)/1.055)**2.4; }; return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2]); };
  // page background: first opaque background walking down from body
  let bg = null; for (const el of [document.body, document.documentElement, document.querySelector('main'), document.querySelector('section')]) { const c = rgb(cs(el)?.backgroundColor); if (opaque(c)) { bg = c; break; } }
  bg = bg || [255,255,255];
  // tally colours by role
  const tally = (pick) => { const m = new Map(); document.querySelectorAll('body *').forEach(el => { const r = el.getBoundingClientRect(); if (r.width < 4 || r.height < 4) return; const v = pick(el, cs(el), r); if (!v) return; const k = hex(v.c); m.set(k, (m.get(k)||0) + v.w); }); return [...m.entries()].sort((a,b)=>b[1]-a[1]); };
  const text = tally((el,s,r) => { if (![...el.childNodes].some(n => n.nodeType===3 && n.textContent.trim())) return null; const c = rgb(s.color); return opaque(c) ? {c, w: el.textContent.trim().length} : null; });
  const surfaces = tally((el,s,r) => { const c = rgb(s.backgroundColor); if (!opaque(c) || hex(c)===hex(bg)) return null; return {c, w: r.width*r.height}; });
  const buttons = tally((el,s,r) => { if (!el.matches('a,button,[role=button]') || r.height > 80) return null; const c = rgb(s.backgroundColor); return opaque(c) && hex(c)!==hex(bg) ? {c, w: 1} : null; });
  const dark = lum(bg) < 0.2;
  const chroma = h => { const c=[1,3,5].map(i=>parseInt(h.substr(i,2),16)); return Math.max(...c)-Math.min(...c); };
  const accent = (buttons.find(([h]) => chroma(h) > 60) || surfaces.find(([h]) => chroma(h) > 60) || text.find(([h]) => chroma(h) > 60) || [dark ? '#ffffff' : '#000000'])[0];
  const h1 = document.querySelector('h1') || document.querySelector('h2');
  const btn = [...document.querySelectorAll('a,button')].find(el => hex(rgb(cs(el).backgroundColor)||[0,0,0]) === accent);
  const card = [...document.querySelectorAll('body *')].find(el => { const c = rgb(cs(el).backgroundColor); const r = el.getBoundingClientRect(); return opaque(c) && hex(c)!==hex(bg) && r.width>200 && r.height>120; });
  return {
    source: location.href,
    mode: dark ? 'dark' : 'light',
    bg: hex(bg),
    surface: surfaces[0]?.[0] || (dark ? '#111111' : '#ffffff'),
    ink: text[0]?.[0] || (dark ? '#f2f2f2' : '#141414'),
    muted: (() => { const L = h => lum([1,3,5].map(i=>parseInt(h.substr(i,2),16))); const cr = h => { const a=L(h), b=lum(bg); return (Math.max(a,b)+.05)/(Math.min(a,b)+.05); }; const ink = text[0]?.[0]; const lim = ink ? cr(ink) * 0.8 : 99; return text.find(([h]) => h !== ink && chroma(h) < 40 && cr(h) < lim && cr(h) >= 3)?.[0]; })() || (dark ? '#a3a3a3' : '#5c5f52'),
    accent,
    fontHeading: cs(h1)?.fontFamily.split(',')[0].replace(/["']/g,'').trim(),
    fontBody: cs(document.body).fontFamily.split(',')[0].replace(/["']/g,'').trim(),
    headingWeight: cs(h1)?.fontWeight, headingTracking: cs(h1)?.letterSpacing,
    radiusButton: cs(btn)?.borderRadius, radiusCard: cs(card)?.borderRadius,
    topText: text.slice(0,6), topSurfaces: surfaces.slice(0,6), topButtons: buttons.slice(0,4)
  };
})()
