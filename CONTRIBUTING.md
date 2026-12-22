# Contributing to Opaline

Thank you for helping make AI output look better. Good first contributions:

- **A new page, part or thing for Opaline 2.** A page or a part is one Python function: see `skills/opaline-studio/engine/MODULES.md`. A turned part is only an outline: see *Turned parts* in `PAGES.md`.
- **A lesson.** A mistake you found and the rule that prevents it, for `skills/opaline-studio/engine/LESSONS.md`.
- **A new theme for the first skills.** Copy an entry in `skills/glass-design/glass-family/themes.json`, give it a new `id`, palette and mood, then run the checks below.
- **A new surface or deck layout.** Surfaces live in `skills/glass-design/glass-family/engine/surfaces.js`; deck layouts in `skills/glass-deck/engine/pptx_glass.py`.
- **A bug report or a sample that renders badly.** Open an issue with the prompt, the theme and a screenshot.
- **Show and tell.** Share something you made; the best ones can join the README gallery.

## Set up
```
git clone https://github.com/bhesaniaaarish/opaline-design-harness && cd opaline-design-harness
./install.sh && source ~/.claude/skills/skills.env
./tools/smoke_test.sh
```

## Before you open a pull request
- `./tools/smoke_test.sh` and `python3 tools/check_skills.py` pass.
- New or changed themes pass the contrast audit: `node skills/glass-design/glass-family/engine/gf.js audit --theme <id>`.
- `python3 skills/opaline-studio/engine/opaline.py build skills/opaline-studio/examples/library.json --to pptx --out /tmp/o` ends without a line "to look at".
- Generated art only: no stock photos, logos, trademarks or anyone's personal or organisation data in shipped files.
- Decks and documents stay editable: text and shapes, not pictures of text.
- One topic per pull request, with a before and after image for visual changes.

## Licence
By contributing you agree that your work is released under the MIT licence of this repository.
