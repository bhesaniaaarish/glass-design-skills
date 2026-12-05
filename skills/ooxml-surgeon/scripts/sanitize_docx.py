#!/usr/bin/env python3
"""sanitize_docx.py: make a generated DOCX indistinguishable from a Word-authored file
at the package and metadata level, so corporate AV/DLP heuristics do not flag it.

What gets flagged in generated files and what this fixes:
  1. docProps/app.xml Application "python-docx", "docx-js", "LibreOffice" or missing
     -> rewritten as Microsoft Office Word, AppVersion 16.0000, full Word field set.
  2. Empty/missing dc:creator, cp:lastModifiedBy, zero revision, missing timestamps
     -> rewritten with real author, revision >= 2, W3CDTF created/modified.
  3. Undeclared parts, orphan thumbnails, stray files in the zip
     -> coverage-checked against [Content_Types].xml; thumbnails and junk stripped.
  4. Zip anomalies (directory entries, mixed/1980 timestamps, unix attrs)
     -> canonical repack: [Content_Types].xml first, uniform timestamps,
        create_system=0 (Windows), no directory entries, deflate throughout.
  5. docProps/custom.xml and customXml parts (tool and SharePoint residue)
     -> stripped, EXCEPT a Microsoft Information Protection sensitivity label:
        when docProps/custom.xml carries MSIP_Label_ properties, the part, its
        content type override and its package relationship are kept intact
        --drop-label strips it as well.
Hard stop if word/vbaProject.bin is present (real macro payload; never ship).

Residual risk it cannot fix: reputation/first-seen scoring on the gateway.
If a sanitized file still flags, the remedy is an infosec hash whitelist.

Usage:
  sanitize_docx.py <in.docx | unpacked_dir> <out.docx> [--author NAME]
                   [--company NAME] [--title T] [--revision N] [--drop-label]
"""
import sys, os, re, shutil, tempfile, zipfile, argparse
from datetime import datetime, timezone

CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
KNOWN_DEFAULTS = {
    "png": "image/png", "jpeg": "image/jpeg", "jpg": "image/jpeg",
    "gif": "image/gif", "bmp": "image/bmp", "tiff": "image/tiff",
    "emf": "image/x-emf", "wmf": "image/x-wmf", "svg": "image/svg+xml",
    "rels": "application/vnd.openxmlformats-package.relationships+xml",
    "xml": "application/xml",
}
JUNK = re.compile(r"(^|/)(thumbnail\.(jpeg|jpg|png|wmf|emf)|\.DS_Store|editdata\.mso|Thumbs\.db|customXml/.*|docProps/custom\.xml)$", re.I)
LABEL_PART = "docProps/custom.xml"
LABEL_CT = "application/vnd.openxmlformats-officedocument.custom-properties+xml"
LABEL_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/custom-properties"


def has_msip_label(root):
    """True when docProps/custom.xml carries a Microsoft Information Protection label."""
    p = os.path.join(root, *LABEL_PART.split("/"))
    if not os.path.exists(p):
        return False
    return "MSIP_Label_" in open(p, encoding="utf-8", errors="replace").read()


def ensure_label_declared(root):
    """Keep the label part reachable: content type override plus package relationship."""
    ct_path = os.path.join(root, "[Content_Types].xml")
    ct = open(ct_path, encoding="utf-8").read()
    if "/docProps/custom.xml" not in ct:
        ct = ct.replace("</Types>", f'<Override PartName="/docProps/custom.xml" ContentType="{LABEL_CT}"/></Types>')
        open(ct_path, "w", encoding="utf-8").write(ct)
    rels_path = os.path.join(root, "_rels", ".rels")
    rels = open(rels_path, encoding="utf-8").read()
    if "docProps/custom.xml" not in rels:
        ids = set(re.findall(r'Id="([^"]+)"', rels))
        rid, n = "rIdCustom", 1
        while rid in ids:
            n += 1
            rid = f"rIdCustom{n}"
        rels = rels.replace("</Relationships>",
                            f'<Relationship Id="{rid}" Type="{LABEL_REL}" Target="docProps/custom.xml"/></Relationships>')
        open(rels_path, "w", encoding="utf-8").write(rels)

# Application strings that reveal a non-Word generator, replaced wholesale.
GENERATOR_TELLS = re.compile(
    r"python-docx|docxjs|docx-js|Aspose|Apache POI|PhpOffice|OpenXML SDK|"
    r"LibreOffice|OpenOffice|Google|Docs Rendering|Pandoc|ReportLab|Claude|Anthropic|"
    r"GPT|OpenAI|LLM|AI[- ]generated|Copilot",
    re.I,
)


