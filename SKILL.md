---
name: behance-case-study
description: Build an interview-ready Behance UX/web case study (2800px PNG panels, PDF, cover, post copy) from a live site, Framer project, Behance link or project notes.
---

# Behance case study builder

Turns a project (live website, Framer project, existing Behance post, or product notes) into a Behance-ready case study the user can also present in an interview: tall PNG panels, a lossless PDF, a cover image and ready-to-paste post copy.

Bundled files (paths relative to this skill's folder):
- `templates/deck_template.html`: token-driven panel CSS (seamless backgrounds, browser/phone frames, crop helper, QR card) to copy and fill.
- `templates/panels.html`: ready panels (challenge, sitemap with grouped grid, before/after, walkthrough with pins, design language, thank-you with QRs).
- `templates/talk_track.md`: speaker-notes skeleton for presenting the deck in an interview.
- `scripts/extract_theme.js`: reads the project's live site and returns its colours, fonts and radii as JSON.
- `scripts/apply_theme.py`: writes that theme into the deck's tokens and checks contrast.
- `scripts/check_layout.py`: finds overlaps, blocks past the panel edge, text overflow and empty panel bottoms.
- `scripts/collapse_gaps.py`: removes empty bands from full-page screenshots.
- `scripts/make_qr.py` / `scripts/verify_qr.py`: transparent QR codes and a decode check on the exported panel.
- `scripts/export_panels.py`: panels to PNG (DPR 2 = 2800px), PDF via img2pdf, cover, zip.
- `scripts/contact_sheet.py`: 2x2 review sheets.
Needs Python with playwright (chromium), pillow, numpy, img2pdf, qrcode and opencv-python; install what's missing.

## 1. Gather facts first (one AskUserQuestion)
Ask only what the material can't tell you:
- Their scope (design, build, brand, copy, SEO, launch…) and who made what (e.g. logo by client).
- Timeline, start/launch date, team (PM, BA, devs, QA) and where requirements came from.
- Theme: the deck follows the project's own design language by default (see step 4). Only ask if the user wants something else.
- Public name / anything to hide (employer, white-label clients, internal names).
- Results. If skipped, use NO numbers. Never invent metrics, research, quotes or stories.
- **The designer's own contact details for the thank-you panel and footer:** name, portfolio URL, email, LinkedIn, Behance (and any others they want). Use exactly what this user gives. Leave out any row they don't provide, and add a portfolio QR only if they give a portfolio URL. Never reuse contact details from examples, earlier projects, other users or the skill's author. If the user is unreachable, leave the contact block out and say so in the final message.
Follow answers exactly ("don't mention X" means nowhere, file names included).

## 2. Get real screens
- **Live site:** with the Framer connector, `api.screenshot(url, {theme, viewport:{width:1440,height:900}})` for desktop and `{width:390,height:844}` for mobile captures full pages. The image is saved to the tool-results folder at full resolution; copy it into the workspace. The workspace shell usually can't reach outside hosts, so don't curl sites.
- **Framer project:** `tree.screenshot(breakpointId)` per breakpoint. Compare with the live site; a draft in the user's own account can be outdated, so prefer the live URL when they differ.
- **No access / private product:** redraw screens as HTML/CSS and render with Playwright at DPR 2-3. Label screens designed for the case study as **Concept**.
- Run `collapse_gaps.py` on full-page captures (scroll animations leave big empty bands).
- Pull text facts (title, meta description, WhatsApp/tel links) with the browser's JS so copy is accurate.

## 3. Story outline (interview order, ~15-20 panels)
Cover (with live-site QR) -> Context/brief (goals + constraints) -> My role & process/timeline -> Users / the questions they bring -> IA or sitemap -> Flows or contact paths -> Wireframes (if any) -> Challenge panels (Problem / Why it mattered / What I considered / Solution, each with a screen + zoomed crop) -> Page walkthroughs with numbered pins -> Key decisions -> Visual direction / design system (real tokens from the project) -> Responsive -> Launch/outcome -> Reflection -> Thank you (the user's own contact details, live-site QR, and a portfolio QR if they gave a portfolio URL).
Anything you wrote that the user didn't state (week split, learnings, visitor assumptions) is softened in the copy ("likely", "many") and flagged as a draft in the final message.

## 4. Theme from the project's design language
The case study should look like it belongs to the product, not to a generic template. Never hand-pick a palette.
1. **Get the tokens from the source**, in this order of preference:
   - Framer project: read `ColorStyleTokenNode` (name, light, dark) and `TextStylePresetNode` (font, weight, size) values with a read-only program.
   - Live site: run `scripts/extract_theme.js` in the browser's JS tool. It returns mode, bg, surface, ink, muted, accent, heading/body font, card and button radius, plus the top colours it found.
   - Figma/design-system file or brand guide the user shares.
   - Screenshots only: sample the background, card, main text and primary-button colours from the captured images.
2. Save them as `theme.json` and sanity-check them against the screenshots (e.g. the accent should be the primary button colour, not a one-off like a WhatsApp green). Fix by hand if needed.
3. `python scripts/apply_theme.py theme.json deck.html --font-file fonts/<font>.woff2`. It writes the tokens, derives lines/grid/glow for light or dark, nudges the accent used for text until it passes AA, and prints contrast ratios.
4. Fonts: use the project's font if it's on fontsource (`npm pack @fontsource(-variable)/<font>`). If it isn't (e.g. Google Sans, proprietary fonts), use the closest open alternative and keep the real font's name on the design-language panel.
5. Keep the product's character in the deck too: its corner radius on cards and buttons, its button style for chips and pins, its light or dark mode, and its imagery style.

## 5. Deck build
- Copy `templates/deck_template.html` and paste panels from `templates/panels.html`. Each `<section class="s">` is 1400px wide with its own height (Behance panels need not match).
- Keep the seamless background (flat base + glow alternating left/right + faint grid lines every 116.666px) so stacked panels flow.
- Screens go in `.bw` (browser) or `.ph` (phone) frames; crop long screenshots with `data-src`, `data-w` (source width), `data-y`, `data-h`.
- Mark intentional overlaps (rotated cover frames, zoomed crops sitting on a screen) with `data-overlap="ok"`.
- Transparent element crops: transparent page + `omit_background=True` so rounded corners stay round.

## 6. QR codes
`python scripts/make_qr.py https://www.site.com qr_site.png --color white`. On light themes the `--qr-filter` token inverts it to black automatically, so one file works for both. Show the full URL as text beside it. After export, check it with `verify_qr.py panel.png x0 y0 x1 y1` (add `--invert` on dark themes).

## 7. Export & package
`python scripts/export_panels.py deck.html Name --dpr 1 --no-package` for review; final: `--dpr 2 --cover cover.html --notes "Behance post details.txt"`. Cover page is 808x632 rendered at 2x (1616x1264). Never use Chromium's print-to-PDF (it resamples images badly).

## 8. Review every panel before delivering
1. `python scripts/check_layout.py deck.html` and fix everything it lists (it exits 1 while problems remain). It also fails if template placeholders are left (e.g. `YOUR NAME`, `you@email.com`, `WWW.SITE.COM`, `example.com`), so nobody's sample details reach the export. It doesn't see SVG connector lines or meaning, so also do step 2.
2. `python scripts/contact_sheet.py out/ /tmp/sheet` and look at each sheet. Check for: text overlapping text or frames; frames cut off at the panel bottom (frame height = width x data-h / data-w + 30); empty panel bottoms (trim height); sitemap/tree connectors that miss box centres or run through boxes and unequal box heights (prefer grouped grids to long lines); pins misaligned with sections; mislabelled screens; logo colliding with images. Re-export after every fix.

## 9. Talk track
Fill `templates/talk_track.md` as `talk-track.md`: 2-3 spoken sentences per panel in first person, timings that add up to the user's slot (default 15-20 min), a 30-second opener, likely interview questions, and a "things not to claim" list (Concept screens, drafts). Include it in the zip.

## 10. Behance copy (`Behance post details.txt`)
Title (`Name | Type | Case Study`), short description with no invented results (who did what, link to the live site), 10 tags, tools, 3 creative fields, cover note.

## 11. Final message
A few sentences: what was made, what is labelled Concept, which parts are drafts to verify, and real problems noticed in the product while capturing it (e.g. mismatched phone numbers, template alt text, leftover template links). Never change the user's Framer project or live site unless asked.
