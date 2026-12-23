# Content file

One JSON file holds the content. Every format is drawn from it.

```json
{"title": "Same-day order platform", "author": "Your name", "look": "deep teal",
 "slides": [{"page": "cover", "title": "Ordered in\n**1.8 seconds**", "lead": "One sentence.", "...": "..."}]}
```

Every page has `title` (put `**` round the finding, not the topic), `lead` (one or two short sentences) and `note` (source or basis). `examples/orders.json` holds a working sample of every kind.

| Page | Use it for | What it needs |
|---|---|---|
| `cover` | First page: logo, title and document details only | `control` [[label, value]] with author, status, version and date. No summary is drawn. Set `summary` true on the page to add a lead and a card of figures (`card`, `key`, `points` [[value, name, detail, [before, now], "hot"?]]) |
| `control` | Document control. Added after the cover for a brand, or when `history`, `reviewers` or `summary` is given | Nothing. It reads the fields at the top of the file |
| `contents` | Clickable contents. Added with `control` when there are ten pages or more | Nothing. Set `"contents": false` at the top of the file to leave it out |
| `section` | Opens a part of a long file. Later pages are listed under it, and Word numbers them 1.1, 1.2 | `title`, `lead` |
| `cards` | Where things stand, or two to four points, in large type | `items` (name, text, `state` one word such as Live, `tone` good, watch, info or none, `facts` [[label, value]]). `route` [from, to] draws a small line from one party to the next, broken when the tone is watch (`joined`: false shows the parties with no line). `icon` when the picked one is wrong. Four items without a state are set two by two |
| `batch` | One batch goes in, the middle sorts it, each group leaves its own way | `count`, `name`, `note_in`, `unit`, `through` (name, does [short lines]), `groups` (name, n, out, how, tone). The groups must add up to `count`. `line_for` sets how many one line stands for; `merge` joins a group's lines into one end |
| `versus` | Two options with the same questions, answers in large type | `sides` (name, note, tone, `state` such as "Subject to approval"), `rows` [[question, left, right]], `hot` [rows] |
| `moment` | One big number and what makes it up | `value`, `unit`, `tick`, `rows` with `parts` [[name, number]], `focus`, `saved` |
| `arch` | Architecture: zones, sites, a hub and its neighbours | `tree` of rows, columns and zones; `links`; `key` (see below) |
| `stack` | Layers of a platform | `tiers` with `items`, `across`, `facts`, `links` |
| `sequence` | Who says what to whom, and how long it takes | `actors`, `phases` [[name, first, last]], `messages` [[from, to, text, detail, time, "reply"?, icon?]], `focus`, `unit` (ms, s, min, h). Leave the times out and the time column goes away. Up to four actors and seven messages without times are set in large type; split a longer flow into two pages |
| `lanes` | A process across teams | `lanes`, `cols`, `phases`, `nodes` (lane, col, text, sub, meta, kind), `links` |
| `graph` | Decisions, states, any flow | `nodes` (id, text, sub, icon, kind, foot, split, spine), `edges` [[a, b, label, "main" or "hot", note]], `strip` |
| `model` | Tables and how they join | `tables` with `fields`, `links` |
| `board` | Key figures and trends | `figures` (value, label, delta, spark), `main`, `bars`, `ring` |
| `trend` | One line that matters | `cats`, `now`, `last`, `mark`, `mark_text`, `lo`, `hi`, `step`, `unit` |
| `bridge` | What moved a number | `steps` [[name, value, "total" or "step", note]], `focus`, `hi`, `step`, `unit` |
| `flowmap` | Where a quantity goes | `cols` with `nodes`, `flows` [[from, to, amount]], `hot` |
| `heat` | When things happen | `rows`, `values`, `peaks`, `band`, `band_text`, `scale` |
| `funnel` | Where people leave | `steps` [[name, count, note]], `focus`, `call` |
| `matrix` | Options side by side | `cols` [[name, note]], `rows` (name, how, pick, cells) |
| `plan` | Time | `start` (first day), `periods`, `rows` with `bars` [[from, to, name, "crit"?]] and `gates`, `needs`, `critical` |
| `risk` | What could go wrong | `risks` (name, do, owner, when, p 0 to 4, i 0 to 4, to) |
| `table` | Facts to look up | `cols` [[name, width, "r"?, "big"?]], `rows`, `focus`, `icons` (one for each row) |
| `kinds` | Up to twelve small charts or drawings | `items` with `kind`: column, stacked, bar, line, area, doughnut, radar, scatter, bubble, gauge, sketch, graph |
| `phones` | Phone screens in order | `phones` (name, sub, `screen`, `tap`, `feel`), `focus`. See `examples/orders.json` |
| `journey` | What a person does, sees and feels | `stages`, `rows` (name, kind text, touch, feel or fix, `cells` or `values`), `person`, `focus` |
| `combo` | Any page that has no name yet: parts anywhere on a grid, joined by lines | `grid` [12, 6], `parts`, `links` (see The free page) |
| `text` | Ordinary writing. Word and web only. Put field and API names between backticks | `blocks`: h2, h3, text, list, steps, table, code (`title`, `lang`; always light words on a near-black card), note, quote, status (`tone` good, watch, stop, info or none), image (`path`, `caption`) |
| `end` | What you want decided | `items` (do, why, who, when, icon) |

