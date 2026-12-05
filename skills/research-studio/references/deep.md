
# Deep Research

Governs any research task. Honest scope: public web and connected tools only; no login-walled, paywalled, or bulk-scraped content. Inaccessible sources are named as gaps, never silently skipped or guessed.

## Method
1. Decompose the topic into an explicit question list before searching. Research ends when each question is answered or declared a gap.
2. Search earlier conversations or project notes for prior research on each question before the web, where the agent has that access; reuse what was established and note its date. Then search broad first and narrow per question. Reformulate rather than repeat near-identical queries.
3. Source ranking, strict: regulators and government (central banks, regulators, international bodies such as BIS and IMF, ministries), standards bodies, primary documents and filings, peer-reviewed work; then established press and research houses; forums and SEO content only when they are themselves the subject.
4. Fetch full pages for anything that will be cited. Snippets are leads, not evidence.
5. Triangulate every load-bearing claim across two independent sources. One-source claims are labelled as such. Conflicts are reported with both positions and dates, not averaged away.
6. Recency and supersession check: attach the as-of date to every figure; for anything volatile, prefer the newest primary source. For any circular, FAQ, guideline or master direction, search for a later issue that supersedes it before citing; a superseded source is not a source (a 2017 FAQ was once cited after a 2025 circular had replaced it).
7. Maintain a source log: claim, source, publication date, access date.

## Output
Findings organised by the question list, inline attribution on every claim, a confidence marker per finding (corroborated, single-source, contested, gap), and a closing gaps section stating what could not be verified and where it would be found. Copyright discipline: paraphrase everything; no reproduced passages.

## Automated retrieval of public primary-source corpora (in-container)

For public regulator corpora (circulars, master directions, standards and
international body publications) where the volume is too high for
manual fetching, the container's open egress runs a scripted pipeline. Scope
unchanged: public, non-paywalled, non-login primary sources only; this
automates fetching what is already open, it does not defeat access controls.

Pipeline:
1. Index. Fetch the listing or archive page; extract the document links
   (typically PDFs) with their titles and publication dates. Keep the date;
   it becomes the as-of stamp per the recency rule.
2. Download. Batch-fetch the PDFs to a working directory with curl or
   requests, polite rate (one request at a time, short delay), honouring
   robots and any published rate guidance. Skip anything behind a login.
3. Extract. Text-layer PDFs: pdftotext -layout. Scanned PDFs: flag as
   image-only and OCR only if the task needs that document; do not OCR the
   whole corpus by default.
4. Index and search. Grep the extracted text for the question terms; keep the
   source filename, page, publication date, and access date in the source log.
5. Cite from the primary PDF, never from an aggregator that reproduced it.
   Paraphrase; reproduce nothing.

Tools in container: curl, python requests, pdftotext (poppler), pdfplumber
for tables, trafilatura for HTML article extraction. This is the default for
regulator circular sweeps; connected scraping and semantic-search tools
handle JS-rendered pages and discovery that a flat fetch misses. Where a
regulator exposes no API, ingestion of its published documents stays
document-level.
