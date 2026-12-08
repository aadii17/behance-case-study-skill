# behance-case-study skill

A Claude skill that turns a project (live website, Framer project, Behance post or product notes) into an interview-ready Behance case study that follows the project's own design language:

- 1400px-wide panels exported at 2800px (Behance lightbox size), any height
- A lossless PDF of the same panels
- A 1616×1264 cover
- Speaker notes for presenting it in an interview
- Ready-to-paste Behance title, description, tags, tools and creative fields

## Contents

| Path | What it does |
| --- | --- |
| `SKILL.md` | The workflow Claude follows |
| `templates/deck_template.html` | Token-driven panel styles: seamless backgrounds, browser/phone frames, screenshot crop helper, QR card |
| `templates/panels.html` | Ready panels: challenge, sitemap, before/after, walkthrough, design language, thank-you |
| `templates/talk_track.md` | Speaker notes skeleton for interviews |
| `scripts/extract_theme.js` | Reads a live site's colours, fonts and radii as theme JSON |
| `scripts/apply_theme.py` | Applies the project's theme to the deck and checks contrast |
| `scripts/check_layout.py` | Finds overlaps, overflow and cut-off panels |
| `scripts/collapse_gaps.py` | Removes empty bands from full-page screenshots |
| `scripts/make_qr.py` | Transparent QR code + decode check |
| `scripts/verify_qr.py` | Decodes a QR inside an exported panel |
| `scripts/export_panels.py` | Panels to PNG, PDF and zip (plus cover) |
| `scripts/contact_sheet.py` | 2×2 review sheets |

## Your details

The skill contains no personal data. Each time it runs it asks for the designer's own name, portfolio, email and social links for the thank-you panel, and the layout check fails if any template placeholder is left.

## Requirements

Python 3 with `playwright` (Chromium), `pillow`, `numpy`, `img2pdf`, `qrcode` and `opencv-python`.

## Install

Zip this folder (with `SKILL.md` at the top level) and upload it as a skill in Claude, or place it in your skills directory.
