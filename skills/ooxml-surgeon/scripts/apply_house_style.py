#!/usr/bin/env python3
"""apply_house_style.py: enforce the house typography standard on an unpacked DOCX.
Patches word/theme/theme1.xml (major/minor latin typeface) and word/styles.xml
(docDefaults, Normal, Heading 1-4) with schema-correct child ordering. Idempotent.
Run between the edit step and pack.py. Standard documented in
doc-studio/references/house-style.md.

Usage: apply_house_style.py <unpacked_dir> [--body Calibri] [--head "Calibri Light"]
       [--body-size 22] [--accent 1F3864] [--line 259] [--after 120]
Sizes in half-points; spacing in twentieths of a point.
"""
import sys, os, re, argparse
import xml.etree.ElementTree as ET

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NSMAP = {
    "w": W,
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "w15": "http://schemas.microsoft.com/office/word/2012/wordml",
    "w16se": "http://schemas.microsoft.com/office/word/2015/wordml/symex",
    "w16cid": "http://schemas.microsoft.com/office/word/2016/wordml/cid",
}
for p, uri in NSMAP.items():
    ET.register_namespace(p, uri)


def q(tag):
    return f"{{{W}}}{tag}"


RPR_ORDER = ["rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps", "strike", "dstrike",
             "outline", "shadow", "emboss", "imprint", "noProof", "snapToGrid", "vanish",
             "webHidden", "color", "spacing", "w", "kern", "position", "sz", "szCs",
             "highlight", "u", "effect", "bdr", "shd", "fitText", "vertAlign", "rtl",
             "cs", "em", "lang", "eastAsianLayout", "specVanish", "oMath"]
PPR_ORDER = ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl",
             "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens",
             "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE",
             "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind",
             "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc", "textDirection",
             "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr"]
STYLE_ORDER = ["name", "aliases", "basedOn", "next", "link", "autoRedefine", "hidden",
               "uiPriority", "semiHidden", "unhideWhenUsed", "qFormat", "locked", "personal",
               "personalCompose", "personalReply", "rsid", "pPr", "rPr", "tblPr", "trPr", "tcPr"]


def upsert(parent, tag, order):
    for c in parent:
        if c.tag == q(tag):
            return c
    el = ET.Element(q(tag))
    idx = order.index(tag)
    pos = 0
    for i, c in enumerate(parent):
        local = c.tag.split("}")[-1]
        if local in order and order.index(local) < idx:
            pos = i + 1
    parent.insert(pos, el)
    return el


def set_rpr(style_el, font, size, bold=None, italic=None, color=None):
    rpr = upsert(style_el, "rPr", STYLE_ORDER)
    rf = upsert(rpr, "rFonts", RPR_ORDER)
    for a in ("ascii", "hAnsi", "cs"):
        rf.set(q(a), font)
    for a in ("asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"):
        rf.attrib.pop(q(a), None)
    if bold is not None:
        b = upsert(rpr, "b", RPR_ORDER)
        if not bold:
            b.set(q("val"), "0")
        else:
            b.attrib.pop(q("val"), None)
    if italic:
        upsert(rpr, "i", RPR_ORDER)
    if color:
        upsert(rpr, "color", RPR_ORDER).set(q("val"), color)
    for tag, val in (("sz", size), ("szCs", size)):
        upsert(rpr, tag, RPR_ORDER).set(q("val"), str(val))


def set_ppr(style_el, before=None, after=None, line=None, keep_next=False):
    ppr = upsert(style_el, "pPr", STYLE_ORDER)
    if keep_next:
        upsert(ppr, "keepNext", PPR_ORDER)
        upsert(ppr, "keepLines", PPR_ORDER)
    sp = upsert(ppr, "spacing", PPR_ORDER)
    if before is not None:
        sp.set(q("before"), str(before))
    if after is not None:
        sp.set(q("after"), str(after))
    if line is not None:
        sp.set(q("line"), str(line))
        sp.set(q("lineRule"), "auto")