## Top of the file

`title`, `author`, `look`, `brand` (a folder in `brands/`; `opaline` is there as an example, leave it out for no logo), `cover` (plain or card), `front` (false leaves out the document control page that a brand adds), `lines` (cover, none or faint: where the fine background lines are drawn; the cover and the last page when left out), `fonts` (sans or serif), `paper` (Word pages: portrait, mixed or landscape; portrait when left out), `texture` (silk, weave, flute, rings, panes, tides, dots, contour, rosette, rays, arcs or plain; silk when left out), `slides`, and for document control `history` [[version, date, author, change]], `reviewers` [{name, role, date}] and `summary`. `compare` names what figures are compared with. On a figure, `better` is up, down or empty, and decides which change is green. `now_name`, `last_name`, `each`, `unit` and `who` name the lines, periods and people of a chart in your own words.

## Architecture

A `tree` is a nest. `{"dir": "row", "gap": 0.5, "kids": [...]}` splits the space by each child's `w`. A leaf is a zone:

```json
{"name": "Services", "note": "private", "icon": "gear", "cols": 2, "rows": 2, "w": 3.5,
 "nodes": [{"id": "p", "text": "Orders", "sub": "Decides and routes", "icon": "receipt",
            "meta": "60 ms", "kind": "primary", "c": 0, "r": 1}]}
```

- Node `foot` [fact, small word] is the one fact at the foot of the box, such as ["Order number", "reads"]. `level` takes the `id` of another node and puts this one on the same height, so the line between them is straight.
- Zone `kind`: none (inside), `outside` (a dashed boundary), `safe` (a closed zone). No `name` gives a bare area.
- Node `kind`: task, primary, hot (the one highlight), start, end, decision, ghost. `under` centres a node below another one.
- Link: `a`, `b`, `side` [from, to] with 0 top, 1 left, 2 bottom, 3 right; `flow` main, hot, event or none; `text`, `sub`; `bend` 0 to 100; `at` [x, y] in inches from the middle of the side to move a label.
- `key`: `lines` [[name, flow]] and `facts` [[value, words]].

Put parts that talk to each other in the same row or column. Then most lines are straight.

## The free page

```json
{"page": "combo", "title": "One roof feeds **240 homes**", "grid": [12, 6], "parts": [
  {"at": [0, 0, 3, 2], "kind": "number", "name": "Homes each week", "value": "240", "sub": "Up from 60"},
  {"at": [3, 0, 5, 4], "kind": "chart", "name": "Harvest", "draw": "column", "cats": ["May", "Jun"], "series": [["Tonnes", [4, 9]]]},
  {"at": [0, 4, 3, 2], "kind": "box", "id": "tank", "text": "Rain tank", "sub": "12,000 litres"},
  {"at": [4, 4, 3, 2], "kind": "box", "id": "room", "text": "Mixing room", "tone": "main"}],
 "links": [{"a": "tank", "b": "room", "flow": "main"}]}
```

`at` is [column, row, columns wide, rows high]. Fractions are fine.

