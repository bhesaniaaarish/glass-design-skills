#!/usr/bin/env python3
"""Repack unpacked OOXML dir. Usage: pack.py unpacked_dir out.docx
Canonical zip: [Content_Types].xml first, then _rels/.rels, word/, rest sorted;
uniform current timestamp; create_system=0 (Windows); no directory entries.
Metadata normalization is sanitize_docx.py's job; run it after pack on any
file leaving the container."""
import sys, os, zipfile
from datetime import datetime

def pack(src, out):
    order = ["[Content_Types].xml", "_rels/.rels"]
    entries = []
    for root, _, files in os.walk(src):
        for f in files:
            entries.append(os.path.relpath(os.path.join(root, f), src).replace(os.sep, "/"))
    entries.sort(key=lambda r: (order.index(r) if r in order else len(order), not r.startswith("word/"), r))
    now = datetime.now()
    stamp = (now.year, now.month, now.day, now.hour, now.minute, now.second)
    if os.path.exists(out):
        os.remove(out)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in entries:
            zi = zipfile.ZipInfo(rel, date_time=stamp)
            zi.create_system = 0
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0
            with open(os.path.join(src, rel), "rb") as fh:
                z.writestr(zi, fh.read())
    print("packed", out, f"({len(entries)} parts)")

if __name__ == "__main__":
    pack(sys.argv[1], sys.argv[2])
