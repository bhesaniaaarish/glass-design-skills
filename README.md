<p align="center"><img src="docs/social-preview.jpg" alt="Opaline: glass design skills for AI agents" width="100%"></p>

<h1 align="center">Opaline</h1>
<p align="center"><b>Your AI agent, now with taste.</b><br>Seven open skills that turn Claude, or any agent that reads Markdown, into a glass-quality designer for decks, documents, posters and diagrams.</p>

<p align="center">
<a href="https://github.com/bhesaniaaarish/glass-design-skills/stargazers"><img src="https://img.shields.io/github/stars/bhesaniaaarish/glass-design-skills?style=for-the-badge&color=FFC94D&labelColor=1E1B4B" alt="GitHub stars"></a>
<img src="https://img.shields.io/badge/themes-16-67E8F9?style=for-the-badge&labelColor=1E1B4B" alt="16 themes">
<img src="https://img.shields.io/badge/skills-7-A78BFA?style=for-the-badge&labelColor=1E1B4B" alt="7 skills">
<a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-34D399?style=for-the-badge&labelColor=1E1B4B" alt="MIT licence"></a>
<br>
<img src="https://img.shields.io/badge/works%20with-Claude%20%7C%20Claude%20Code%20%7C%20Cursor%20%7C%20Codex-3B82F6?style=for-the-badge&labelColor=1E1B4B" alt="Works with Claude, Claude Code, Cursor and Codex">
<a href="https://www.linkedin.com/in/aarishbhesania"><img src="https://img.shields.io/badge/Follow-Aarish%20Bhesania-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="Follow Aarish Bhesania on LinkedIn"></a>
<br>
<a href="https://github.com/bhesaniaaarish/glass-design-skills/actions/workflows/smoke.yml"><img src="https://img.shields.io/github/actions/workflow/status/bhesaniaaarish/glass-design-skills/smoke.yml?branch=main&label=smoke%20test&style=flat-square" alt="Smoke test status"></a>
<img src="https://img.shields.io/badge/Claude%20Code-plugin-D97757?style=flat-square" alt="Claude Code plugin">
</p>

<p align="center"><img src="docs/roulette.gif" alt="Theme roulette: the same layout in all sixteen glass themes" width="420"><br><i>Same prompt, sixteen moods. Every frame was rendered by these skills.</i></p>