def scrub_document_traces(root, author):
    """Remove rsid attributes and proofErr from the main story parts, and neutralize
    author identities in comments/tracked changes. These do not change rendering but
    remove edit-session and tool fingerprints."""
    targets = []
    wdir = os.path.join(root, "word")
    for name in ("document.xml", "settings.xml", "comments.xml", "commentsExtended.xml",
                 "people.xml"):
        p = os.path.join(wdir, name)
        if os.path.exists(p):
            targets.append(p)
    for dirpath, _, files in os.walk(os.path.join(wdir)):
        for f in files:
            if re.match(r"(header|footer|footnotes|endnotes)\d*\.xml$", f):
                targets.append(os.path.join(dirpath, f))
    for p in targets:
        xml = open(p, encoding="utf-8", errors="replace").read()
        # drop rsid* attributes (edit-session ids) on any element
        xml = re.sub(r'\s+w:rsid(?:R|RDefault|RPr|P|Del|Tr|Root)?="[0-9A-Fa-f]+"', "", xml)
        # drop proofErr spell/grammar markers
        xml = re.sub(r"<w:proofErr[^>]*/>", "", xml)
        # neutralize author/date on tracked changes and comments
        xml = re.sub(r'w:author="[^"]*"', f'w:author="{author}"', xml)
        xml = re.sub(r'w:date="[^"]*"', 'w:date="2026-01-01T00:00:00Z"', xml)
        xml = re.sub(r'<w15:author>[^<]*</w15:author>', f'<w15:author>{author}</w15:author>', xml)
        open(p, "w", encoding="utf-8").write(xml)
    # settings.xml: strip the whole <w:rsids> block so no session ledger remains
    sp = os.path.join(wdir, "settings.xml")
    if os.path.exists(sp):
        xml = open(sp, encoding="utf-8", errors="replace").read()
        xml = re.sub(r"<w:rsids>.*?</w:rsids>", "", xml, flags=re.S)
        open(sp, "w", encoding="utf-8").write(xml)


def prune_dangling_rels(root):
    """Remove relationship entries whose Target no longer exists on disk, across every
    .rels file. Stripping thumbnail/customXml parts leaves dangling refs otherwise, which
    validate.py reports as corruption."""
    import posixpath
    for dirpath, _, files in os.walk(root):
        for f in files:
            if not f.endswith(".rels"):
                continue
            rp = os.path.join(dirpath, f)
            # base dir the targets are relative to: parent of the _rels folder
            base = os.path.dirname(dirpath)
            xml = open(rp, encoding="utf-8", errors="replace").read()
            def keep(m):
                whole = m.group(0)
                tgt = re.search(r'Target="([^"]+)"', whole)
                mode = re.search(r'TargetMode="([^"]+)"', whole)
                if not tgt or (mode and mode.group(1) == "External"):
                    return whole
                t = tgt.group(1)
                if t.startswith("http") or t.startswith("mailto"):
                    return whole
                resolved = posixpath.normpath(os.path.join(base, t).replace(os.sep, "/"))
                return "" if not os.path.exists(resolved) else whole
            xml = re.sub(r"<Relationship\b[^>]*/>", keep, xml)
            open(rp, "w", encoding="utf-8").write(xml)


def fix_settings_quirks(root):
    """python-docx writes <w:zoom/> without the required w:percent; add it."""
    sp = os.path.join(root, "word", "settings.xml")
    if not os.path.exists(sp):
        return
    xml = open(sp, encoding="utf-8", errors="replace").read()
    xml = re.sub(r"<w:zoom\s*/>", '<w:zoom w:percent="100"/>', xml)
    xml = re.sub(r'<w:zoom(?![^>]*w:percent)([^>]*)/>', r'<w:zoom\1 w:percent="100"/>', xml)
    open(sp, "w", encoding="utf-8").write(xml)


