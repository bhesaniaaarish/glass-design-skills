# White Glass Word kit

docx-js engine for designed Word documents: glass cover with document control on page 1, contents from a live TOC field, chapter openers with corner art, glass figures, VS Code style code cards, status and key boxes, back cover. Any Glass Family theme, any brand pack (neutral by default).

## Folders
- `eng/`: `cnlib.js` (H1, H2, H3, paragraphs with `**bold**` and `{badge}` markup, bullets, numbered lists, tables, key boxes, step cards, pull quotes, figures, header, footer), `doc.js` (`render({ id, meta, sections })`: cover, contents, chapters, back cover; confidentiality notice from the brand pack), `theme.js` (theme and brand bridge), `blank.js` (blank template), `proof.js` (component proof), `code.js` (code cards), `gfigs.js` (journey, roadmap and placeholder figures), `wg.js` and `diag.js` (glass figure primitives).
- `glass/`: the Glass Family engine (themes, art, sequence diagrams, brand packs).
- `art/`: cover, chapter corner, back cover and step badges, rendered by `node ../glass/engine/gf.js kit`.
- `figs/`: figures used by the documents.
- `tools/`: `build.sh <doc> [once]` (three passes until the page map is stable), `finish.sh <doc> <OutputName> "<Title>"` (sanitize, character sweep, validate when a validator is present, render, PDF sanitize, TOC check, text sweep), plus pack, postfix, pagemap, sanitize and sweep scripts.

## New document
1. `cd eng && npm i opentype.js` (docx, sharp, react, react-dom, react-icons come from the repository runtime or a local install). LibreOffice is needed for renders; Carlito fonts for metrics.
2. Theme and art: `node ../glass/engine/gf.js recommend --text "<title, summary, audience>" --surface doc`, then `node ../glass/engine/gf.js kit --theme <id> --comp <hero> --dir ../art [--brand <key>]`.
3. Copy `blank.js` to `<doc>.js`; set `meta` (title1, title2, subtitle, month, type, version, author, reviewers, status, backLine, docTitle) and the render id.
4. Write chapters with the cnlib helpers; figures with `gfigs.js` or `../glass/engine/seq.js` into `../figs`.
5. `bash ../tools/build.sh <doc>`, then `OUT=out bash ../tools/finish.sh <doc> <OutputName> "<Title>"`; review page 1 at full size and a contact sheet of every page.

Environment: `GLASS_THEME` and `GLASS_BRAND` override `art/glass.json`; `DOC_AUTHOR` sets the metadata author in the sanitizers; `SKILLS_PUBLIC` points at an installed Anthropic docx skill when you want the OOXML validator in finish.sh.
