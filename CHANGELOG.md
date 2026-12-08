# Changelog

## 1.1.1 — 2026-12-08
- The thank-you panel and footer use the current user's own contact details: the skill asks for them, leaves out anything not given, and never reuses details from examples or earlier decks.
- Templates use neutral placeholders (YOUR NAME, you@email.com, WWW.SITE.COM), and `check_layout.py` fails if any are left in a deck.

## 1.1.0 — 2026-12-08
- QR codes invert automatically on light themes.
- Theme now follows the project's own design language: `extract_theme.js` (live site) and `apply_theme.py` (tokens + contrast check); template is fully token-driven for light and dark projects.
- `check_layout.py`: automatic check for overlaps, blocks past the panel edge, text overflow and empty panel bottoms.
- `templates/panels.html`: ready panels (challenge, sitemap, before/after, walkthrough, design language, thank-you).
- `templates/talk_track.md` and a talk-track step for interviews.

## 1.0.0 — 2026-12-08
- First version: workflow, deck template, capture, QR, export and review scripts.