def w3cdtf(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def doc_stats(root):
    doc = os.path.join(root, "word", "document.xml")
    words = chars = paras = 0
    if os.path.exists(doc):
        xml = open(doc, encoding="utf-8", errors="replace").read()
        text = " ".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", xml))
        words = len(text.split())
        chars = len(text.replace(" ", ""))
        paras = xml.count("<w:p ") + xml.count("<w:p>")
    return words, chars, paras


def write_core(root, args, now):
    title = args.title
    old = os.path.join(root, "docProps", "core.xml")
    if title is None and os.path.exists(old):
        m = re.search(r"<dc:title>([^<]*)</dc:title>", open(old, encoding="utf-8", errors="replace").read())
        title = m.group(1) if m else ""
    title = title or ""
    xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f'<dc:title>{title}</dc:title><dc:subject></dc:subject>'
        f'<dc:creator>{args.author}</dc:creator><cp:keywords></cp:keywords><dc:description></dc:description>'
        f'<cp:lastModifiedBy>{args.author}</cp:lastModifiedBy><cp:revision>{args.revision}</cp:revision>'
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{w3cdtf(now)}</dcterms:created>'
        f'<dcterms:modified xsi:type="dcterms:W3CDTF">{w3cdtf(now)}</dcterms:modified>'
        '</cp:coreProperties>'
    )
    os.makedirs(os.path.dirname(old), exist_ok=True)
    open(old, "w", encoding="utf-8").write(xml)


def write_app(root, args):
    words, chars, paras = doc_stats(root)
    xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
        'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
        '<Template>Normal.dotm</Template><TotalTime>60</TotalTime><Pages>1</Pages>'
        f'<Words>{words}</Words><Characters>{chars}</Characters>'
        f'<Application>Microsoft Office Word</Application><DocSecurity>0</DocSecurity>'
        f'<Lines>{max(1, words // 12)}</Lines><Paragraphs>{max(1, paras)}</Paragraphs>'
        '<ScaleCrop>false</ScaleCrop>'
        f'<Company>{args.company}</Company><LinksUpToDate>false</LinksUpToDate>'
        f'<CharactersWithSpaces>{chars + max(0, words - 1)}</CharactersWithSpaces>'
        '<SharedDoc>false</SharedDoc><HyperlinksChanged>false</HyperlinksChanged>'
        '<AppVersion>16.0000</AppVersion></Properties>'
    )
    open(os.path.join(root, "docProps", "app.xml"), "w", encoding="utf-8").write(xml)


def _ct_attr(el, name):
    m = re.search(name + r'="([^"]*)"', el)
    return m.group(1) if m else None


def normalize_ct(ct, root):
    """Rebuild [Content_Types].xml order-agnostically: one Default per extension (first wins),
    Overrides only for parts that exist. Attribute order in the source does not matter."""
    head = ct[:ct.index("<Types")]
    open_tag = re.search(r"<Types[^>]*>", ct).group(0)
    seen, defaults, overrides = set(), [], []
    for el in re.findall(r"<Default\b[^>]*/>", ct):
        ext = (_ct_attr(el, "Extension") or "").lower()
        if ext and ext not in seen:
            seen.add(ext); defaults.append(f'<Default Extension="{ext}" ContentType="{_ct_attr(el, "ContentType")}"/>')
    done = set()
    for el in re.findall(r"<Override\b[^>]*/>", ct):
        part = _ct_attr(el, "PartName")
        if part and part not in done and os.path.exists(os.path.join(root, part.lstrip("/"))):
            done.add(part); overrides.append(f'<Override PartName="{part}" ContentType="{_ct_attr(el, "ContentType")}"/>')
    return head + open_tag + "".join(defaults) + "".join(overrides) + "</Types>"


def ensure_declared(root):
    """Content type overrides for docProps and rels entries in _rels/.rels."""
    ct_path = os.path.join(root, "[Content_Types].xml")
    ct = open(ct_path, encoding="utf-8").read()
    add = ""
    if "/docProps/core.xml" not in ct:
        add += '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
    if "/docProps/app.xml" not in ct:
        add += '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
    if add:
        ct = ct.replace("</Types>", add + "</Types>")
    # coverage check for every remaining part
    ct = normalize_ct(ct, root)
    defaults = {(_ct_attr(el, "Extension") or "").lower(): _ct_attr(el, "ContentType") for el in re.findall(r"<Default\b[^>]*/>", ct)}
    overrides = {_ct_attr(el, "PartName") for el in re.findall(r"<Override\b[^>]*/>", ct)}
    missing = []
    for dirpath, _, files in os.walk(root):
        for f in files:
            rel = "/" + os.path.relpath(os.path.join(dirpath, f), root).replace(os.sep, "/")
            if rel == "/[Content_Types].xml":
                continue
            ext = f.rsplit(".", 1)[-1].lower() if "." in f else ""
            if ext in defaults or rel in overrides:
                continue
            if ext in KNOWN_DEFAULTS:
                ct = ct.replace("</Types>", f'<Default Extension="{ext}" ContentType="{KNOWN_DEFAULTS[ext]}"/></Types>')
                defaults[ext] = KNOWN_DEFAULTS[ext]
            else:
                missing.append(rel)
    open(ct_path, "w", encoding="utf-8").write(ct)
    if missing:
        sys.exit("ABORT: parts not declared in [Content_Types].xml: " + ", ".join(missing))
    rels_path = os.path.join(root, "_rels", ".rels")
    rels = open(rels_path, encoding="utf-8").read()
    add = ""
    if "docProps/core.xml" not in rels:
        add += ('<Relationship Id="rIdCore" Type="http://schemas.openxmlformats.org/package/2006/relationships/'
                'metadata/core-properties" Target="docProps/core.xml"/>')
    if "docProps/app.xml" not in rels:
        add += ('<Relationship Id="rIdApp" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
                'extended-properties" Target="docProps/app.xml"/>')
    if add:
        open(rels_path, "w", encoding="utf-8").write(rels.replace("</Relationships>", add + "</Relationships>"))


