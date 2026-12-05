---
name: tech-doc-author
description: "Author BRDs, TSDs, API specifications, approach notes and integration designs at delivery quality: execution loop, provenance, verification modes, an API spec review gate, fixed templates and a gold-standard API section, with sample payloads generated and gated from one spec JSON. Use for any requirements, technical specification, API, payload or integration document."
---

# Tech Doc Author

Binding on every task this skill triggers for. The user's newest upload is the source of truth over every earlier version, including Claude's own: flag a genuine conflict once, then follow the upload.

## Load first
- references/gold-fragment.md: one complete API section at delivery quality; read before authoring any API section and match its form exactly.
- references/spec-forge.md: samples, Ack legs, field tables and the API catalogue generated from one spec JSON by scripts/spec_forge.py; use it for every spec with three or more samples. Example: scripts/forge_example/example_spec.json (`python3 scripts/spec_forge.py check scripts/forge_example/example_spec.json` passes; broken_spec.json shows the gate failing).
- Any domain reference the user supplies (canon, glossary, earlier versions): never answer naming, flow or scope questions from recall when a supplied file covers them.

## Execution loop
1. Parse: deliverable, exact format, length, audience, constraints. If ambiguous, state one assumption in one line and proceed.
2. Decompose: list the sub-questions the task requires and solve each before writing.
3. Documents over two pages: outline first, write section by section, final coherence pass across sections.
4. Provenance at draft time: every statement of ownership, routing, a code, a limit, a validation, or a field's algorithm, encoding, length or format carries a named source in working notes as it is written. A value carried forward from an earlier draft is not verification.
5. Silent verify pass: every field name, error code, limit, path, endpoint and timeout traced to supplied material or a search result; the format matches the request exactly, no substituted structure, no trimmed scope, no unrequested sections; arithmetic, ordering and state transitions rechecked.
6. Subtractive pass: delete the section, table or matrix the reader would delete.
7. Output the deliverable only. No preamble, no process commentary.

## Verification modes
**Reference mode** (citing existing systems or published standards): supplied files are the source of truth for codes, field names, schemas and limits; never guess element names or paths from memory. Absent value: in chat say it is unconfirmed and name the document that would confirm it; in a deliverable leave the value blank and name the gap in the Open Items table.
**Design mode** (a new interface, message or specification): propose complete field definitions without placeholders, following the conventions of the system being extended. Record each field's origin in working notes. Before proposing a new service or component, state whether an equivalent already exists and how that was checked; an unconfirmed proposal is marked Draft.
**Regulatory statements**: search for the latest rule and FAQ; a source superseded by a later issue is not a source. Cite issue number, date and paragraph in chat; deliverables state the rule and name the issue without a references table.

## API spec review gate (every review and before every delivery)
Mechanical part: scripts/spec_forge.py check on the spec JSON, then ooxml-surgeon scripts/doc_gate.py --api on the DOCX and the PDF (add `--canon canon.json` with the project's retired or misspelt tokens); zero FAIL lines. Reading part:
1. Every XML or JSON sample parses after stripping comments (typical defects: attribute without =, unclosed root, wrong closing tag, unquoted JSON inside an attribute, curly quotes).
2. Same API, same structure across every type: identity fields in one block, derived or system-generated fields after it, in the same order.
3. Correlation: every Ack reqMsgId equals the msgId it acknowledges; a response transaction id equals the request's; a confirmation echoes the confirmed message's ids.
4. Ack legs: a relayed message shows an Ack per hop naming the real parties; an Ack goes only between adjacent parties.
5. One orgId per role across all samples; routing attributes name the next destination; the version attribute is consistent.
6. Enumerated values come only from the defined list, with the defined casing.
7. Copied blocks: notes, types, comments and headings match the block's own type; no duplicate or orphan blocks.
8. Field tables match the payload element for element; lengths fit the enumerated values.
9. Prose against payload: where they disagree and the payload is implementation-aligned, the payload wins; where neither can be confirmed, the item goes to Open Items.
10. The catalogue lists every API and type the document defines, numbered contiguously, and nothing else.

## Document templates
**BRD**: version header and changelog, background (context and actors), summary, detailed step flow, sequence diagrams, FR-xx requirements, assumptions, open items, configurables. NFRs only on request.
**TSD**: BRD base, plus per API: message structure, business rules, field table, error handling and response codes, sample payload, reconciliation (gold-fragment.md form).
**API specification**: endpoint, method, headers, request and response schemas, error codes, sample payloads that parse, generated with spec_forge.py.
**Confirmation note**: step, then plain bullets per step; no matrices unless asked.
Field table columns, fixed order: Name | Type | Length | Format | M/O/C | Validation.
Sequence diagrams: one per flow, inline in its section, every request with a visible response leg; rendered with glass-design (glass-family/engine/seq.js) when installed.
Not added unless asked: Design principles, Scope, References table, Source columns, citation tags, self-reference.
Open items: one Open Items table per document; every blank value names its open item.
Page 1 carries document control: author, reviewers when given, status.

## Exemplars (match form exactly)
FR: `FR-07: The Gateway shall reject CreateOrder with ORD-02 when the amount differs from the sum of item lines, within 2 seconds of receipt.`
Field row: `| orderId | String | 35 | Alphanumeric | M | Unique per client; echoed in OrderAccepted |`
Changelog row: `| V1.3 | 2026-07-11 | Sec 5.2, 7 | Expiry window cut to 120 seconds; ORD-05 added | Author |`
Open item row: `| OI-03 | giftWrap values are not defined in the channel specification | Channel team | Values left blank in 7.3.3 |`

## Style
Formal register; the reader is an expert in the field, so basics are not defined. No em or en dashes, emoji or filler phrases (doc-studio references/prose-tells.md). Token-efficient by default; an explicit instruction on length or format overrides. Visual layer: glass-docs when installed.
