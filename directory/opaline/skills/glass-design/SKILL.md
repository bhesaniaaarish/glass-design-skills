---
name: glass-design
description: "Glass design system for every deliverable and surface: Word, PDF, PowerPoint, HTML, posters, social posts, banners, certificates, workbooks and sequence diagrams. 16 light and dark glass themes chosen by content, tone and purpose, asked, or picked at random; brand-neutral by default. Use whenever something must look designed."
---

# Glass Design

Router. Settle the theme (section 1), the brand (section 2) and the surface (section 3) before building, then build with the tools of the session and pass the gates (section 5). Everything here is instructions and tokens: build each surface with the libraries the session already has (python-pptx, a docx library, SVG and an image library, HTML and CSS).

Read before building: references/glass-templates.md (layout catalogue and material rules), references/taste.md (taste pass for every designed output). On request: references/apple.md (minimal base), references/liquid-glass.md (CSS recipe for HTML).

## 1. Theme: content, tone, purpose; ask or random

Tokens for all 16 themes are in themes.json: `pal` (a1, a2, a3 accents and base), `field.glows` (glow centres as fractions of the canvas, radius, colour, strength), `glass` (frost, edge, shadow; `tint` on dark themes), `orb` (sphere colours), `doc` (document title, accent, table head, rule and zebra colours), `text` (text colours on dark themes) and `chart` (series colours).

1. A theme the user names, or one a file already records (keyword `glass:<theme>`), wins. A new version of a file keeps its theme.
2. Otherwise match the content to the table and offer the best three. With the user present, ask once (three themes plus "Surprise me"); unattended, take the first and say which in one line.

| Content, tone or purpose | Themes, best first |
|---|---|
| General, specification, technology, API, architecture | pearl, sapphire-ice, navy-glass |
| Board, leadership, vision, awards, certificates, invitations | champagne, obsidian-gold, royal-amethyst |
| Launch, keynote deck, innovation | midnight-aurora, triad-prism, lilac-haze |
| Operations, data, security, runbooks | deep-ocean, monsoon-teal, arctic-silver |
| Policy, audit, regulation, formal notes | arctic-silver, pearl, sapphire-ice |
| Community, welfare, sustainability, agriculture | emerald-mist, saffron-dawn, emerald-night |
| Personal, family, festive, weddings | rose-quartz, saffron-dawn, triad-prism |

Light themes (white glass): pearl, saffron-dawn, emerald-mist, sapphire-ice, triad-prism, champagne, lilac-haze, arctic-silver, monsoon-teal, rose-quartz. Dark: navy-glass, midnight-aurora, obsidian-gold, deep-ocean, royal-amethyst, emerald-night. Documents keep white body pages in every theme.

3. Record the choice as the keyword `glass:<theme>` in the file properties so later versions keep it.

## 2. Brand

Neutral by default: no marks, and a "[Logo]" placeholder only in proofs. Use a logo only from an official file the user supplies, cropped and never redrawn or recoloured. On a dark surface a logo with a white background sits on a white glass plaque.

## 3. Surfaces

| Surface | How to build | Notes |
|---|---|---|
| PowerPoint deck | glass-deck skill | Only the soft glow is a picture; every card, sphere, icon, table and text box is a native, editable shape. |
| Word document | glass-docs skill | Page 1 carries document control: author, reviewers when given, status. |
| Cover, poster, social post (1080 x 1350, 1080 x 1080), banner (1584 x 396), og image (1200 x 630), video title (1920 x 1080), certificate | Draw as SVG at the target size following the art recipe below, then convert to PNG or JPEG; A4 art at 1654 x 2338 or more | In an editable file, text stays native on top of the art; text is baked into the image only for image-only surfaces. |
| Sequence diagram | SVG in the diagram style of references/glass-templates.md section 6 | Same theme as the document. |
| Workbook | Header fill 263779 with white bold text and a bottom rule in the theme accent; zebra rows in `doc.zebra`; frozen header; status tints (done E8F4EC, pending FDF1E6, failed FBEAEA); fit to one page wide | Keep formulas live. |
| HTML page | Theme tokens as CSS variables and references/liquid-glass.md | |

Art recipe (any glass surface):
1. Field: the theme base colour, then each `field.glows` entry as a large radial gradient (centre and radius as fractions of the canvas, the given colour and strength), blurred well; add the theme's soft light ribbons where they help.
2. Grain: a fine noise layer at 2 to 4 percent so gradients do not band.
3. Glass panels: a rounded rectangle filled top to bottom from 82 percent to 50 percent white (dark themes: the `glass.tint` at 78 percent), a 1.25 px white rim, a sheen across the top fifth fading to clear, a wide soft ambient shadow plus a tight contact shadow in `glass.shadow`.
4. Spheres: a radial gradient from a light tint through the colour to a deep shade, offset up and left, with a soft white highlight ellipse at the top.
5. One focal composition that carries meaning: linked spheres for networks and trust, stacked waves for operations, an arch for awards and invitations, floating orbs for launches, an isometric stage for multi-party flows, a bento of tiles for platforms.

## 4. Imagery

- No stock photographs or stock images unless the user asks. Generated glass art and the user's own files are the default.
- If photography is asked for: free sources only, objects and places that fit the audience, no brand names.
- No paid or credit-consuming generation tools unless the user asks.

## 5. Quality bar and gates

- Disciplined glass: one level of glass (never glass inside glass), ambient plus contact shadow, a bright top rim, a sheen across the upper fifth, highlights only on spheres.
- Never cartoon, clip-art or low-resolution icons or art; icons sit inside glossy gems or spheres; art at 200 dpi or more.
- No decorative geometry that carries no meaning. One focal point per surface.
- Page 1 of every document and the cover of every deck carry document control: author, reviewers when given, status or date.
- Alignment: one grid, equal gutters, cards in a row share top and height, titles on at most two lines, nothing clipped.
- Contrast: every text pair passes references/taste.md section 3 on the render; text sits on the most opaque part of the glass.
- Before delivery: the file opens without repair; render every page or slide and look at the cover and two dense pages at full size, then all of them together; walk the taste pass.
- No filler text, placeholder tags or self-referential narration in any deliverable or diagram.

## 6. A look outside the family

For a named style (minimal, festive, a brand, "match this file"): write a one-line brief (audience, where it is seen, the feeling asked for); take tokens from the reference or the subject (canvas, ink, one accent with deep and tint variants, at most two typefaces, one radius, one shadow, one spacing unit); check every text pair; proof the cover and one dense page first, then build the rest the same way.