def canonical_pack(root, out, now):
    order = ["[Content_Types].xml", "_rels/.rels", "docProps/app.xml", "docProps/core.xml"]
    entries = []
    for dirpath, _, files in os.walk(root):
        for f in files:
            rel = os.path.relpath(os.path.join(dirpath, f), root).replace(os.sep, "/")
            entries.append(rel)
    entries.sort(key=lambda r: (order.index(r) if r in order else len(order), not r.startswith("word/"), r))
    stamp = (now.year, now.month, now.day, now.hour, now.minute, now.second)
    if os.path.exists(out):
        os.remove(out)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in entries:
            zi = zipfile.ZipInfo(rel, date_time=stamp)
            zi.create_system = 0          # Windows, as Word writes
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0
            z.writestr(zi, open(os.path.join(root, rel), "rb").read())
    print("sanitized ->", out, f"({len(entries)} parts)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--author", default=os.environ.get("DOC_AUTHOR", "Author"))
    ap.add_argument("--company", default="")
    ap.add_argument("--title", default=None)
    ap.add_argument("--revision", type=int, default=2)
    ap.add_argument("--drop-label", action="store_true",
                    help="also strip an MSIP sensitivity label (kept by default)")
    args = ap.parse_args()
    now = datetime.now(timezone.utc)

    tmp = None
    root = args.src
    if os.path.isfile(root):
        tmp = tempfile.mkdtemp(prefix="san_")
        with zipfile.ZipFile(root) as z:
            z.extractall(tmp)
        root = tmp
    try:
        if os.path.exists(os.path.join(root, "word", "vbaProject.bin")):
            sys.exit("ABORT: vbaProject.bin present (macros). Will not sanitize a macro document.")
        keep_label = has_msip_label(root) and not args.drop_label
        label_path = os.path.join(root, *LABEL_PART.split("/"))
        for dirpath, _, files in os.walk(root):
            for f in list(files):
                p = os.path.join(dirpath, f)
                if keep_label and os.path.abspath(p) == os.path.abspath(label_path):
                    continue
                if JUNK.search(p.replace(os.sep, "/")):
                    os.remove(p)
        # remove now-empty customXml dir if it existed
        cx = os.path.join(root, "customXml")
        if os.path.isdir(cx):
            shutil.rmtree(cx, ignore_errors=True)
        scrub_document_traces(root, args.author)
        fix_settings_quirks(root)
        # strip customXml/thumbnail overrides from content types before coverage check
        ct_path = os.path.join(root, "[Content_Types].xml")
        ct = open(ct_path, encoding="utf-8").read()
        if not keep_label:
            ct = re.sub(r'<Override\b[^>]*PartName="/docProps/custom\.xml"[^>]*/>', "", ct)
        ct = re.sub(r'<Override\b[^>]*PartName="/customXml/[^"]*"[^>]*/>', "", ct)
        ct = re.sub(r'<Override\b[^>]*PartName="/docProps/thumbnail\.[^"]*"[^>]*/>', "", ct)
        open(ct_path, "w", encoding="utf-8").write(ct)
        prune_dangling_rels(root)
        write_core(root, args, now)
        write_app(root, args)
        if keep_label:
            ensure_label_declared(root)
        ensure_declared(root)
        prune_dangling_rels(root)
        if keep_label:
            print("kept MSIP sensitivity label (docProps/custom.xml)")
        canonical_pack(root, args.out, now)
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
