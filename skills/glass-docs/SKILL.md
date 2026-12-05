---
name: glass-docs
description: "Designed Word documents in the White Glass look: glass cover with document control (author, reviewers, status) on page 1, live contents, chapter openers, glass figures and sequence diagrams, code cards, status boxes, back cover; any of 16 glass themes and any brand pack. Use for approach notes, concept notes, specifications, reports and any Word deliverable that must look designed."
---

# Glass Docs (White Glass Word kit)

Everything stays editable: text is native Word text in styles that match the look (text added in Word matches), art layers are pictures behind text, figures are pictures with captions.

Setup per session: copy `kit/` to a working folder, then `cd kit/eng && npm i opentype.js` (the repository installer provides docx, sharp and react). Kit reference: kit/README.md.

## Steps
1. **Structure first.** Settle the outline and content before any design work. Writing rules: tech-doc-author and doc-studio when installed.
2. **Theme and brand.** `node ../glass/engine/gf.js recommend --text "<title, summary, audience>" --surface doc`. With the user present, show three swatches (`gf.js render swatch`) and ask; otherwise take the top pick or `gf.js pick --seed "<title>"`. Brand: `neutral` (no marks) or a brand pack the user supplies (official logo files only).
3. **Art.** `node ../glass/engine/gf.js kit --theme <id> --comp <hero> --dir ../art [--brand <key>]` renders cover, corner, back and badges in the theme and records `art/glass.json`.
4. **Build.** Copy `eng/blank.js`; fill `meta` including `author`, `reviewers` and `status` (page 1 document control, never left out); write chapters; `bash ../tools/build.sh <doc>` until PAGEMAP STABLE.
5. **Finish.** `OUT=out bash ../tools/finish.sh <doc> <Name> "<Title>"`: TOC MATCHES FINAL RENDER, sweep CLEAN. Deliver the .docx and the sanitized .pdf together.

## Rules
- Page 1: title frames, the theme hero, the document control card (author, reviewers, status) and the date card.
- No stock images unless asked; heroes and figures carry meaning (no decorative pyramids); no filler text or placeholder tags in delivered files.
- Body: white pages; headings in navy; tables with a light head fill, accent top rule and zebra rows; captions under figures.
- A status box or single table row alone on a page is fixed by tightening a title, merging bullets or shortening a cell, never by shrinking type.
- QA: full-size render of page 1 and two dense pages, then a contact sheet of every page.
