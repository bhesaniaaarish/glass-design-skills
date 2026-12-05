# Rich Visuals

For decks and documents that must look like a design studio made them, not a template. Use when output is called plain, flat, generic, or when a deck needs real product mockups, device screens, or illustrated scenes.

## The one rule that matters

**Do not assemble artwork from PowerPoint/pptxgenjs primitives.** Rounded rectangles plus icons plus a fill colour always reads as a template, no matter how well arranged. A flat deck measures ~2,000 distinct colours per slide; a designed one measures 10,000+.

Instead: render artwork as PNG with PIL at 3x supersampling, then place the finished image on the slide. Slides become large imagery plus clean type. Use `scripts/render_lib.py`.

```python
from render_lib import smartphone, tablet, feature_phone, canvas, finish, S, F, dgrad, card
img = smartphone(420, 860, my_screen_renderer)   # returns crisp RGBA
img.save('gfx/phone.png')
```

## Depth recipe (why rendered art looks real)

- **Never flat-fill.** Every surface is a gradient: `dgrad` diagonal, `vgrad` vertical, `rgrad` radial. Even "white" cards get a 4-8 point tonal shift.
- **Multi-layer soft shadow.** `shadow(im, box, radius, blur, offset, opacity)` paints a blurred rounded-rect underneath. Blur ≈ 2-3x offset. Never PowerPoint's shadow.
- **Glass highlight.** One low-alpha (12-18) white triangle across the top-left of a screen sells it as glass.
- **Physical detail earns realism.** Bezel inset, notch, side button, keypad key shading, speaker slit. Three details is enough; ten is noise.
- **Supersample everything.** Draw at 3x, downsample LANCZOS. This is what removes jaggies on small type inside a mockup.

## Reproducing a real product UI

When the user supplies screenshots, match the actual system, not a generic app: sample its background gradient, card colour, corner radius, type scale and control shapes. Name real elements (status bar, action tiles, bottom nav). A recognisable reproduction is worth more than a prettier invention.

## Illustrated scenes

Environments (a shop, a camp, a queue) render as flat-vector PIL scenes: layered background bands, simple silhouettes for people, three or four hero props with correct proportion. Keep to the deck palette. Cartoon detail is not the goal; recognisable staging is.

## Editorial layout

Consistent page margin (0.75in on 13.33in wide), one content grid, hairline rules under headings, numbered captions beside imagery, generous whitespace. Large image left, caption column right is the workhorse layout. One focal point per slide.

## Aspect-ratio arithmetic (the usual bug)

Always place images at their true ratio and check the bottom edge fits:

```
h = w * (src_h / src_w)
assert y + h <= PAGE_H - footer_band     # else shrink w
```

Never write ad-hoc expressions like `4.2*6.1/6.1*0.689`. Compute the ratio once, name it.

## Mandatory QA loop

Run `scripts/audit_deck.py deck.pptx` after every build. It runs three tiers and prints a pass/fail:

1. **Structural** - the Office validator.
2. **Declared geometry** - shape boxes: off-canvas, text-on-text, text sitting on a mockup.
3. **Rendered glyphs** - converts to PDF and reads real word positions via `pdftotext -bbox`. This is the only tier that catches text that overflows its box at render time; declared coordinates cannot see it.

It also reports distinct colours per slide. Under 6,000 means that slide is still flat and needs real artwork. Mostly-white app screens are the one legitimate exception.

Fix and re-run until all three tiers are zero. Do not ship on tier 1 alone.
