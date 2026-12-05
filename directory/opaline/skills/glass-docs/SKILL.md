---
name: glass-docs
description: "Designed Word documents in the White Glass look: glass cover with document control (author, reviewers, status) on page 1, live contents, chapter openers, glass figures and sequence diagrams, code cards, status boxes and a back cover, in any of 16 glass themes. Use for approach notes, concept notes, specifications, reports and any Word deliverable that must look designed."
---

# Glass Docs (White Glass Word look)

Everything stays editable: text is native Word text in styles that match the look, so text added later in Word matches; art is a picture behind text; figures are pictures with captions. Build with the session's Word library (the built-in docx skill when available) and the theme tokens in the glass-design skill (themes.json, `doc` block).

## Steps
1. **Structure first.** Settle the outline and content before design. Writing rules: tech-doc-author and doc-studio.
2. **Theme.** Choose with glass-design section 1; record `glass:<theme>` in the file keywords.
3. **Art.** Draw with the glass-design art recipe: a full-page A4 cover (1654 x 2338 px or more) whose upper third stays calm for the title and whose middle carries the hero composition; a quieter back cover; a small corner piece for chapter openers.
4. **Page 1.** The cover art as a picture behind text at full page; the title in two lines (`doc.title1` then `doc.title2`), a one-line subtitle and a short accent rule; a document control card near the foot (a two-column table on a light fill: Author, Reviewed by, Status) and a date card beside it (month in `doc.month`, document type, version). Never leave document control out.
5. **Body.** A4, white pages, margins 2 cm; Contents as a live Word table-of-contents field; headings in `doc.title1` with keep-with-next; chapter openers with the corner art; tables with a `doc.head` header fill, a 1.5 pt top rule in `doc.rule` and `doc.zebra` rows; captions under figures; code samples in a dark card (fill 1E1E1E, monospace 9 pt, light text) with a title bar; status boxes as one-cell tables tinted for supported, conditional or not recommended.
6. **Finish.** Update the contents, render every page to PDF and check page 1 and two dense pages at full size, then all pages together. Deliver the .docx, with the PDF when asked.

## Rules
- Page 1: title, the theme hero, the document control card (author, reviewers, status) and the date card.
- No stock images unless asked; heroes and figures carry meaning; no filler text or placeholder tags in delivered files.
- A status box or single table row alone on a page is fixed by tightening a title, merging bullets or shortening a cell, never by shrinking type.
- Body text 10.5 pt or more; every text pair passes the contrast rule in glass-design references/taste.md.
