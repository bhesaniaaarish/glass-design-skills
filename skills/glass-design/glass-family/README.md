# Glass Family engine

Sixteen glass themes (ten light, six dark), six meaningful hero compositions, modular brand packs (neutral by default; add your own), and one engine per surface. No stock imagery: every picture is generated; logos come only from files you put in brands/assets.

## Files
- `themes.json`: themes with palette, field glows, ribbons, glass, orb, document tokens (doc), dark text tokens, chart palette, fit tags and preferred heroes.
- `brands/brands.json` and `brands/assets/`: brand packs. `neutral` carries no marks; `example` is the template for your own brand (logo and white logo paths, footer, copyright, an optional three-colour accent bar, and the dark-surface rule: plaque, direct or none). No logo files ship here.
- `engine/theme.js`: list, seeded `pick`, `ask` (AskUserQuestion options), `recommend` (content, tone and purpose), exports `docx`, `pptx`, `xlsx`, `css`, `slidesCss`, contrast `audit`.
- `engine/surfaces.js`: art for cover-a4, back-a4, corner, band, opener-a4, slide-title, slide-section, slide-content, poster-a4, social-portrait, social-square, og, linkedin-banner, email-banner, video-title, certificate, swatch.
- `engine/comps.js`: heroes iso, orbs, waves, bento, arch, network (two phase: back, blurred backdrop, front glass).
- `engine/pptx_glass.py`: native PowerPoint decks (only the glow is a picture; every card, sphere, icon, table and text box is an editable shape): layouts cover, section, cards, compare, bento, metrics, process, timeline, table, statement, closing.
- `engine/seq.js`: glass sequence diagrams from a JSON spec.
- `engine/xlsx_glass.py`: workbook styler.
- `engine/gf.js`: CLI.

## Setup
Node 18+, sharp, react, react-dom and react-icons (from /opt/npm-tools/node_modules or a local npm i); opentype.js optional (real Carlito metrics). Python 3 with Pillow, numpy, python-pptx, openpyxl. Fonts: Carlito, Inter, Inter Display, DejaVu Sans Mono.

## Commands
```
node engine/gf.js list [--mode light|dark]
node engine/gf.js recommend --text "<title, summary, audience>" [--tone formal|warm|premium|technical] [--surface doc|deck|poster]
node engine/gf.js ask --seed "<title>" --n 3          # three candidates for AskUserQuestion
node engine/gf.js pick --seed "<title>" [--audience regulator,technology]   # seeded random
node engine/gf.js render <surface> --theme <id> --comp <id> [--brand <key>] --out file.jpg [--preview '{"title":"..","author":".."}']
node engine/gf.js kit --theme <id> --comp <id> [--brand <key>] --dir <kit>/art    # White Glass kit art: cover, corner, back, badges, glass.json
node engine/gf.js showcase --out dir                          # swatch per theme plus contact sheet
node engine/gf.js css|slidescss|docx|pptx|xlsx|audit --theme <id>
python3 engine/pptx_glass.py spec.json out.pptx --theme <id> [--brand <key>]
python3 engine/pptx_glass.py --demo out.pptx --theme <id>
node engine/seq.js flow.json flow.png --theme <id> [--dark]
python3 engine/xlsx_glass.py in.xlsx out.xlsx --theme <id> [--title-row] [--status-col Status]
```

## Deck spec (pptx_glass.py)
```json
{"theme": "pearl", "brand": "neutral", "footer": "optional footer text", "slides": [
 {"layout": "cover", "kicker": "", "title": "", "subtitle": "", "author": "", "reviewers": ["", ""], "date": "", "glyph": "network"},
 {"layout": "cards", "kicker": "", "title": "", "arrows": true, "band": ["Label", "Key line with **bold**"],
  "cards": [{"tag": "", "title": "", "text": "", "note": "", "note_tint": "a1|a2|a3", "tint": "white|a1|a2|a3", "glyph": "user", "featured": false}]},
 {"layout": "compare", "left": "Today", "right": "With the new model", "rows": [{"label": "", "sub": "", "glyph": "identity", "left": "", "right": ""}]},
 {"layout": "bento", "hero": {"glyph": "", "value": "", "title": "", "text": ""}, "cells": [{"glyph": "", "title": "", "text": ""}]},
 {"layout": "metrics", "items": [{"value": "", "label": "", "note": ""}]},
 {"layout": "process", "steps": [{"title": "", "text": ""}]},
 {"layout": "timeline", "events": [{"date": "", "title": ""}]},
 {"layout": "table", "head": [], "rows": [[]], "widths": []},
 {"layout": "section", "num": "02", "title": "", "sub": "", "items": []},
 {"layout": "statement", "text": "", "sub": ""},
 {"layout": "closing", "title": "", "lines": []}]}
```
Glyphs (native shapes): identity, data, asset, bank, phone, doc, user, lock, chart, clock, network, shield. Text accepts `**bold**`. Speaker notes: `"notes"` on any slide. Background glow per slide: optional `"orbs": [[x, y, r, "hex", strength]]` in fractions of the slide.

## Sequence spec (seq.js)
```json
{"actors": [{"id": "client", "name": "Client", "role": "Mobile app", "icon": "MdAccountBalance", "tone": "navy|a1|a2|a3|grey"}],
 "phases": [{"label": "Onboarding", "from": 1, "to": 4, "tone": "a1"}],
 "steps": [{"from": "client", "to": "api", "label": "CreateOrder", "sub": "first page", "kind": "req|resp|ack|value|fail|self", "note": ""}]}
```

## Recording the look
Word, PowerPoint and Excel: core keywords `glass:<theme>`; the glass-docs kit: `art/glass.json`. A patch or new version reads the record and keeps the same theme and hero.
