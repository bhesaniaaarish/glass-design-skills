# House Style

Typography and packaging standard for every DOCX leaving the container. The
typography half (apply_house_style.py: fonts, headings, spacing) applies only to
skeleton-built and plain documents. Designed documents (glass-docs White Glass, glass-design
themes) carry their own styles from their builders, and every patch keeps
styles.xml byte identical to the source. The packaging half (sanitize_docx.py: metadata, trace removal,
canonical zip) applies to every DOCX, created or patched. The designed layer
above this baseline is the glass-design themes and the glass-docs
kit.

## Typography defaults

| Element | Font | Size | Weight | Colour | Spacing before / after / line |
|---|---|---|---|---|---|
| Body (Normal) | Calibri | 11 pt | Regular | Auto | 0 / 6 pt / 1.08 |
| Heading 1 | Calibri Light | 16 pt | Bold | 1F3864 | 12 / 6 pt / keepNext |
| Heading 2 | Calibri Light | 13 pt | Bold | 1F3864 | 10 / 4 pt / keepNext |
| Heading 3 | Calibri Light | 12 pt | Bold | 1F3864 | 8 / 3 pt / keepNext |
| Heading 4 | Calibri Light | 11 pt | Bold | 1F3864 | 6 / 2 pt / keepNext |

Accent 1F3864 is a dark navy. All headings carry keepNext plus keepLines so a heading
never orphans at a page foot, and outlineLvl so they populate a TOC. Sizes in the script
are half-points (body 22, H1 32), spacing in twentieths of a point (6 pt = 120).

Overrides per document via flags: `--body`, `--head`, `--body-size`, `--accent`,
`--line`, `--after`. Default set matches Word's Calibri baseline so a delivered file is
visually a plain Word document.

## Metadata standard (sanitize_docx.py)

- Application: Microsoft Office Word; AppVersion 16.0000; Template Normal.dotm.
- dc:creator and cp:lastModifiedBy: the document author (`--author`, or the DOC_AUTHOR environment variable).
- Revision >= 2; created and modified timestamps present as W3CDTF.
- Company left empty unless `--company` is passed.
- Word statistics (Words, Characters, Paragraphs, Lines) recomputed from document.xml.

## Trace removal (sanitize_docx.py)

Every fingerprint that marks a file as machine-generated is removed:
non-Word Application strings, rsid edit-session ids, proofErr markers, the settings.xml
rsids ledger, customXml and docProps/custom.xml parts and their relationships, orphan
thumbnails and OS junk. An MSIP sensitivity label in docProps/custom.xml is the one
exception: it is kept with its content type override and relationship. Tracked-change
and comment authors are rewritten to the document author with a fixed date. A
vbaProject.bin (macro payload) aborts the run.

## Delivery order, mandatory

The pipeline lives in one place: ooxml-surgeon. Finalize every DOCX with its
one-command wrapper, `ooxml-surgeon/scripts/deliver.sh <unpacked_dir>
<name.docx> "<doc title>" [--pdf] [--source ORIGINAL.docx] [--brand NAME --forbid TEXT]
[--api] [--house-style]`, which enforces the full order (char_sweep,
apply_house_style only with --house-style, pack, sanitize_docx, validate,
doc_gate, QA render, optional pdf_sanitize and PDF gate) and copies to the
output folder only after every gate passes. A from-scratch docx-js
build is unzipped first, then finalized the same way. Never deliver the raw
docx-js or unpacked output.