| Part | Draws | Needs |
|---|---|---|
| `box` | One glass box | `text`, `sub`, `icon`, `tone`, `foot` [fact, small word] |
| `words` | Words straight on the page | `name`, `text` |
| `number` | One large figure | `value`, `sub` |
| `items` | Rows with an icon | `items` [[name, value, icon]] |
| `bars` | Bars to one scale | `items` [[name, number, tone]], `unit` |
| `chart` | A live chart | `draw` (column, stacked, bar, line, area, doughnut, radar, scatter, bubble), `cats`, `series` [[name, [numbers]]] |
| `sketch` | A small drawing | `draw` (gauge, tree, mind, venn, cycle, time, quad, lanes, seq) and its fields as in `examples/gallery.json` |
| `steps` | Numbered steps, down or across | `items` [[name, detail]], `focus` |
| `phone` | A phone screen | `screen` |
| `image` | Your own picture. A JPG gets a white edge and a shadow, like a print (`frame` true or false) | `path`, `alt` |
| `shape` | Any outline in glass | one of `draw` (a name), `icon`, `points` [[x, y]] or `path` (an SVG path); `text`, `sub`, `tone` |
| `scene` | Solids on one floor | `items` (see Shapes and solids), `links` |
| `mesh` | An `.obj` or `.stl` file from a CAD or modelling tool | `file`, `turn`, `up` (z or y), `tone` |
| `code` | A code sample: light words on a near-black card, in every look, with colours for names, texts and numbers | `text`; `title`, `lang` |
| `svg` | A whole SVG drawing, turned into real shapes and words | `path` (a file) or `code` |

`tone` is clear, main, highlight, decision, good or quiet. Use one highlight on a page.

### Shapes and solids

Use these when the shape itself means something: a gear for a machine, a floor plan, a part you designed. Never as decoration.

`draw` for a `shape`: rectangle, rounded, circle, ellipse, triangle, diamond, polygon (`sides`), pentagon, hexagon, octagon, star (`rays`, `inner`), burst, gear (`teeth`), ring, pie and arc (`from`, `to` in degrees), half, arrow, arrow_left, arrow_up, arrow_down, arrow_both, chevron, step, parallelogram, trapezoid, funnel, house, cross, hourglass, bolt, wedge, stairs, drop, heart, cloud, leaf, moon, shield, document, page, speech, tag, ticket, ribbon, banner, wave, pin, flag, can, bracket, puzzle. For anything else, write the SVG path.

```json
{"at": [0, 0, 8, 6], "kind": "scene", "items": [
  {"solid": "tray", "size": [7, 5, 0.2], "id": "floor"},
  {"solid": "laptop", "on": "floor", "at": [-2.4, 1.3, 0], "size": [1.6, 2.2, 1.4], "text": "Shop"},
  {"solid": "server", "on": "floor", "at": [-0.3, -0.9, 0], "size": [1.5, 1.5, 1.9], "tone": "main", "text": "Engine"},
  {"solid": "parcel", "on": "floor", "at": [2, -0.9, 0], "size": [1.4, 1.4, 1], "tone": "highlight", "text": "Parcel"}],
 "links": [{"a": "Shop", "b": "Engine"}, {"a": "Engine", "b": "Parcel", "flow": "hot"}]}
```

- Things with their own detail: laptop, phone, server (`count` of blades), database (`count` of discs), building (`rows`), shop, bank, truck (`icon` on its side), terminal (card reader), bankcard, parcel, papers (`count` of sheets), coin (`count` in a pile), cloud, tray (a floor for the others). Fine detail drops away by itself when a thing is drawn small. Plain solids: box, plate, cylinder, tube (an open vessel, `fill` 0 to 1, `of` a tone), cone (`top` 0 to 1 cuts it), sphere, pyramid, prism (`sides`), ring, ramp, steps (`count`). Turned parts: `turned` (see below). Your own: outline (with `draw`, `icon`, `points` or `path`: any outline pushed up) and mesh (with `file`).
- Prefer a thing to a plain solid. `icon` cuts an icon into the top of a box, plate, cylinder, coin or server.
- `at` is [right, left, up] on the floor and `size` is [right, left, high], in any unit; the scene is fitted to its place. `"on": "floor"` stands a solid on another one, in its middle, moved by `at`. `"lay": "row"` puts them side by side across the page, in the order given, `gap` apart.
- `stage` is what they stand on: `plinths` (a low glass disc each, used for rows when left out), `floor` (one long glass stage), `street` (paving, with a road under a truck) or `plain`. A free layout stays plain, and a `tray` needs no stage.
- `text` and `sub` name a solid: on a small tag above it when it stands on a tray, below it otherwise. `"tags": true` gives tags everywhere.
- Every face is a native shape in the colours of the deck. A mesh with thousands of faces becomes one sharp picture.

