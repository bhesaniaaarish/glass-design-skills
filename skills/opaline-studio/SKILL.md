---
name: opaline-studio
description: "Studio-grade glass design from one content file: editable PowerPoint, PDF, Word, Excel, web page, draw.io and PNG with matching architecture, sequence, swimlane, flow and data diagrams and live charts. Any colour family, dark or light, from the content, colour words, a hex code or a seed. Use for any deck, report, workbook, dashboard page or diagram that must look designed and stay editable by hand."
---

# Opaline Studio

One JSON file holds the content. The engine draws it natively in each format, so the deck, the report, the workbook, the web page and the diagram match. Only the blurred light behind the content is a picture. Text, boxes, lines, tables and charts can all be changed by hand.

## Order of work

1. **Direction.** Take the taste director's part (`agents/taste-director.md`). Settle in one line each: who reads it, what each page must leave behind, the colour family, the one highlight per page. With subagents available and asked for, run it as one.
2. **Content.** Write the JSON. `engine/PAGES.md` lists every kind of page and its fields; `examples/` holds a working sample of each, with the finished files in `examples/ready/`. Titles state a finding, with `**` round the part that matters. Numbers used on two pages must agree. Say in `note` where figures come from; mark invented ones as sample figures.
3. **Look.** See below. When the user is present and has not chosen, run `looks` and let them pick.
4. **Build.** One command for every format.
5. **Check.** The build runs the checker and prints what to look at. Fix the content or the layout, not the checker. Then open every page as a picture at full size.
6. **Final check.** Offer the designer and the narrator, or run them if the user wants it every time. See below.

**Show the subject itself.** When the work is about something that can be drawn, draw it: a system as things on one glass plate (`scene`), a machine part turned from its outline (`turned`, with bolts, blades and holes), an exploded view with numbered parts, a drawing with sizes, a part from a CAD file. Then carry the same subject through the flow, the screens, the figures and the plan. `examples/opaline.json` does this with one invented subject. A page may have a `look` of its own for a change of scene. Never add such a drawing as decoration.

## Final check by a designer and a narrator

Recommended after every deliverable, in every format. Two fresh pairs of eyes look at the finished file, and it goes out as final only when both say PASS.

- **Studio designer** (`agents/studio-designer.md`): layout, depth, contrast, type, icons, anything that touches or crosses.
- **Narrator** (`agents/narrator.md`): the story, the order, the words, and every figure against the source.
- **File tester** (`agents/file-tester.md`), before files go to other people or when several formats are delivered: opens every file, changes it by hand and reports what breaks.
- **Principal designer** (`agents/principal-designer.md`), only when the user asks for it, or for the highest bar: a UI and UX designer with a lifetime of work looks last, after both have passed, at whether it is the right design at all. Mention it once as an option when the piece is important, such as a launch, a board or a public page.

**How many.** Two reviewers at most for a deliverable: the designer and the narrator, one round, and a second look only at the pages that changed. Swap one of them for the file tester or the principal designer when that fits the work better. The full panel is for changing this skill itself, not for a deliverable.

**Ask or run by itself.** Ask first, with one short question: "Shall a designer and a narrator check this before it is final? (Yes, always, or no)". 

- *Yes*: check this one. *Always*: check this and every later deliverable without asking again. *No*: hand it over as it is, after your own look at every page.
- Run it by itself, without asking, when the user has said always, when nobody is there to answer, or when the work is long or important: many pages, a launch, a board, a public page. Say in one line that it was done.
- A small correction to a piece that already passed needs only a look at the changed page.

**Lessons.** `engine/LESSONS.md` lists the mistakes already made with this skill and the rule that prevents each. Read it before drawing, and give it to every reviewer with the work. When a reviewer or the user finds a new kind of mistake, tell the user the rule it teaches and offer to add it to the skill.

**How.** Build, run the checker, and make a picture of every page. Give each reviewer the pictures, the content file and the source material, not your own opinion of them. With subagents, run both at the same time. Without them, take one part, write its answer, then take the other. Fix what must change, build again, and send back only the changed pages. If they do not agree after that, show the user the open point and both views. Tell the user the result in one line, with the scores, and never say it passed when it did not.

## Commands

```
cd engine
python3 opaline.py build content.json --to all --out out
python3 opaline.py build content.json --to pptx,drawio --look "deep teal" --out out
python3 opaline.py build content.json --to pdf --light --texture flute --lines faint --out out
python3 opaline.py looks --out looks          # two sheets, 24 dark and 24 light
python3 opaline.py check out/Deck.pptx        # lines through words or boxes, overflow, numbering, loose lines
python3 opaline.py pages                      # the page reference
```

