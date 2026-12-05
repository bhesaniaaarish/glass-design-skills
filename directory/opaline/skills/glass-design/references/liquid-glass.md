
# Liquid Glass

Apple's Liquid Glass material (introduced 2025): translucent layers that blur, saturate, and refract the content behind them, with specular highlights on edges and large concentric corner radii. Layer this on frontend-design for web craft and references/apple.md for the base system.

## Core CSS recipe (HTML artifacts)
- Surface: background rgba(255,255,255,0.10) on dark themes, rgba(255,255,255,0.60) on light; backdrop-filter: blur(24px) saturate(170%); -webkit-backdrop-filter identical.
- Edge lighting: 1px border from a linear-gradient stroke, lighter at top-left, darker at bottom-right (use border-image or a wrapping pseudo-element), plus an inset top highlight: box-shadow inset 0 1px 0 rgba(255,255,255,0.25).
- Depth: one soft ambient outer shadow only, large blur, 6 to 10 percent opacity.
- Geometry: large continuous radii (16 to 28px), and concentric nesting: inner radius = outer radius minus padding.
- Refraction cue: a very subtle diagonal sheen via an overlay gradient at 3 to 6 percent white opacity.

## Non-negotiable usage rules
- Glass is for the chrome layer only: navigation, toolbars, cards, controls. Body content stays opaque.
- The effect requires a colorful or graded background behind it; on flat white it disappears. Provide one.
- Maximum two stacked glass layers. Never glass on glass on glass.
- Text on glass must keep contrast: raise fill opacity or add a local scrim behind text blocks before shrinking font weight.
- Wrap in @supports (backdrop-filter: blur(1px)) with a solid translucent fallback.

## Static media (decks, PDFs, PNGs)
Simulate: pre-blur the region of the background image, overlay a translucent rounded rectangle, add the 1px light top stroke and dark bottom stroke, soft shadow. In pptxgenjs use a pre-rendered blurred image patch, since live blur does not exist in PowerPoint.

## Judgement test
The surface should read as a physical pane floating above live content, not a gray box. If removing the background makes the design look unchanged, the glass is fake.
