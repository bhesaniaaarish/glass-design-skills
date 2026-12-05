---
name: doc-studio
description: "Templates and structure for decks, advisory reports, whitepapers, approach, clarification, concept and confirmation notes, use case and journey notes, summaries, formal emails and workbooks. Use for any deck, report, whitepaper, note, brief, summary, formal email or tracker, and to pick the template a deliverable takes."
---

# Doc Studio

Router. Before working, read the matching reference file in references/; combine them when the task spans areas.

- Decks, slides, presentations: references/deck.md (build with the glass-deck skill).
- Advisory reports, diagnostics, strategy papers: references/report.md
- Whitepapers, research papers, policy notes: references/whitepaper.md
- Use cases, journeys, pain points, regulator or committee notes: references/usecase-journey.md
- Typography, metadata and packaging for every DOCX: references/house-style.md
- Prose standard that removes machine tells: references/prose-tells.md

## Template catalogue

Choose by the purpose of the deliverable. The type the user names is the type on the cover, in the file name and in every heading; never relabel it (an approach note is not a specification). Each skeleton is the minimum set: add a section only when asked, and run a subtractive pass on what is listed. Never start from a blank file where a kit, skeleton or earlier version exists.

| Deliverable | Skeleton, in order | Look | Delivered as |
|---|---|---|---|
| BRD, TSD, API specification | tech-doc-author templates and gold fragment | glass-docs | DOCX and PDF |
| Approach note | Background (context and actors), Objective, Proposed Approach, Impact, Dependencies and Assumptions, Next Steps and Asks | glass-docs | DOCX and PDF |
| Clarification or cases note | context in one paragraph; one section per case with a status box (supported, conditional, not recommended); comparison matrix; recommendations | glass-docs | DOCX and PDF |
| Concept note | Executive summary, problem, proposed model, flows, benefits, roadmap, open items | glass-docs | DOCX and PDF |
| Confirmation note | numbered steps, plain bullets under each step; no matrices unless asked | plain | DOCX or message text |
| Use case and journey note | references/usecase-journey.md | glass-docs | DOCX and PDF |
| Advisory report | references/report.md | glass-docs | DOCX and PDF |
| Whitepaper, policy note | references/whitepaper.md | glass-docs | DOCX and PDF |
| Briefing or decision deck | governing thought, executive summary, one section per support, decisions sought, annexures | glass-deck | PPTX |
| Deck in a supplied template | the template's own layouts and order; wording and formatting improved, data untouched | the supplied template | PPTX |
| Change or specification summary for readers | what changed, who must act and by when, what stays as it is | plain | DOCX or message text |
| Formal email to an authority or partner | purpose in one line; numbered asks, each with the current position and the exact request; owner and next step | plain text | message text |
| Test suite, tracker, register | summary sheet first, one row per item, status column | glass-design workbook styling | XLSX |
| One-page brief, notice, certificate, poster | glass-design surfaces | glass-design | PDF with the editable source |

## Hard rules on every path
- Version header and changelog on every specification, note, report and deck (letters, notices and certificates carry none); page 1 or the cover carries document control: author, reviewers when given, status.
- Deck titles are assertions, never topic labels.
- No References table, citation tags, Design principles or Scope sections unless asked; no self-referential narration; no placeholder tags or filler in delivered files.
- Sufficiency over comprehensiveness: a subtractive pass runs before delivery.
- Never generate or approximate an organisation's logo; use official files the user supplies.
- Before a DOCX or PDF is sent: it opens without repair, the prose passes references/prose-tells.md, and the house style checklist in references/house-style.md is met; the visual layer comes from glass-design.
