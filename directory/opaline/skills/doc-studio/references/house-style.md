# House Style

Typography and packaging standard for every DOCX. The typography half applies to
plain documents. Designed documents (glass-docs White Glass, glass-design themes)
carry their own styles, and a patch to an existing file keeps its styles as they
are. The packaging half applies to every DOCX, created or patched.

## Typography defaults

| Element | Font | Size | Weight | Colour | Spacing before / after / line |
|---|---|---|---|---|---|
| Body (Normal) | Calibri | 11 pt | Regular | Auto | 0 / 6 pt / 1.08 |
| Heading 1 | Calibri Light | 16 pt | Bold | 1F3864 | 12 / 6 pt / keep with next |
| Heading 2 | Calibri Light | 13 pt | Bold | 1F3864 | 10 / 4 pt / keep with next |
| Heading 3 | Calibri Light | 12 pt | Bold | 1F3864 | 8 / 3 pt / keep with next |
| Heading 4 | Calibri Light | 11 pt | Bold | 1F3864 | 6 / 2 pt / keep with next |

Accent 1F3864 is a dark navy. Every heading keeps with the next paragraph and keeps
its lines together, so a heading never sits alone at a page foot, and carries an
outline level so it appears in the table of contents.

## Metadata checklist

- Author and last-modified-by: the document author the user names.
- Created and modified dates present; the application and template fields are those of Word.
- Company left empty unless the user gives one.
- Word statistics match the document text.

## Clean-up checklist

Remove what marks a file as machine-generated: non-Word application strings,
edit-session ids, proofing-error markers, custom XML parts that carry no content,
orphan thumbnails and system files. Keep a sensitivity label the organisation
applied. Tracked-change and comment authors read as the document author. A file
with macros is not delivered.

## Delivery order

1. Prose sweep (references/prose-tells.md).
2. Build or patch the file; it opens in Word without a repair prompt.
3. Metadata and clean-up checklists above.
4. Render every page to PDF and look at page 1 and two dense pages at full size, then all pages together.
5. Deliver the DOCX, with the PDF when asked.
