#!/usr/bin/env python3
"""Merge adjacent w:r runs with identical rPr; strip w:proofErr. Usage: merge_runs.py file.xml [...]"""
import sys
try:
    from lxml import etree
except ImportError:
    sys.exit("pip install lxml --break-system-packages")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
XS = "{http://www.w3.org/XML/1998/namespace}space"

def key(r):
    p = r.find(W + "rPr")
    return b"" if p is None else etree.tostring(p)

def simple(r):
    kids = [c for c in r if c.tag != W + "rPr"]
    return len(kids) == 1 and kids[0].tag == W + "t"

def run(path):
    t = etree.parse(path); n = 0
    for p in t.iter(W + "p"):
        prev = None
        for c in list(p):
            if c.tag == W + "proofErr":
                p.remove(c); continue
            if c.tag == W + "r":
                if prev is not None and simple(prev) and simple(c) and key(prev) == key(c):
                    a, b = prev.find(W + "t"), c.find(W + "t")
                    a.text = (a.text or "") + (b.text or "")
                    a.set(XS, "preserve")
                    p.remove(c); n += 1
                else:
                    prev = c
            else:
                prev = None
    t.write(path, xml_declaration=True, encoding="UTF-8", standalone=True)
    print(f"{path}: merged {n}")

if __name__ == "__main__":
    for f in sys.argv[1:]:
        run(f)
