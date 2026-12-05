# Native glass shapes in python-pptx

python-pptx has no API for alpha gradients, glows or path gradients, so each recipe writes the DrawingML fill or effect into the shape's properties. Colours are six-digit hex without `#`; alpha and positions are in thousandths of a percent (82000 is 82 percent).

## Helpers

```python
from pptx.oxml.ns import qn
from lxml import etree

NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'

def _el(xml):
    return etree.fromstring(f'<root {NS}>{xml}</root>')[0]

def stop(pos, color, alpha=None):
    a = f'<a:alpha val="{alpha}"/>' if alpha is not None else ''
    return f'<a:gs pos="{pos}"><a:srgbClr val="{color}">{a}</a:srgbClr></a:gs>'

def set_fill(shape, fill_xml):
    sp_pr = shape._element.spPr
    for tag in ('a:noFill', 'a:solidFill', 'a:gradFill'):
        for old in sp_pr.findall(qn(tag)):
            sp_pr.remove(old)
    geom = sp_pr.find(qn('a:prstGeom'))
    geom.addnext(_el(fill_xml))

def set_effect(shape, effect_xml):
    sp_pr = shape._element.spPr
    for old in sp_pr.findall(qn('a:effectLst')):
        sp_pr.remove(old)
    sp_pr.append(_el(f'<a:effectLst>{effect_xml}</a:effectLst>'))
```

## Glass card

A rounded rectangle with a vertical alpha gradient, a thin white rim, a soft shadow and a separate sheen shape across the top fifth.

```python
from pptx.util import Emu
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

def glass_card(slide, x, y, w, h, top='FFFFFF', bottom='FFFFFF', a_top=82000, a_bottom=50000, shadow='1B2A5E'):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    card.adjustments[0] = 0.09
    set_fill(card, '<a:gradFill rotWithShape="1"><a:gsLst>' + stop(0, top, a_top) + stop(100000, bottom, a_bottom)
             + '</a:gsLst><a:lin ang="5400000" scaled="0"/></a:gradFill>')
    card.line.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    card.line.width = Emu(15875)
    set_effect(card, f'<a:outerShdw blurRad="190500" dist="38100" dir="5400000" algn="t" rotWithShape="0">'
                     f'<a:srgbClr val="{shadow}"><a:alpha val="16000"/></a:srgbClr></a:outerShdw>')
    sheen = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x + int(w * 0.04), y + int(h * 0.012),
                                   int(w * 0.92), min(int(h * 0.22), 365760))
    sheen.adjustments[0] = 0.5
    set_fill(sheen, '<a:gradFill rotWithShape="1"><a:gsLst>' + stop(0, 'FFFFFF', 55000) + stop(100000, 'FFFFFF', 0)
             + '</a:gsLst><a:lin ang="5400000" scaled="0"/></a:gradFill>')
    sheen.line.fill.background()
    return card
```

On dark themes use the theme `glass.tint` for both colours, alpha 78000 at the top and 62000 at the bottom, the rim at 38 percent white, a stronger shadow (alpha 45000) and a quieter sheen (alpha 12000).

## Sphere

A circle with a path gradient (light tint, colour, deep shade) offset up and left, plus a white highlight ellipse.

```python
def sphere(slide, cx, cy, d, light, color, deep, shadow='1B2A5E'):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, cx - d // 2, cy - d // 2, d, d)
    set_fill(s, '<a:gradFill rotWithShape="1"><a:gsLst>' + stop(0, light) + stop(45000, color) + stop(100000, deep)
             + '</a:gsLst><a:path path="circle"><a:fillToRect l="30000" t="22000" r="70000" b="78000"/></a:path></a:gradFill>')
    s.line.fill.background()
    set_effect(s, f'<a:outerShdw blurRad="{int(d * 0.18)}" dist="{int(d * 0.06)}" dir="5400000" algn="t" rotWithShape="0">'
                  f'<a:srgbClr val="{shadow}"><a:alpha val="22000"/></a:srgbClr></a:outerShdw>')
    hw, hh = int(d * 0.52), int(d * 0.26)
    hl = slide.shapes.add_shape(MSO_SHAPE.OVAL, cx - hw // 2, cy - int(d * 0.43), hw, hh)
    set_fill(hl, '<a:gradFill rotWithShape="1"><a:gsLst>' + stop(0, 'FFFFFF', 75000) + stop(100000, 'FFFFFF', 0)
             + '</a:gsLst><a:lin ang="5400000" scaled="0"/></a:gradFill>')
    hl.line.fill.background()
    return s
```

Use a light tint about 78 percent toward white and a deep shade about 55 percent toward black of the theme accent. Draw icons on spheres as small white native shapes, never as clip art.

## Glow, featured card and connectors

```python
def glow(shape, color, radius=38100, alpha=35000):
    set_effect(shape, f'<a:glow rad="{radius}"><a:srgbClr val="{color}"><a:alpha val="{alpha}"/></a:srgbClr></a:glow>')
```

- Featured card: tint the card toward the primary accent (5 percent at the top, 16 percent at the bottom), set its outline to a gradient line from the primary accent through white to the second accent, and place a slightly larger rounded rectangle behind it with a soft glow in the primary accent.
- Connectors between spheres: straight connectors in the accent colour, 1.25 pt, with a soft glow; arrows with a triangle tail end where direction matters.
- Chevron orb between cards: a small sphere with a white chevron shape on it.

## Background glow picture

Render one picture per slide at 2667 x 1500 px from the theme `field.glows` (glass-design art recipe, field and grain only, no panels and no text) and insert it as the first shape at full slide size. Vary the glow positions slightly from slide to slide and keep them quieter behind dense content.
