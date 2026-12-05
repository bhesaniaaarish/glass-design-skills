#!/usr/bin/env python3
"""char_sweep.py: scan document text for banned and machine-tell codepoints
before delivery. Reads <w:t> content only, so XML attributes never false-flag.

Hard fail (exit 1), delivery blocked:
  U+2013 en dash, U+2014 em dash        banned by the style rules
  U+2011 non-breaking hyphen
  U+200B/200C/200D/FEFF zero-widths     invisible watermark risk
  U+2028/2029 line separators

Warn (exit 0, listed for judgment):
  U+00A0 non-breaking space
  U+2026 ellipsis character (use three periods if needed at all)
  Mixed quote styles: curly (U+2018/2019/201C/201D) and straight (' ") in the
  same document. Either style alone is fine; mixing is the generator tell.

Usage:
  char_sweep.py <unpacked_dir | file.docx>
"""
import os
import re
import sys
import tempfile
import zipfile
from collections import Counter

HARD = {
    "\u2013": "en dash U+2013", "\u2014": "em dash U+2014",
    "\u2011": "non-breaking hyphen U+2011",
    "\u200b": "zero width space U+200B", "\u200c": "ZWNJ U+200C",
    "\u200d": "ZWJ U+200D", "\ufeff": "BOM/ZWNBSP U+FEFF",
    "\u2028": "line separator U+2028", "\u2029": "paragraph separator U+2029",
}
WARN = {"\u00a0": "non-breaking space U+00A0", "\u2026": "ellipsis U+2026"}
CURLY = set("\u2018\u2019\u201c\u201d")

WT = re.compile(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>", re.S)
STORY = re.compile(r"^(document|header\d*|footer\d*|footnotes|endnotes)\.xml$")


def story_parts(root):
    wdir = os.path.join(root, "word")
    for f in sorted(os.listdir(wdir)):
        if STORY.match(f):
            yield f, os.path.join(wdir, f)


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    src = sys.argv[1]
    tmp = None
    if os.path.isfile(src):
        tmp = tempfile.mkdtemp()
        with zipfile.ZipFile(src) as z:
            z.extractall(tmp)
        root = tmp
    else:
        root = src

    hard_hits, warn_hits = [], []
    quotes = Counter()
    for name, path in story_parts(root):
        xml = open(path, encoding="utf-8", errors="replace").read()
        text = "".join(WT.findall(xml))
        for ch, label in HARD.items():
            n = text.count(ch)
            if n:
                i = text.index(ch)
                ctx = text[max(0, i - 30):i + 30].replace("\n", " ")
                hard_hits.append(f"{name}: {label} x{n}  ...{ctx}...")
        for ch, label in WARN.items():
            n = text.count(ch)
            if n:
                warn_hits.append(f"{name}: {label} x{n}")
        for ch in text:
            if ch in CURLY:
                quotes["curly"] += 1
            elif ch in ("'", '"'):
                quotes["straight"] += 1

    if quotes["curly"] and quotes["straight"]:
        warn_hits.append(f"mixed quote styles: {quotes['curly']} curly, "
                         f"{quotes['straight']} straight; unify one style")

    for h in warn_hits:
        print(f"WARN: {h}")
    for h in hard_hits:
        print(f"FAIL: {h}", file=sys.stderr)
    if hard_hits:
        sys.exit(1)
    print("char sweep clean" + (" (with warnings)" if warn_hits else ""))


if __name__ == "__main__":
    main()
