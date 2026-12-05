---
name: glass-design
description: "Glass design system for every deliverable and surface: Word, PDF, PowerPoint, Slides, Excel, HTML, posters, social posts, banners, certificates, diagrams and sequence diagrams. 16 light and dark glass themes chosen by content, tone and purpose (or asked, or seeded random), modular brand packs, native editable glass decks, generated glass art. Use whenever something must look designed."
---

# Glass Design

Router. Settle the theme (section 1), the brand (section 2) and the surface (section 3) before any build, then build with the bundled engine and pass the gates (section 5).

Engine and full command reference: glass-family/README.md. Layout catalogue and material rules distilled from Apple Liquid Glass and visionOS, Microsoft Fluent acrylic and Mica, and premium keynote practice: references/glass-templates.md. Taste pass for every designed output: references/taste.md. Other systems on request: references/apple.md (minimal base), references/liquid-glass.md (CSS recipe), references/rich-visuals.md (device mockups, illustrated scenes, deck QA).

Runtime: Node 18+ with sharp, react, react-dom, react-icons (opentype.js optional); Python 3 with Pillow, numpy, python-pptx, openpyxl; fonts Carlito, Inter, Inter Display, DejaVu Sans Mono. The repository installer sets these up.

## 1. Theme selection: content, tone, purpose; ask or random

1. A theme the user names, or the one a file already records (keywords `glass:<theme>`), wins. A patch or new version keeps its theme.
2. Otherwise run `node glass-family/engine/gf.js recommend --text "<title, one-line summary, audience>" --surface doc|deck|poster [--tone formal|warm|premium|technical]`. It maps the content to fit tags (regulator, board, specification, payments, welfare, skilling, technology, operations, vision, festive, community, personal and more) and returns the three best themes with a hero composition that matches the meaning.
3. With the user present: render `swatch` for the three candidates, show the sheet, and ask once (the three plus "Surprise me"; `gf.js ask` gives option labels and previews). Unattended, or on "surprise me" or "random": take the top recommendation, or `gf.js pick --seed "<title>"` for a seeded random pick, and state the choice in one line. The seed is the title, so rebuilds keep the same look.
4. Record the choice: keywords `glass:<theme>` in DOCX, PPTX and XLSX; `art/glass.json` in the glass-docs kit.

Themes. Light (white glass): pearl, saffron-dawn, emerald-mist, sapphire-ice, triad-prism, champagne, lilac-haze, arctic-silver, monsoon-teal, rose-quartz. Dark: navy-glass, midnight-aurora, obsidian-gold, deep-ocean, royal-amethyst, emerald-night. Documents keep white body pages in every theme.

Heroes (each must carry meaning): network (trust, interoperability, networks), iso (multi-party flows, specifications), bento (platforms, capabilities, technology), waves (operations, continuity), arch (vision, board, awards, invitations), orbs (programmes, launches). Every theme passes `gf.js audit` (WCAG text pairs); keep it so when adding one.

## 2. Brand packs (modular)

`glass-family/brands/brands.json`. `neutral` has no marks (a `[Logo]` placeholder where a client adds its own). `example` is the template for any organisation: logo and white-logo paths in `brands/assets/`, footer, copyright, an optional three-colour accent bar, and the dark-surface rule (`plaque`: logo on a white glass plaque; `direct`: white logo straight on dark; `none`). Pass `--brand <key>` to gf.js and pptx_glass.py. Logos only from official files the user supplies, cropped, never redrawn or recoloured. A logo with a white background always sits on a plaque.

## 3. Surfaces and engines

| Surface | Engine | Notes |
|---|---|---|
| PowerPoint deck | glass-deck skill, or `python3 glass-family/engine/pptx_glass.py spec.json out.pptx --theme T --brand B` | Only the soft glow is a picture; cards, sheens, spheres, links, glyphs, chevron orbs, tables and text are native, named, editable shapes. Layouts: cover, section, cards, compare, bento, metrics, process, timeline, table, statement, closing. |
| Slides in an HTML deck tool | `gf.js slidescss --theme T` as the base stylesheet | Same layouts as HTML sections. |
| Word document | glass-docs skill (White Glass kit) with `GLASS_THEME=T` and art from `gf.js kit` | Page 1 carries document control. |
| Cover, opener, chapter corner, header band, poster, social (1080 x 1350, 1080 x 1080), og image, LinkedIn banner, email banner, video title, certificate | `node glass-family/engine/gf.js render <surface> --theme T --comp C [--brand B] --out f.jpg` | Art only; text stays native in the target file. `--preview '{...}'` bakes sample text for proofs only. |
| Sequence diagram | `node glass-family/engine/seq.js flow.json out.png --theme T` | Same theme as the document. |
| Workbook | `python3 glass-family/engine/xlsx_glass.py in.xlsx out.xlsx --theme T --status-col Status` | Navy header, theme zebra, status tints, frozen panes, fit-to-width print. |
| HTML page or dashboard | `gf.js css --theme T` (CSS variables) | Glass per references/liquid-glass.md. |

Template first: a later change is one edit to a spec or a token file, never hand-placed shapes.

## 4. Imagery

- No stock photographs or stock PNG images unless the user asks for them. Generated glass art and the user's own files are the default.
- If photography is requested: free sources only, objects and places that fit the audience, no people, no brand names or third-party app screens, no credit lines in the deliverable.
- Product artwork that must blend is composited into the art with shadow and glow, never pasted as a rectangle.
- No paid or credit-consuming generation tools unless the user asks.

## 5. Quality bar and gates (binding)

- Disciplined glass: a rich aurora field with fine grain, one level of glass (never glass inside glass), ambient plus contact shadow, a bright top rim, a sheen across the upper fifth, specular highlights only on spheres and gems.
- Never cartoon, clip-art, flat or low-resolution icons or art; icons only inside glossy gems or spheres; art rendered at 200 dpi or more.
- No pyramids, prisms or decorative geometry that carries no meaning. One focal point per surface.
- Page 1 of every document and the cover of every deck carry document control: author, reviewers when given, status or date.
- Alignment: one grid, equal gutters, cards in a row share top and height, icons optically centred, titles on at most two lines, nothing clipped or touching a margin by accident.
- Text contrast: every text pair passes references/taste.md section 3; text sits on the most opaque part of the glass.
- Before delivery: validator PASS for Office files; render every page or slide; review the cover and two dense pages or slides at full size, then a contact sheet of all; `python3 scripts/audit_deck.py` on decks and on document PDFs (contrast PASS); taste pass (references/taste.md).
- No filler text, placeholder tags or self-referential narration in any deliverable or diagram.

## 6. A look outside the family

For a named style (royal, minimal, festive, a brand, "match this file"): write a one-line brief (audience, where it is seen, the feeling asked for); derive tokens from the reference file or the subject (canvas, ink, one accent with deep and tint variants, at most two typefaces, one radius, one shadow, one spacing unit); check every text pair; proof the cover and one dense page first; then build with the same engines. A look the user approves and asks to keep becomes a new theme entry in themes.json.
