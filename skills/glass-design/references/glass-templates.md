# Glass templates: principles and layout catalogue

Distilled from the leading glass systems (Apple Liquid Glass and visionOS glass, Microsoft Fluent acrylic and Mica, the 2026 aurora and bento keynote patterns used by premium product companies) and from production deck and document builds. Every layout below exists in the Glass Family engines (pptx_glass.py layouts, surfaces.js surfaces, seq.js) or is composed from their parts.

## 1. Material rules (all surfaces)

1. Glass is a layer above a rich field. The field carries colour (two to four soft aurora glows in the theme colours); the glass carries content. A plain field under glass looks like grey plastic.
2. One level of glass. Never place a translucent panel inside another translucent panel; nested glass muddies contrast. Inside a glass card use solid tints, chips and spheres instead.
3. Depth comes from four cues together: a wide soft ambient shadow, a tight contact shadow, a bright top rim with a quieter bottom rim, and a sheen across the upper fifth. Missing any one of them reads flat.
4. Grain. A fine noise layer (1 to 2 levels) over the field removes gradient banding and makes the material read as real; both engines add it by default.
5. Text sits on the most opaque part of the glass. Light glass behind text is at least 82 percent white at the top and 50 percent at the bottom; dark glass at least 78 percent tint. Body text is never on the raw field.
6. Type on glass is one step heavier than on paper: titles bold, labels bold tracked caps, body regular at 12.5 pt or more on slides and 10.5 pt in documents.
7. One accent family per surface; semantic green and red only for success and failure.
8. Specular highlights only on objects that are meant to feel physical (spheres, gems, orbs, the hero lens). Cards get a sheen, never a hotspot.
9. No stock photographs, no clip art, no cartoon icons, no emoji. Icons live inside glossy gems or spheres, drawn as native shapes (decks) or crisp vector glyphs (art), at 200 dpi or more.
10. No decorative geometry without meaning. A hero shows the idea (network for trust and interoperability, isometric plates for multi-party flows, bento for platforms, waves for continuity, arch for vision and ceremony). No pyramids or prisms as filler.

## 2. Featured card treatment

Used once per slide at most, for the answer, the recommendation or the new model: tinted glass in the primary accent, a gradient ring outline (accent to white to second accent) and a soft exterior glow. Set `"featured": true` on a card in pptx_glass.py.

## 3. Slide layouts (16:9, native shapes, pptx_glass.py)

| Layout | Use it for | Composition |
|---|---|---|
| cover | Opening | Brand logo top left (plaque when the logo has a white field), one large glass panel with kicker, title, subtitle and the document control rows (Author, Reviewed by, Date), a meaningful native hero at the right (network of spheres around a hub icon sphere). |
| section | Chapter divider | Glass panel with a thin numeral in the kicker colour, gradient rule, title, one line; agenda dots with items at the right. |
| cards | Two to four parallel ideas, stages, pillars | Glass cards with icon sphere, tag, title, one line, tinted note pill at the foot; chevron orbs between cards for a progression; key band at the bottom. |
| compare | Today versus the new model, row by row | Navy glass label pills with icon spheres, warm glass for today, accent glass for the new model, chevron orbs between. |
| bento | Platform, capability set, product | One hero tile (big number or statement) plus four cells with icon spheres; strict 2:1 width ratio. |
| metrics | Three or four numbers | Glass tiles with a coloured bar, a big number, label and note. |
| process | Four or five ordered steps | Glass cards with numbered spheres on the top edge, chevron orbs between. |
| timeline | Roadmap and milestones | Gradient rail with sphere nodes, cards alternating above and below, dashed stems, cards clamped inside the margins. |
| table | Roles, fields, comparison data | Native table (navy header, theme zebra) on one glass sheet. |
| statement | One sentence that must land | Wide glass slab with a vertical accent and one large line. |
| closing | Thank you, contact, questions | Centred glass panel. |

Readability gates on every slide: body 12.5 pt or more, labels 9 pt or more, titles at most two lines, nothing past y 7.0 in except the footer row, gaps on one rhythm (0.22 to 0.32 in), every card in a row the same height and top.

## 4. Document templates (A4)

| Template | Structure |
|---|---|
| White Glass (glass-docs kit) | White page cover with glass hero in the lower half, logo top left, title frames, document control card (author, reviewers, status) bottom left and date card bottom right; chapter corner art; brand accent bar footer. Any light or dark Glass Family theme applies. |
| Navy Glass | Dark canvas cover and openers (navy-glass theme), header band per section (`band` surface), navy heading bars, white body. |
| One-page brief | Cover geometry compressed: brand band, title, one dominant exhibit, three supporting glass blocks, footer. |

Page 1 always carries document control: author, reviewers (when given) and status or version.

## 5. Other surfaces (surfaces.js)

cover-a4, back-a4, corner, band, opener-a4, slide-title, slide-section, slide-content, poster-a4, social-portrait (1080 x 1350), social-square, og (1200 x 630), linkedin-banner, email-banner, video-title (1920 x 1080), certificate (A4 landscape), swatch. Art only; text stays native wherever the surface is editable.

## 6. Diagrams (seq.js)

- Sequence: frosted actor cards with gems and a colour top bar, dashed lifelines with a soft colour glow, glass activation bars, glowing request beams, dashed responses, dotted grey acks, numbered glass badges on the line near the origin, labels on frosted pills centred over the span, self steps as loops with the label to the right, notes as tinted pills, phases as frosted bands with a solid label chip, legend in neutral ink.
- Flow and architecture: tier bands as frosted glass, node cards as glass with a left accent bar and gem, beams with glow, pill labels on edges.
- All diagrams take the document's theme (`--theme`), so a Saffron Dawn document gets saffron diagrams. Text 22 px or more at 1760 px width; every label read on the render before it ships.

## 7. Composition checklist before delivery

Alignment to one grid (left edges, tops and baselines line up across cards); equal gutters; nothing touching a margin by accident; no orphan word in a title; icons optically centred in their spheres; numbers right aligned in tables; one focal point per surface; contact sheet viewed at full size for the cover and two dense pages or slides.
