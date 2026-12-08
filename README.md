# behance-case-study skill

A Claude skill that turns a project (live website, Framer project, Behance post or product notes) into an interview-ready Behance case study:

- 1400px-wide panels exported at 2800px (Behance lightbox size), any height
- A lossless PDF of the same panels
- A 1616×1264 cover
- Ready-to-paste Behance title, description, tags, tools and creative fields

## Contents

| Path | What it does |
| --- | --- |
| `SKILL.md` | The workflow Claude follows |
| `templates/deck_template.html` | Panel styles: seamless backgrounds, browser/phone frames, screenshot crop helper, QR card |
| `scripts/collapse_gaps.py` | Removes empty bands from full-page screenshots |
| `scripts/make_qr.py` | Transparent QR code + decode check |
| `scripts/verify_qr.py` | Decodes a QR inside an exported panel |
| `scripts/export_panels.py` | Panels to PNG, PDF and zip (plus cover) |
| `scripts/contact_sheet.py` | 2×2 review sheets |

## Requirements

Python 3 with `playwright` (Chromium), `pillow`, `numpy`, `img2pdf`, `qrcode` and `opencv-python`.

## Install

Zip this folder (with `SKILL.md` at the top level) and upload it as a skill in Claude, or place it in your skills directory.