def find_style(root, style_id):
    for st in root.findall(q("style")):
        if st.get(q("styleId")) == style_id:
            return st
    st = ET.SubElement(root, q("style"), {q("type"): "paragraph", q("styleId"): style_id})
    ET.SubElement(st, q("name"), {q("val"): re.sub(r"(\d)", r" \1", style_id).replace("Heading", "heading")})
    ET.SubElement(st, q("basedOn"), {q("val"): "Normal"})
    ET.SubElement(st, q("qFormat"))
    return st


def patch_styles(path, a):
    raw = open(path, encoding="utf-8").read()
    orig_root_tag = re.search(r"<w:styles[^>]*>", raw)
    tree = ET.parse(path)
    root = tree.getroot()
    dd = upsert(root, "docDefaults", ["docDefaults"])
    # docDefaults must be first child of w:styles
    root.remove(dd)
    root.insert(0, dd)
    rprd = upsert(dd, "rPrDefault", ["rPrDefault", "pPrDefault"])
    rpr = upsert(rprd, "rPr", ["rPr"])
    rf = upsert(rpr, "rFonts", RPR_ORDER)
    for attr in ("ascii", "hAnsi", "cs"):
        rf.set(q(attr), a.body)
    for tag in ("sz", "szCs"):
        upsert(rpr, tag, RPR_ORDER).set(q("val"), str(a.body_size))

    normal = find_style(root, "Normal")
    set_rpr(normal, a.body, a.body_size)
    set_ppr(normal, after=a.after, line=a.line)

    heads = [("Heading1", 32, 240, 120), ("Heading2", 26, 200, 80),
             ("Heading3", 24, 160, 60), ("Heading4", 22, 120, 40)]
    for sid, sz, before, after in heads:
        st = find_style(root, sid)
        set_rpr(st, a.head, sz, bold=True, color=a.accent)
        set_ppr(st, before=before, after=after, keep_next=True)
        ppr = upsert(st, "pPr", STYLE_ORDER)
        upsert(ppr, "outlineLvl", PPR_ORDER).set(q("val"), str(int(sid[-1]) - 1))
    tree.write(path, xml_declaration=True, encoding="UTF-8")
    if orig_root_tag:
        out = open(path, encoding="utf-8").read()
        out = re.sub(r"<w:styles[^>]*>", lambda _: orig_root_tag.group(0), out, count=1)
        open(path, "w", encoding="utf-8").write(out)


def patch_theme(path, a):
    if not os.path.exists(path):
        return
    xml = open(path, encoding="utf-8").read()
    xml = re.sub(r'(<a:majorFont>\s*<a:latin typeface=")[^"]*(")', r"\g<1>" + a.head + r"\g<2>", xml, count=1)
    xml = re.sub(r'(<a:minorFont>\s*<a:latin typeface=")[^"]*(")', r"\g<1>" + a.body + r"\g<2>", xml, count=1)
    open(path, "w", encoding="utf-8").write(xml)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--body", default="Calibri")
    ap.add_argument("--head", default="Calibri Light")
    ap.add_argument("--body-size", type=int, default=22, dest="body_size")
    ap.add_argument("--accent", default="1F3864")
    ap.add_argument("--line", type=int, default=259)
    ap.add_argument("--after", type=int, default=120)
    a = ap.parse_args()
    styles = os.path.join(a.root, "word", "styles.xml")
    if not os.path.exists(styles):
        sys.exit("ABORT: word/styles.xml not found; is this an unpacked DOCX?")
    patch_styles(styles, a)
    patch_theme(os.path.join(a.root, "word", "theme", "theme1.xml"), a)
    print(f"house style applied: body {a.body} {a.body_size/2:.0f}pt, head {a.head}, accent {a.accent}")


if __name__ == "__main__":
    main()
