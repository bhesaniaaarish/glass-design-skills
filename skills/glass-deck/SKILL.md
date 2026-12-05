---
name: glass-deck
description: "Native, fully editable glass PowerPoint decks: only the soft colour glow is a picture, every glass card, sheen, sphere, link, icon, table and text box is a real PowerPoint shape. 11 layouts, 16 themes, brand packs, document control on the cover. Use for any PowerPoint, PPTX, deck, presentation or slides request."
---

# Glass Deck

Builds a .pptx from a JSON spec with `engine/pptx_glass.py`. Theme tokens come from `themes.json`, brand packs from `brands/brands.json` (the same files as the glass-design skill; choose the theme there with `gf.js recommend` when that skill is installed, or pick from the list below).

```
python3 engine/pptx_glass.py spec.json out.pptx --theme <id> [--brand neutral|<your key>]
python3 engine/pptx_glass.py --demo demo.pptx --theme midnight-aurora
```
Requires Python 3 with python-pptx, Pillow and numpy.

## Workflow
1. Content first: one idea per slide, titles as assertions ("Onboarding time falls from five days to one"), never topic labels; detail goes to an annexure slide.
2. Choose a layout per slide and write the spec (glass-family README in glass-design, or the docstring at the top of pptx_glass.py):
   - `cover`: kicker, title, subtitle, author, reviewers, date, glyph; brand logo from the pack; a native network hero.
   - `section`: number, title, one line, agenda items.
   - `cards`: two to four cards with icon sphere, tag, title, text, note pill; `arrows` for a progression; `featured: true` on the one card that is the answer.
   - `compare`: today versus the new model, row by row.
   - `bento`: one hero tile plus four cells.
   - `metrics`, `process`, `timeline`, `table`, `statement`, `closing`.
   - `band` on any slide adds the key-message band; `notes` adds speaker notes; `**bold**` works in text.
3. Build, then render every slide (LibreOffice to PDF, then pdftoppm) and review: alignment, no clipped text, no orphan words, body text 12.5 pt or more, titles on at most two lines.
4. Validate the package (any OOXML validator) and deliver.

Themes: pearl, saffron-dawn, emerald-mist, sapphire-ice, triad-prism, champagne, lilac-haze, arctic-silver, monsoon-teal, rose-quartz (light); navy-glass, midnight-aurora, obsidian-gold, deep-ocean, royal-amethyst, emerald-night (dark).

Glyphs (native shapes): identity, data, asset, bank, phone, doc, user, lock, chart, clock, network, shield.

## Rules
- No stock images unless the user asks; no decorative pyramids or prisms; every visual carries meaning.
- The cover carries document control (author, reviewers when given, date).
- Logos only from official files in `brands/assets/`; a logo with a white background sits on a glass plaque.
- Keep everything editable: never flatten text or shapes into the background picture.