Created by **[Aarish Bhesania](https://www.linkedin.com/in/aarishbhesania)**, LinkedIn Top Voice 2024. No stock photos, no paid design tools, no screenshots of text: apart from the badges, every image on this page came out of the engines in this repository.

<p align="center"><b>If Opaline saves you an afternoon, a star helps other people find it.</b></p>

## Install in one line

**Claude Code** (as a plugin, Claude Code 2.1.275 or later):
```
/plugin install opaline --marketplace bhesaniaaarish/glass-design-skills
```
On any version, add the marketplace first:
```
/plugin marketplace add bhesaniaaarish/glass-design-skills
/plugin install opaline@opaline
```

**Claude apps** (claude.ai and desktop): download the `.skill` files from the [latest release](https://github.com/bhesaniaaarish/glass-design-skills/releases/latest), rename each to `.zip` if your browser asks for a ZIP, and upload it under Customize > Skills > + > Create skill > Upload a skill.

**Everything, with the rendering runtime** (Claude Code, Cursor, Codex or any agent):
```
git clone https://github.com/bhesaniaaarish/glass-design-skills && cd glass-design-skills && ./install.sh
```
Rendering uses Node 18+ and Python 3.10+; `install.sh` sets up the packages in `package.json` and `requirements.txt` and the bundled fonts.

## Why star it
- **Editable, not screenshots.** Decks are native PowerPoint shapes; documents are real Word files. Change a word, keep the look.
- **Taste on autopilot.** Describe the content and audience; the right glass theme is picked for you. Or ask for one, or roll a seeded random.
- **One look everywhere.** The deck, the report, the poster, the LinkedIn banner and the sequence diagram all match.
- **Gates before glory.** Contrast, layout and content checks run before anything ships.
- **Yours to brand.** Neutral out of the box; drop in a logo pack and every surface picks it up.

## What can it make?

### Decks you can still edit
Eleven layouts, light or dark. Only the soft glow is a picture; every card, sphere, icon, table and text box is a native shape.

![An eleven-slide product tour in Midnight Aurora and Pearl White](docs/deck-tour.jpg)

### Documents with a cover worth opening
White Glass Word kit: document control on page 1, live contents, flow figures, sequence diagrams and code cards.

![White Glass Word document pages](docs/documents.jpg)

### Posters for every mood
Hack weekends, galas, research days and demo days, each in its own theme.

![Six glass posters in six themes](docs/posters.jpg)

### Social posts, certificates, banners and video titles
Seventeen surfaces from A4 covers to 1920 x 1080 title cards.

![Glass surfaces: poster, certificate, social square, video title, portrait post and banner](docs/surfaces.jpg)

### Diagrams in the same glass
Sequence diagrams from one small JSON spec, for documents (light) or stage (dark).

![Glass sequence diagrams, light and dark](docs/diagrams.jpg)

### Sixteen themes, chosen by your content

![Sixteen glass themes](docs/themes.jpg)

## Try it in sixty seconds
Install (below), then just ask your agent:

```
Make a 10-slide launch deck for our new app in Midnight Aurora.
Turn these notes into a White Glass Word document with author and reviewers on the cover.
Design an A4 poster for our hack weekend: warm, fun, Saturday 9 am.
Draw the checkout flow as a glass sequence diagram.
Give me a LinkedIn banner and a matching video title card.
```

## FAQ
**Is it free?** Yes. MIT licence, no accounts, no API keys.

**Do I need Claude?** It is built for Claude and Claude Code. Any agent that reads Markdown instructions can follow the skills; see `AGENTS.md`.

**Will my files stay editable?** Yes. Decks are native PowerPoint shapes and text, documents are real Word files, and only the soft background glow is a picture.

**Can I use my own brand?** Yes. Add your logo files and a brand entry in `skills/glass-design/glass-family/brands/`, and every cover, deck and poster picks it up.

**Does it use stock photos or paid tools?** No. Every picture is generated by the engines here, on your machine.

## Contributing
Theme ideas, new surfaces and bug reports are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md) and the issue templates. Share what you make; the best pieces can join the gallery.

## Skills

| Skill | What it does |
|---|---|
| `glass-design` | Glass design system and router for every surface: 16 light and dark themes chosen by content, tone and purpose (or asked, or seeded random), modular brand packs, generated glass art for covers, posters, social posts, banners, certificates and video titles, glass sequence diagrams, workbook styling, CSS tokens, taste and contrast gates. |
| `glass-deck` | Native PowerPoint decks: only the soft glow is a picture; every card, sphere, icon, table and text box is an editable shape. 11 layouts, document control on the cover. |
| `glass-docs` | White Glass Word kit: glass cover with document control on page 1, live contents, chapter openers, figures, code cards, status boxes, back cover, any theme and brand. |
| `doc-studio` | Template catalogue and structure for decks, reports, whitepapers, approach, clarification, concept and confirmation notes, journeys, formal emails and trackers; prose standard without machine tells. |
| `tech-doc-author` | BRD, TSD and API specification authoring: execution loop, provenance, verification modes, an API spec review gate, a gold-standard API section, and `spec_forge.py`, which generates and gates every sample payload, Ack leg and field table from one spec JSON. |
| `ooxml-surgeon` | Surgical DOCX, PPTX and XLSX editing, redlines with native tracked changes, metadata sanitizing, packaging, and `doc_gate.py`, a pre-delivery content gate. |
| `research-studio` | Verified research: primary sources first, supersession checks, scripted retrieval of public regulator corpora, medical evidence with grades, equity analysis as bull and bear cases. |

No logos, organisation data or domain data ship here. Brand packs start neutral; add your own logo files to `skills/glass-design/glass-family/brands/assets/` and an entry in `brands.json`.

## Install details

### Claude apps (claude.ai, desktop, mobile)
`./tools/package_skills.sh` builds `dist/<skill>.skill`; upload each under Settings > Capabilities > Skills.

### Claude Code
```
git clone https://github.com/bhesaniaaarish/glass-design-skills && cd glass-design-skills
./install.sh                          # skills to ~/.claude/skills, Node and Python runtime, Carlito fonts
source ~/.claude/skills/skills.env
./tools/smoke_test.sh                 # theme list, art, deck, sequence diagram, workbook, Word kit, spec gate
```
System tools: Node 18+, Python 3.10+, LibreOffice (`soffice`), poppler-utils (`pdftoppm`, `pdfinfo`), ImageMagick (`convert`, `identify`).

### Other agents
See `AGENTS.md`.

## Quick start
```
E=skills/glass-design/glass-family/engine
node $E/gf.js recommend --text "Partner platform launch deck for the board" --surface deck
python3 skills/glass-deck/engine/pptx_glass.py --demo demo.pptx --theme midnight-aurora
node $E/gf.js render poster-a4 --theme obsidian-gold --comp arch --out poster.jpg --preview 1
node $E/seq.js flow.json flow.png --theme sapphire-ice
```

## Licences
Code and instructions: MIT (see LICENSE). Carlito fonts in `fonts/carlito`: SIL Open Font License 1.1 (see the licence file there). Icons are drawn at build time from react-icons (MIT); no icon files are redistributed.

## About the author
<a href="https://www.linkedin.com/in/aarishbhesania"><img src="docs/author.jpg" alt="Follow Aarish Bhesania on LinkedIn" width="100%"></a>

**Aarish Bhesania**, Lead Business Analyst, Innovation, LinkedIn Top Voice 2024.

If Opaline saves you time, star the repository and **[follow Aarish on LinkedIn](https://www.linkedin.com/in/aarishbhesania)** for new themes, skills and visual guides.

## Star history
If Opaline made your slides prettier, a star helps other people find it.

<a href="https://star-history.com/#bhesaniaaarish/glass-design-skills&Date"><img src="https://api.star-history.com/svg?repos=bhesaniaaarish/glass-design-skills&type=Date" alt="Star history chart" width="100%"></a>
