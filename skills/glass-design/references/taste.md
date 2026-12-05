# Taste Pass

Runs on every designed deliverable (document, deck, diagram, HTML artifact) after the first build and before the surface gates. The chosen Glass Family theme outranks every line here: glassmorphism is used generously on every deliverable (section 0), Calibri (or its metric match Carlito) is the base face, and the theme accents are the only accents.

## 0. Glass, generously
Covers, openers, header bands, cards, callouts, key and status boxes, figure and diagram panels, deck panels, table header bands and HTML surfaces are glass: gradient frost, white rim, top sheen, soft theme-tinted shadow over a glow field (glass-family engine, glass-docs figures). Body page backgrounds stay white and carry glass components on them. Text on glass keeps fill alpha at least 0.9 behind it and passes section 3; dense field tables and code blocks keep solid cell fills inside a glass frame. A flat panel where a glass one fits is a defect.

## 1. Design read (before building)
One line in working notes: "Reading this as <deliverable> for <audience> who will <decide or build>, in <theme>." The audience sets imagery (Imagery rules) and density: top management and regulators get one idea per slide or page and the fewest words; bank integration teams get dense tables and payloads. An uncertain read gets one bounded either/or question.

## 2. Never ship the first render
Render, view every changed page or slide as an image, critique against sections 3 and 4, refine, render again. The first render is a draft. Stop after the second refinement round once only matters of taste remain.

## 3. Readability (mechanical: scripts/audit_deck.py contrast)
- Text against whatever sits behind it on the render, glass, gradient and photo included: 4.5:1 for body and labels, 3:1 for large text (about 18 pt, or 14 pt bold, and up). audit_deck.py measures it on decks and on any document PDF.
- Token pairs that pass for body text on white FFFFFF: ink 17213A 15.97, body 3D4656 9.51, muted 6B7385 4.76, blue 2F62C9 5.66, deep orange B35A13 4.79, green 188644 4.63.
- Token pairs that fail for small text: orange EC7B25 on white 2.83, light green 2FB868 on white 2.57, light blue 5B8DEF on white 3.23 (large text only), white on an EC7B25 fill 2.83. Small text in these colours takes the deep variant; badge numbers and pill text on orange sit on a B35A13 fill or in navy on the orange tint.
- Muted 6B7385 on zebra F3F6FC is 4.39: text inside zebra rows uses body 3D4656.
- On navy 263779: white 11.02, ice C9D6F5 7.57, labels A9B8DA 5.54 pass. A9B8DA on the top canvas stop 2F4594 is 4.40, so small labels near the top of a cover or opener take C9D6F5.
- Accent colours carry bars, rules, icons, fills and large numerals; small text takes the ink or deep variant.

## 4. AI-tell catalogue (match, then rewrite the element)
Layout
- Identical card grids: three or four same-size tiles of icon, heading and two lines, slide after slide. Use one dominant tile with supporting tiles, a table, a flow or a comparison instead.
- A kicker in small tracked capitals above every heading, or 01 / 02 / 03 markers on every section. Numbers appear only where the content is a real sequence; step numbers in flows and diagram badges are standard and stay.
- Hero-metric template: giant number, small label, three supporting stats, gradient accent, where no sourced figure exists. Figures appear only with provenance (tech-doc-author); a missing figure stays blank.
- Decoration strips ("SECURE. SCALABLE. INTEROPERABLE."), version stamps on covers or slides outside the version header, "No. 01" sub-labels, more than one middle dot per line.
- Ghost cards: a 1 px border plus a wide soft shadow on the same element. Choose one.
- Corner radius outside the theme tokens, or more than one radius system in a deliverable.
- Gradient-filled text. Text is a solid token colour.
- Flat, glassless panels and cards where section 0 calls for glass; glass rendered as a plain grey tint with no rim, sheen or depth.
- Fake product screens built from rectangles. Use real app screens captured from HTML mock-ups, or the user's own product images.
- Sketchy or hand-drawn SVG scenes and clip-art doodles. Real objects chosen by the imagery rules, or abstract glass art.
- Purple-blue AI glow, neon outer glows, cream and brass palettes. A theme is a choice, not a reflex: if the look could be guessed from "tech deck" alone, the theme was not applied.

Copy
- Generic sample data: John Doe, Acme Bank, 99.99 percent, 1234567890. Samples use canon sample values where the canon defines them, otherwise realistic names and valid-format fictitious identifiers with organic amounts; never a real person's identifiers.
- Filler verbs beyond the banned-word list: elevate, unlock, empower, revolutionize, next-gen, supercharge, streamline, world-class.
- "Not just X, it is Y" and "X theater" constructions (doc-studio prose-tells.md governs prose structure).
- A generic stage label as the whole heading (Phase 02, Stage 1): the heading names the action or asserts the finding.

## 5. HTML artifacts and web pages
Sections 1 to 4 apply, plus: visible focus states, a prefers-reduced-motion fallback for every animation, motion under 300 ms on transform and opacity only, touch targets at least 44 px. Web craft beyond this: frontend-design skill.

## 6. Pre-send (adds to the surface gates)
1. Design read written in working notes.
2. Second render reviewed as images.
3. audit_deck.py contrast PASS on the deck, or on the document PDF.
4. Section 4 walked on every changed page or slide.
5. No element that carries no information.