### Turned parts

`turned` draws whatever a lathe can make, with the light of metal: shafts, flanges, housings, wheels, buoys, masts. Give the outline once, `[place along the axis, radius]`, from the far end to the end that faces the reader.

```json
{"solid": "turned", "id": "Housing", "axis": "x", "at": [0, 0, 0], "bore": 0.76,
 "profile": [[0, 1.42], [0.14, 1.42], [0.14, 1.0], [1.8, 1.0], [1.8, 1.3], [2, 1.3]],
 "around": [{"kind": "holes", "n": 6, "at": 1.15, "r": 0.05}]}
```

- `axis` is x (down to the right), y (down to the left) or z (upright). `at` is the middle of the far end. One unit of the outline is one unit of the scene, so parts of one machine fit each other; `size` scales a part instead.
- `bore` makes it hollow, `nose` rounds the front.
- `around` puts things round the axis: `bolts` (behind the part), `studs`, `nuts` and `holes` (in front) with `n`, `at` (distance from the axis), `r` and `long`; `spokes` with `at` and `to`; `hub`; `blades` with `at`, `to`, `wide`, `root` and `tip` (angles). `from` is the place along the axis.
- For an exploded view, put the parts one after another along the axis with gaps, number them with `text` and `"tags": true`, and list the numbers in a `steps` part. `examples/opaline.json` shows a turbine, `examples/shapes.json` a motor.

New kinds of part and new kinds of page: see `MODULES.md`.

## Icons

Names come from `icons.json`: user, users, bank, storefront, device-mobile, qr-code, receipt, database, share-network, shield-check, lock-simple, gear, code, git-branch, clock, target, compass, lightning, chart-line-up, file-text, buildings, chat-circle, eye and others.

## A look for one page

`"look": "light sage"` on a page gives that page its own colours, light or dark, while the deck keeps its own. PowerPoint gets one slide master for each look, so everything stays native. Use it for a change of scene, not for every page. Word and Excel keep the look of the deck.

## Word pages: upright unless asked

Every Word page is portrait. A drawing made for a wide slide is laid out again for the page: flows run down, cards stand one above the other, and the words keep a size that prints well. Nothing is shrunk to fit.

| Choice | How | What you get |
|---|---|---|
| `portrait` | the default | Every page upright |
| `mixed` | `--paper mixed` or `"paper": "mixed"` in the file | Wide drawings lie across, writing and tables stay upright |
| `landscape` | `--paper landscape` or `"paper": "landscape"` in the file | All content pages lie across; the cover stays upright |
| one page | `"paper": "landscape"` or `"portrait"` on that page | That page alone, whatever the file says |

Choose anything but portrait only when the person asks for it. `"docx": {...}` on a page holds what that page says differently in Word: any of its fields, such as `{"lead": "Read the bold line from top to bottom."}` where the slide reads from left to right, or other `parts` for a free page. A gallery with more than eight samples takes two drawings.

## Formats

| `--to` | What comes out | Good to know |
|---|---|---|
| `pptx` | A deck of native shapes, charts and notes | The master of all page formats |
| `docx`, `xlsx` | A document with heading styles; a workbook with formulas | Built from the content, not from pictures of the slides |
| `html` | One page that works offline, with an Edit button | |
| `drawio` | A tab for each page | Lines are joined to boxes |
| `pdf`, `png`, `jpg`, `gif` | Pages to read and pictures to post; the GIF turns the pages | Drawn by the browser |
| `svg` | One drawing for each page | Text stays text |
| `md` | Headings, lists and tables; flows as Mermaid | For a repository or a wiki |
| `stl`, `obj`, `glb` | One file for each scene or 3D thing | STL has closed bodies, 20 mm for each unit; OBJ and GLB carry the colours. A deck without 3D things gives none |

`all` builds every format.
