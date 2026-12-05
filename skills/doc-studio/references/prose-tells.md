# Prose Tells

The the user's style rules ban list covers words. These are the structural patterns
that mark prose as machine-generated even when every banned word is absent.
Applies to all authored prose in DOCX, decks, and chat deliverables. Enforced
by judgment during writing and by char_sweep.py at the codepoint level.

## Banned structures

- Rule-of-three triads as a default rhythm: "faster, cheaper, and more
  reliable". One triad in a document is fine; triads as the recurring cadence
  are the tell. Vary list length.
- Additionally / Moreover / Furthermore / Notably / Importantly as paragraph
  openers. Start with the subject instead.
- Bolded lead-in bullets ("**Scope:** the system covers...") as the default
  list form. Use them only where a genuine term-definition list is intended.
- Summary closers that restate what was just said ("In summary", "To
  summarize", "Overall, this document has shown"). End on the last substantive
  point.
- Uniform paragraph length. Machine prose runs three to four sentences per
  paragraph throughout. Vary it: some one-sentence paragraphs, some longer.
- Hedging pairs ("may potentially", "could possibly", "it is generally the
  case that"). State the claim or qualify it once.
- Signposting the obvious ("It is worth noting that", "It should be mentioned
  that", "As we can see"). Delete; state the thing.
- "This section will..." / "In this document we will..." preambles. Formal
  documents assert; they do not narrate their own structure.
- Self-reference of any kind: "this document", "this note", "the table
  below", "as shown in Figure 3", "described below", "the following table".
  State the fact the table or figure carries. The standard confidentiality
  notice is the only exemption.
- Reasoning asides and narration ("Here is", "Let us", "we will", "I have"):
  the reader sees conclusions, never the working.
- Symmetric "not only X but also Y" as a recurring frame.
- Restating the heading as the first sentence under it.

## Register checks specific to technical documents

- Reader is a domain expert; define no basics (do not gloss the standard terms of the field, such as API, TTL or SLA).
- Assertions carry a number, an actor, or a section reference; adjectives
  without a referent ("significant improvement", "robust handling") are cut.
  ("robust" is separately banned by the user's style rules.)
- Present tense for system behaviour ("the gateway validates", not "the gateway will
  validate") except in FR statements, which use "shall".

## Sweep at delivery

char_sweep.py catches the codepoint tells that survive a visual read: en and em
dashes, non-breaking hyphen, zero-width characters, and curly/straight quote
mixing. Run it on the unpacked directory before pack.py. It reads <w:t> content
only, so field names and XML attributes never false-flag. Hard-fails on dashes
and zero-widths; warns on non-breaking space, ellipsis character, and mixed
quotes for a judgment call.

doc_gate.py (ooxml-surgeon) catches the word and structure layer on DOCX, PPTX,
PDF and Markdown: banned words, self-reference, narration (let us, we will, I
have), citation tags, [unverified], banned headings as hard fails; "Here is"
openers, Additionally/Moreover openers, summary closers and hedging pairs as
warnings. Triads, uniform paragraph length
and heading restatement stay a reading check.
