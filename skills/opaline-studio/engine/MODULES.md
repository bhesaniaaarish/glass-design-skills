# Build with the parts

The engine is a set of small files. An agent can use the finished pages, combine parts on a free page, add a new part, or add a whole new page. Everything drawn this way reaches all the formats, because Word, Excel, the web page, draw.io, PDF and PNG are read back from the slide.

## Three ways in

1. **Combine.** `combo` places any parts on a grid (`PAGES.md`, The free page). No code.
2. **Add a page.** One Python file in `pages/`, or in the folder that `OPALINE_PAGES` names. The file name is the page name.
3. **Add a part.** One function in `PARTS` in `combo.py`. It then works on every free page.

## A new page

```python
# pages/shelf.py            {"page": "shelf", "title": "...", "items": [["Basil", 12], ["Mint", 7]]}
from kit import *
from deck import head

def check(d, say):                      # optional: say what is missing, in plain words
    d.get('items') or say('shelf needs "items"')

def draw(s, d, k):                      # s slide, d this page's content, k its number
    head(s, d, k)                       # title and lead
    n = len(d['items']); w = (12.09 - .16 * (n - 1)) / n
    for i, (name, v) in enumerate(d['items']):
        x = .62 + i * (w + .16); pane(s, name, x, 1.6, w, 5.2, .2)
        s.text(name + ' value', x + .3, 2.0, w - .6, 1.2, [para(big(str(v), 60, 'ink'))])
        s.text(name + ' name', x + .3, 3.2, w - .6, .5, [para(run(name, 18, 'ink', True))])

def upright(s, d):                      # optional: the same page for an upright Word page, drawn at real size
    for i, (name, v) in enumerate(d['items']):              # 6.67 inches wide from x .62, down from y 1.60, at most 7.6 high
        y = 1.6 + i * 1.2; pane(s, name, .62, y, 6.67, 1.05, .2)
        s.text(name + ' value', .9, y, 1.6, 1.05, [para(big(str(v), 40, 'ink'))], 'ctr')
        s.text(name + ' name', 2.6, y, 4.4, 1.05, [para(run(name, 16, 'ink', True))], 'ctr')
```

A slide is 13.333 by 7.5 inches. Content sits between x .62 and 12.71, y 1.60 and 6.82. A Word page stands upright: without `upright` the wide drawing is made narrower to fit it. A working copy is in `examples/pages/`.

## The parts in `kit.py`

| Call | Draws |
|---|---|
| `pane(s, name, x, y, w, h, r)` | A sheet of glass with near and far shadow |
| `card(s, text, x, y, w, h, kind, sub, icon, no, meta, foot)` | A glass box with an icon, a detail and a fact at its foot |
| `tile(s, text, x, y, w, h, kind, sub, icon)` | A low glass box. Kinds: task, primary, hot, decision, end, ghost |
| `slab(s, name, x, y, w, h, colour)` and `groove(...)` | A glass bar and the track it runs in |
| `lens(s, name, x, y, size, icon)` | An icon in a round lens |
| `disc(s, name, cx, cy, text, size)` | A numbered disc |
| `chart(s, name, kind, x, y, w, h, cats, series)` | A live chart |
| `wire(s, name, a, b, (side, side))` | A line that stays joined when the boxes move. Sides: 0 top, 1 left, 2 bottom, 3 right |
| `rule(s, name, x1, y1, x2, y2)` | A hairline |
| `s.text(name, x, y, w, h, [para(run(words, size, colour, bold))])` | Words. `big()` gives large thin type, `rich()` reads `**bold**` |
| `fit(words, size, width, least)` | The largest size at which the words fit on one line |

Colours are names, never codes, so any look and both modes work: `ink`, `soft`, `paper`, `a1` (deep), `a2` (second), `a3` or `hi` (the one highlight), `a5`, `mute` (good). Words drawn straight on the background go inside `with lift():`.

## Any shape: `forms.py`

| Call | Draws |
|---|---|
| `free(s, name, outline, fill, line, effect)` | One native shape from any outline in page inches |
| `parse(path)` | An SVG path as an outline. Every command is read |
| `into(outline, x, y, w, h)` | The outline fitted to a place |
| `shape(s, q, x, y, w, h, name)`, `scene(...)`, `mesh(...)`, `svg(...)` | The parts of the same name |
| `solids.block(s, name, V, points, z0, z1, tone)` | Any convex outline as a glass solid: walls, depth, cut edge, top |
| `solids.Face(s, V, side, x, y, z, w, d, h)` | A side of a solid to draw on: `rect`, `line`, `draw`, and `rack`, `panes`, `mark` for ready detail |
| `solids.ground(...)`, `solids.tag(...)`, `facets(...)` | Shadows on the floor, a name tag, a mesh |

A new outline is one line in `OUTLINES`. A new thing is one function in `THINGS` in `solids.py`.

## Which file does what

| File | Job |
|---|---|
| `opaline.py` | The command: `build`, `looks`, `pages`, `check` |
| `content.py` | Reads the content file and explains what is wrong with it |
| `light.py`, `color.py`, `looks.py`, `texture.py`, `pixels.py` | Colours from words, a hex code or a seed; the soft background; the line textures |
| `base.py`, `kit.py` | Slide XML; the glass parts |
| `forms.py`, `solids.py` | Any outline, SVG drawings and mesh files; things in depth |
| `deck.py`, `extra.py`, `journey.py`, `combo.py` | The pages |
| `scene.py` | Reads a finished slide back as plain shapes |
| `word.py`, `sheet.py`, `web.py`, `drawio.py`, `paper.py` | The other formats, drawn from `scene.py` |
| `check.py` | Finds words that leave their box, low contrast and overlaps |
| `boot.py`, `wheels/` | The official, unchanged packages with their checksums, unpacked once. numpy, Pillow and lxml are built for each system: put their wheels in the same folder and nothing is ever fetched. A saved skill leaves `wheels/` out and fetches what is missing once |

## Settings

| Variable | Use |
|---|---|
| `OPALINE_PAGES` | A folder with your own pages |
| `OPALINE_BRANDS` | A folder with brand packs |
| `OPALINE_BROWSER` | The Chrome, Edge or Chromium that draws PDF and PNG, when it is not found by itself |
| `OPALINE_CACHE`, `OPALINE_OFFLINE` | Where fetched packages are kept; `1` never fetches |
| `OPALINE_SOFFICE`, `OPALINE_PDF=office` | Use LibreOffice for the PDF. Not needed |