Formats: `pptx`, `pdf`, `docx`, `xlsx`, `html`, `drawio`, `svg`, `md`, `png`, `jpg`, `gif`, for scenes with 3D things also `stl`, `obj`, `glb`, or `all`. Needs Python 3.10 or later on Windows, macOS or Linux. The Python packages it needs are used if they are installed and fetched once if not; the repository and the offline zip carry them. `pdf` and `png` are drawn by an installed Chrome, Edge or Chromium. No office program is needed.

Other AI apps and models: `connect/README.md`. New parts and pages: `engine/MODULES.md`. Another language or system: `engine/PORTING.md`.

## Looks

- No choice given: the subject itself makes the seed, so each topic gets its own light and keeps it on every rebuild.
- `--look` takes colour words ("sapphire", "charcoal and gold", "light sage"), a hex code ("#0B5FFF"), or both. `light` or `white` gives the light family; `rich` or `quiet` turns the light up or down. With a neutral first ("smoke and teal") the ground stays quiet and the second colour leads the content.
- `--seed anything` gives a new arrangement of the same colours. `--light` and `--dark` choose the family.
- `--texture` picks the fine lines: silk, weave, flute, rings, panes, tides, dots, contour, rosette, rays, arcs or plain. `--lines` says where: `cover` (first and last page, the default), `none`, or `faint` for a whisper on every page.
- `--paper` sets the Word pages: `portrait` (the default, every page upright), `mixed` (wide drawings lie across) or `landscape`. `"paper": "landscape"` on one page turns that page alone. Use anything but portrait only when the person asks.
- `--cover card` puts the title on a sheet of glass. `--fonts serif` sets titles in Georgia.
- `--brand name` reads `brands/name/brand.json` with the logo files beside it. Logos are placed as supplied, never redrawn.

## Which page for which question

| The reader asks | Page |
|---|---|
| Where do we stand? Which of the two? | `cards`, `versus` |
| How is a batch sorted and sent on? | `batch` |
| How is it built, where does it run, who does it talk to? | `arch`, `stack` |
| Who says what to whom, and how long does it take? | `sequence` |
| Who does what, in what order? | `lanes` |
| What happens if? | `graph` |
| How do the records join? | `model` |
| How are we doing? | `board`, `trend` |
| What moved the number? Where does it go? Where do we lose people? | `bridge`, `flowmap`, `funnel` |
| When? Which option? What could go wrong? | `heat`, `plan`, `matrix`, `risk` |
| What does the person see and feel? | `phones`, `journey` |
| What must be decided? | `end` |
| None of these fits | `combo`: any parts on a grid, joined by lines |

## Design rules

- The content leads. If the eye goes to the background first, use a quieter look.
- Ordinary parts are clear glass with a dark rim. Only the main part is deep. Decisions are teal.
- Two hues at most, one highlight on a page (`hot`), green only for a good end.
- Backgrounds are blurred light, with fine lines on the first and last page. Nothing runs over content. No scenery behind the words, no bubbles, jewels, stock pictures or loose shapes.
- One level of glass. Cards sit on a panel or on the light, never glass on glass on glass.
- Put parts that talk to each other in one row or column so most lines run straight. Labels stay clear of borders.
- Short labels: a name of one to three words and a detail of up to five.
- No line that says nothing. No page number or tool talking about itself.

## What each format gives

- **PowerPoint:** native shapes in named groups, glued lines that follow a moved box, live charts with data, theme colours. Frosted panels keep matching the light when moved.
- **Word:** heading styles, contents, captions, real tables, live charts, drawings as native shapes. Every page stands upright: a wide drawing is laid out again for the page, at a size that prints well. Landscape only when the user asks, with `--paper landscape`, `--paper mixed` (wide drawings lie across) or `"paper": "landscape"` on one page. `text` pages carry ordinary writing.
- **Excel:** an overview with formulas and linked charts, a sheet per page, checks and drop-downs, diagrams as native shapes.
- **Web:** one file, no outside requests, light and dark, keyboard friendly. Press Edit to change words and move boxes, then save a copy.
- **draw.io:** one tab per page with attached lines.
- **PDF and PNG:** drawn from the deck, with real text in the PDF.

## Limits to state when they matter

- Open the deck once in PowerPoint before an important meeting.
- The light titles use Calibri Light and the text Calibri. Without them the system picks the nearest font.
