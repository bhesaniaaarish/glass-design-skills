# Contributing to Opaline

Thank you for helping make AI output look better. Good first contributions:

- **A new theme.** Copy an entry in `skills/glass-design/glass-family/themes.json`, give it a new `id`, palette and mood, then run the checks below.
- **A new surface or deck layout.** Surfaces live in `skills/glass-design/glass-family/engine/surfaces.js`; deck layouts in `skills/glass-deck/engine/pptx_glass.py`.
- **A bug report or a sample that renders badly.** Open an issue with the prompt, the theme and a screenshot.
- **Show and tell.** Share something you made; the best ones can join the README gallery.

## Set up
```
git clone https://github.com/bhesaniaaarish/glass-design-skills && cd glass-design-skills
./install.sh && source ~/.claude/skills/skills.env
./tools/smoke_test.sh
```

## Before you open a pull request
- `./tools/smoke_test.sh` and `python3 tools/check_skills.py` pass.
- New or changed themes pass the contrast audit: `node skills/glass-design/glass-family/engine/gf.js audit --theme <id>`.
- Generated art only: no stock photos, logos, trademarks or anyone's personal or organisation data in shipped files.
- Decks and documents stay editable: text and shapes, not pictures of text.
- One topic per pull request, with a before and after image for visual changes.

## Licence
By contributing you agree that your work is released under the MIT licence of this repository.
