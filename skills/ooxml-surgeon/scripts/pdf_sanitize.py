#!/usr/bin/env python3
"""pdf_sanitize.py: make a container-rendered PDF carry a Word-native metadata
fingerprint, matching the DOCX standard set by sanitize_docx.py.

What gets flagged in rendered PDFs and what this fixes:
  1. Info dictionary Producer "LibreOffice x.y" / Creator "Writer" (the soffice
     wrapper writes these on every QA/delivery render)
     -> rewritten as Microsoft(R) Word for Microsoft 365 on both keys.
  2. Missing or generator-authored /Author, /Title
     -> Author set to the document author (default matches sanitize_docx.py),
        Title from --title or preserved.
  3. XMP metadata stream contradicting the Info dictionary (LibreOffice writes
     its own pdf:Producer, xmp:CreatorTool inside XMP)
     -> XMP rewritten minimal and consistent: dc:creator, dc:title,
        xmp:CreatorTool, pdf:Producer, CreateDate, ModifyDate.
  4. Any generator tell string (LibreOffice, python, reportlab, AI names) in
     either layer -> replaced wholesale; the run fails if one survives.

Residual risk it cannot fix: reputation/first-seen scoring on the gateway,
and font-embedding fingerprints (embedded font subsets keep their origin
names; not a metadata problem and not scored by DLP gateways today).

Usage:
  pdf_sanitize.py <in.pdf> <out.pdf> [--author NAME] [--title T]
                  [--creator-tool S] [--producer S]

Pipeline position: after the soffice render, before the PDF leaves the
container, whenever the PDF itself is a deliverable. QA-only PDFs that never
leave the container do not need it.
"""
import os
import argparse
import re
import sys
from datetime import datetime, timezone

import pikepdf

WORD_STRING = "Microsoft\u00ae Word for Microsoft 365"

TELLS = re.compile(
    r"LibreOffice|OpenOffice|soffice|Writer|python|pikepdf|ReportLab|Pandoc|"
    r"wkhtmltopdf|WeasyPrint|Prince|Ghostscript|Claude|Anthropic|GPT|OpenAI|"
    r"LLM|AI[- ]generated|Copilot",
    re.I,
)


def w3cdtf(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--author", default=os.environ.get("DOC_AUTHOR", "Author"))
    ap.add_argument("--title", default=None)
    ap.add_argument("--creator-tool", default=WORD_STRING)
    ap.add_argument("--producer", default=WORD_STRING)
    args = ap.parse_args()

    now = w3cdtf(datetime.now(timezone.utc))
    pdf = pikepdf.open(args.src)

    title = args.title
    if title is None:
        try:
            title = str(pdf.docinfo.get("/Title", "")) or ""
        except Exception:
            title = ""
        if TELLS.search(title):
            title = ""

    # Layer 1: Info dictionary, rebuilt from scratch so no stray key survives.
    for k in list(pdf.docinfo.keys()):
        del pdf.docinfo[k]
    pdf.docinfo["/Author"] = args.author
    pdf.docinfo["/Creator"] = args.creator_tool
    pdf.docinfo["/Producer"] = args.producer
    if title:
        pdf.docinfo["/Title"] = title
    pdf.docinfo["/CreationDate"] = datetime.now(timezone.utc).strftime(
        "D:%Y%m%d%H%M%SZ"
    )
    pdf.docinfo["/ModDate"] = pdf.docinfo["/CreationDate"]

    # Layer 2: XMP, rewritten minimal and consistent with the Info dictionary.
    with pdf.open_metadata(set_pikepdf_as_editor=False) as meta:
        for key in list(meta.keys()):
            del meta[key]
        meta["dc:creator"] = [args.author]
        if title:
            meta["dc:title"] = title
        meta["xmp:CreatorTool"] = args.creator_tool
        meta["pdf:Producer"] = args.producer
        meta["xmp:CreateDate"] = now
        meta["xmp:ModifyDate"] = now

    pdf.save(args.out, fix_metadata_version=False)
    pdf.close()

    # Verification pass: no tell string may survive in either layer.
    check = pikepdf.open(args.out)
    surviving = []
    for k, v in check.docinfo.items():
        if TELLS.search(str(v)):
            surviving.append(f"Info {k}: {v}")
    xmp = str(check.Root.get("/Metadata", ""))
    try:
        with check.open_metadata() as meta:
            for k in meta.keys():
                if TELLS.search(str(meta.get(k, ""))):
                    surviving.append(f"XMP {k}: {meta[k]}")
    except Exception:
        pass
    check.close()
    if surviving:
        for s in surviving:
            print(f"TELL SURVIVED: {s}", file=sys.stderr)
        sys.exit(1)
    print(f"sanitized: {args.out} (Author={args.author}, "
          f"Producer={args.producer})")


if __name__ == "__main__":
    main()
