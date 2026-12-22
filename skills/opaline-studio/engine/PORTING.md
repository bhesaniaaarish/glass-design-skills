# Port or rewrite the engine

For an agent that must carry this design into another language or another system.

## What it needs today

Python 3.10 or later and three compiled packages (numpy, Pillow, lxml). All other packages are in `wheels/`, unchanged from PyPI, with their checksums. PDF and PNG are drawn by an installed Chrome, Edge or Chromium. PowerPoint, Word, Excel, web and draw.io files need no other program. LibreOffice is never needed.

## The path of a page

content.json, `content.py` (read and check), `light.py` (one look: a palette and a direction of light), a page function (`P_name` in `deck.py` and its neighbours), PowerPoint shapes, `scene.py` (the slide as plain shapes), then each other format.

Port in this order. Each step gives something that can be compared with the original.

1. **Look.** `light.py` and `color.py`: colour words or a seed to a palette in OKLCH, then to the theme colours of the file. Compare the hex codes for ten seeds.
2. **Glass.** `kit.py`: `pane`, `skin`, `glass`, `slab`, `groove`, `lens`. Each is a stack of ordinary shapes with gradients and shadows. Copy the stops exactly; the depth is in the order: far shadow, near shadow, tint, light from above, rim, edge.
3. **Words.** `tw`, `fit`, `most` measure type from the font files in `fonts/`. Without real widths, words leave their boxes.
4. **Pages.** Each `P_` function is independent. Start with `cards`, `sequence`, `graph` and `board`.
5. **The reader.** `scene.py` turns a slide into shapes with a place, path, fill, line, shadow and words. With it, every other format is a printer of one list.
6. **Formats.** `web.py` prints SVG and HTML, `paper.py` prints that to PDF, `drawio.py` prints cells, `word.py` prints drawing groups, `sheet.py` prints tables, formulas and live charts.
7. **Things and outlines.** `forms.py` turns outlines, SVG paths, icons and CAD files into native shapes; `solids.py` draws the named things and the solids, `turned.py` whatever a lathe can make. Both look through one `View`: x runs down to the right, y down to the left, z up. That is left-handed, so files from a CAD tool and exports swap x and y.
8. **3D files and the rest.** `space3d.py` keeps every body while the slide is drawn, then writes STL, OBJ and GLB. `more.py` writes SVG, Markdown, JPG and GIF.

## Rules that must survive

- Every word, box, line and chart stays editable. Only the background is a picture.
- Colours are theme colours, so the user can change a deck's look with one click in PowerPoint.
- Lines are joined to their boxes with real connectors.
- Contrast is 4.5 to 1 or better for words, 3 to 1 for type of 24 points and more.
- Fine lines are drawn on the first and last page only, unless `lines` says otherwise. Nothing runs over content.
- One highlight on a page. Ordinary parts are clear glass with a dark rim, the main part is deep, decisions are teal, good ends are green.
- The same content and seed always give the same file.

## Compare

```
python opaline.py build ../examples/orders.json --to png --out before
python opaline.py check deck.pptx
```

Build all files in `examples/` with the old and the new engine and lay the pictures side by side.
