---
name: glass-deck
description: "Native, fully editable glass PowerPoint decks: only the soft colour glow is a picture; every glass card, sheen, sphere, connector, icon, table and text box is a real PowerPoint shape. Eleven layouts, 16 themes, document control on the cover. Use for any PowerPoint, PPTX, deck, presentation or slides request."
---

# Glass Deck

Builds a .pptx with python-pptx in the session, using the theme tokens in the glass-design skill (themes.json) and the shape recipes in references/native-glass.md. Choose the theme with glass-design section 1.

## Workflow
1. Content first: one idea per slide; titles are assertions ("Onboarding time falls from five days to one"), never topic labels; detail goes to an annexure slide.
2. Choose a layout per slide:
   - cover: kicker, title, subtitle, document control (author, reviewers, date) on a glass card at left; a native network of linked spheres at right.
   - section: large number, title, one line, agenda items with small spheres.
   - cards: two to four glass cards in a row with an icon sphere, tag, title, text and a note pill; chevron orbs between cards for a progression; one card may be featured (accent tint, gradient ring, soft outer glow).
   - compare: rows of label chip, today, arrow orb, new model.
   - bento: one tall hero tile with a large figure plus four cells.
   - metrics: three or four tiles with a large value, label and note.
   - process: numbered sphere badges over cards joined by chevrons.
   - timeline: a glowing rail with alternating event cards.
   - table: a glass frame with a solid header row and zebra rows.
   - statement: one sentence on a wide glass card.
   - closing: title and two or three lines.
   - Any slide may add a key-message band at the foot and speaker notes.
3. Build: 13.333 x 7.5 in slide; per slide one background picture generated from the theme glows (glass-design art recipe, field only), then every element as a shape from references/native-glass.md, named for what it is ("Card 2 title"). Fonts: Calibri; titles 28 to 32 pt bold, body 12.5 pt or more.
4. Render every slide to images and review: alignment on one grid, no clipped text, no orphan words, titles on at most two lines, contrast per glass-design references/taste.md.
5. Check the file opens without repair, then deliver.

## Rules
- No stock images unless the user asks; no decorative geometry; every visual carries meaning.
- The cover carries document control (author, reviewers when given, date).
- Logos only from official files the user supplies; on dark slides a logo with a white background sits on a white glass plaque.
- Keep everything editable: never flatten text or shapes into the background picture.
