# Changelog

## 2.0.1 (23 December 2026)
- Word pages stand upright. All 22 kinds of page that used to lie across have a layout of their own for an upright page: flows run down, lanes stand side by side, and the words print at a readable size.
- `--paper portrait`, `mixed` or `landscape`, and `"paper"` on one page, for when you do want a wide page.
- Short sections follow each other on one page instead of starting a new one.
- Drawings sit exactly on the text margins, and key figures stay with their drawing.
- `"docx"` on a page holds what that page says or shows differently in Word.
- The build tells you every word it had no room for in Word, instead of leaving it out in silence.
- Charts drawn as shapes show their names and values again, in Word, PDF, pictures, draw.io and on the web. Version 2.0.0 left out the month names there; the live charts in PowerPoint always had them.
- The glow under a diamond or a rounded box follows its outline, and number tags in a scene no longer touch.
- A page file of your own can bring an `upright` drawing for Word.
- In Word, small boxes keep every word: one size for all names and one for all details of a drawing, with clear room on all sides. Counts of a flow stand on its lines.
- `versus` takes a `state` for each side, such as "Subject to approval", on slides and in Word, and its two headings have one size.
- Facts in the legend of an `arch` page and the notes of its zones are shown in Word. A card without an icon of its own gets one that exists.

## 2.0.0 (22 December 2026)
Opaline becomes the design studio harness for AI agents. The repository moves from `glass-design-skills` to `opaline-design-harness`; old links forward.
- New skill `opaline-studio`: one content file becomes PowerPoint, Word, Excel, web page, draw.io, SVG, Markdown, PDF, PNG, JPG and GIF. Scenes with 3D things also become STL, OBJ and GLB.
- 30 page types, among them sequence, swimlane, architecture, flow, data model, dashboard, phones, journey, plan and risk, and a free page that joins any parts.
- Any colour from words, a hex code, a seed or a brand. 48 ready looks, light and dark. Eleven line patterns, or none.
- 29 things and solids drawn in depth: laptop, phone, server, database, building, shop, bank, truck, card reader, card, parcel, papers, coins, cloud and more, on plinths, a floor, a street or a tray. 52 outlines, any SVG, any OBJ or STL file.
- Five agents: taste director, studio designer, narrator, file tester and, on request, principal designer. A piece is final when the designer and the narrator both pass it. They read a list of lessons first.
- Turned parts: shafts, flanges, housings, bolts, nuts and blades from one outline, with the light of metal, also as STL, OBJ and GLB.
- A page can have a look of its own; PowerPoint gets a slide master for each.
- A checker that measures fit, contrast, lines and page edges.
- The Opaline mark: a dragon in opal glass. Say it. See it. Change it.
- Works with any AI: skill zip, tool server (MCP), a client for ten providers and local models, and a prompt to paste.
- Packages travel with the engine. No office program is needed.
- Guides to add parts and pages, and to port the engine.
- The first seven skills stay as they were.
- Safer start: the Python packages travel as the unchanged files from PyPI, checked before use. Locked and patched dependencies, pinned actions, monthly update checks.
- Code samples: light words on a near-black card with a title bar, in Word, on the web and, with the new `code` part, on slides.
- The brand: logo files, colours and rules in `brand`.

## 1.0.0 (5 December 2026)
First public release of Opaline.
- Seven skills: glass-design, glass-deck, glass-docs, doc-studio, tech-doc-author, ooxml-surgeon, research-studio.
- Sixteen glass themes (ten light, six dark), chosen by content, tone and purpose, asked, or seeded random.
- Native PowerPoint decks with eleven layouts; only the glow is a picture.
- White Glass Word kit with document control on page 1.
- Glass art for seventeen surfaces, glass sequence diagrams, workbook styling and CSS tokens.
- Claude Code plugin and marketplace manifests, install script, smoke test and CI.
