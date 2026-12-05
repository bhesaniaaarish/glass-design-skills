#!/usr/bin/env python3
"""doc_gate.py: mechanical pre-delivery gate for documents, decks and notes.

Turns recurring review corrections (content hygiene, brand rules, sample
correctness) into checks that fire on their own. Reads only the
text a reader sees, so XML attributes, field codes and file names never
false-flag. Code samples are excluded from prose checks and parsed instead.

Inputs: .docx/.dotx, .pptx/.potx, .pdf, .md/.txt/.html, or an unpacked
DOCX or PPTX directory.

Hard fail (exit 1):
  dash        figure, en and em dashes (U+2012 to U+2015), anywhere
  unverified  the literal tag [unverified]
  banned      banned words and phrases
  emoji       pictographic emoji
  selfref     the document talking about itself or narrating (this document,
              the table below, as shown in, we will, let me, as an AI);
              confidentiality and copyright notice paragraphs are exempt
  citation    citation tags such as [R1] or (R2)
  heading     References, Bibliography, Sources, Design principles, Scope
  brand       --brand NAME: any text in a page header (logo only); each
              --forbid TEXT: that text anywhere (another brand's name)
  srccol      --brand: a Source column in a table header row
  patch       --source: styles.xml not byte identical (unless --house-style),
              MSIP sensitivity label lost or undeclared
  sample      --api: XML or JSON sample that does not parse, reqMsgId that
              matches no msgId, project tokens listed in --canon FILE (JSON list
              of [regex, reason])
Warn (exit 0): bare word unverified, numeric citations [n], Additionally,
  Moreover, Furthermore, Notably, Importantly openers, summary closers,
  hedging pairs, document plus version mentions (TSD V1.2), dingbats,
  Source column without --brand.

Usage:
  doc_gate.py FILE [--brand NAME] [--forbid TEXT ...] [--api] [--canon FILE] [--source ORIGINAL.docx]
              [--house-style] [--allow PHRASE ...] [--quiet]
"""
import argparse
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DML = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
PML = "{http://schemas.openxmlformats.org/presentationml/2006/main}"

MONO = re.compile(r"consolas|courier|mono|menlo|monaco|source code|fira code|lucida console", re.I)
CODE_STYLE = re.compile(r"code|source|html|mono|consolas|preformatted", re.I)
HEAD_STYLE = re.compile(r"^(heading|title|subtitle)", re.I)

DASH = re.compile("[‒–—―]")
UNVER_TAG = re.compile(r"\[\s*unverified\s*\]", re.I)
UNVER_WORD = re.compile(r"\bunverified\b", re.I)
BANNED = re.compile(
    r"\b(certainly|delv(?:e|es|ed|ing)|leverag(?:e|es|ed|ing)|robust(?:ly|ness)?|seamless(?:ly)?)\b"
    r"|\bit['’]?s worth noting|\bit is worth noting|\bin conclusion\b|\bi hope this helps\b|\bgreat question\b",
    re.I)
EMOJI = re.compile("[\U0001F000-\U0001FAFF️]")
DINGBAT = re.compile("[☀-➿⭐⭕]")
SELFREF = re.compile(
    r"\b(?:this|the present) (?:document|note|section|paper|report|deck|specification|chapter|annexure|appendix)\b"
    r"|\bthe (?:table|figure|diagram|section|list|steps?) (?:below|above)\b"
    r"|\bthe following (?:table|figure|diagram|section|list)\b"
    r"|\bas (?:shown|described|illustrated|mentioned|discussed|noted) (?:in|above|below|earlier|previously)\b"
    r"|\b(?:described|shown|listed|illustrated|given|outlined|explained) (?:below|above)\b"
    r"|\bin this (?:document|note|section|paper|report|deck|chapter)\b"
    r"|\bwe will\b|\blet['’]?s\b|\blet (?:me|us)\b|\bas an ai\b"
    r"|\bI (?:have|will|would|think|believe|recommend)\b", re.I)
NOTICE = re.compile(r"confidential|proprietary|intended (?:solely|only)|unauthori[sz]ed|disclos|copyright|"
                    r"all rights reserved|trademark", re.I)
NARRATION = re.compile(r"^\s*(?:here is|here's|here are|below is|below are)\b", re.I)
CITE_TAG = re.compile(r"[\[(]\s*R\d+\s*[\])]")
CITE_NUM = re.compile(r"\[\d{1,3}(?:\s*[,-]\s*\d{1,3})*\]")
HEADING_BANNED = re.compile(
    r"^\s*(?:\d+(?:\.\d+)*\.?\s+)?(?:references?|bibliography|sources|design principles|"
    r"scope|scope and out of scope|in scope|out of scope)\s*$", re.I)
OPENER = re.compile(r"^\s*(?:additionally|moreover|furthermore|notably|importantly)\b", re.I)
CLOSER = re.compile(r"^\s*(?:in summary|to summari[sz]e|overall,|to conclude)\b", re.I)
HEDGE = re.compile(r"\b(?:may potentially|could possibly|might possibly|it is generally the case)\b", re.I)
DOCVER = re.compile(r"\b(?:TSD|BRD|SOP|FAQ)\s*(?:V|v|version\s*)\d")
CANON_FAIL = []  # filled from --canon FILE: [[regex, reason], ...]
FORBID = []  # filled from --forbid TEXT


class Para:
    __slots__ = ("text", "where", "style", "mono", "header_row", "in_header", "heading", "table")

    def __init__(self, text, where, style="", mono=False, header_row=False, in_header=False,
                 heading=False, table=False):
        self.text, self.where, self.style, self.mono = text, where, style, mono
        self.header_row, self.in_header, self.heading, self.table = header_row, in_header, heading, table


# ----------------------------------------------------------------- extraction

def _parent_map(root):
    return {c: p for p in root.iter() for c in p}


def _nearest(el, parents, tag):
    while el is not None:
        el = parents.get(el)
        if el is not None and el.tag == tag:
            return el
    return None


def _docx_parts(root_dir):
    wdir = os.path.join(root_dir, "word")
    names = []
    for f in sorted(os.listdir(wdir)):
        m = re.match(r"^(document|header\d*|footer\d*|footnotes|endnotes)\.xml$", f)
        if m:
            names.append(f)
    names.sort(key=lambda n: (0 if n == "document.xml" else 1, n))
    return [(n, os.path.join(wdir, n)) for n in names]


def extract_docx(root_dir):
    paras = []
    for name, path in _docx_parts(root_dir):
        tree = ET.parse(path)
        root = tree.getroot()
        parents = _parent_map(root)
        order, texts, fonts = [], {}, {}
        for el in root.iter():
            if el.tag == W + "p":
                order.append(el)
                texts[el] = []
                fonts[el] = []
            elif el.tag in (W + "t", W + "tab", W + "br", W + "cr"):
                p = _nearest(el, parents, W + "p")
                if p is None:
                    continue
                if el.tag == W + "t":
                    texts[p].append(el.text or "")
                    r = parents.get(el)
                    rpr = r.find(W + "rPr") if r is not None else None
                    rf = rpr.find(W + "rFonts") if rpr is not None else None
                    face = ""
                    if rf is not None:
                        face = rf.get(W + "ascii") or rf.get(W + "hAnsi") or ""
                    if (el.text or "").strip():
                        fonts[p].append(face)
                else:
                    texts[p].append("\t" if el.tag == W + "tab" else "\n")
        for i, p in enumerate(order, 1):
            text = "".join(texts[p])
            if not text.strip():
                continue
            ppr = p.find(W + "pPr")
            style = ""
            outline = False
            if ppr is not None:
                ps = ppr.find(W + "pStyle")
                style = ps.get(W + "val", "") if ps is not None else ""
                outline = ppr.find(W + "outlineLvl") is not None
            faces = fonts[p]
            mono = bool(faces) and all(MONO.search(f or "") for f in faces)
            mono = mono or bool(CODE_STYLE.search(style))
            tr = _nearest(p, parents, W + "tr")
            header_row = False
            table = tr is not None
            if tr is not None:
                trpr = tr.find(W + "trPr")
                if trpr is not None and trpr.find(W + "tblHeader") is not None:
                    header_row = True
                tbl = parents.get(tr)
                if tbl is not None:
                    rows = [c for c in tbl if c.tag == W + "tr"]
                    header_row = header_row or (rows and rows[0] is tr)
            heading = bool(HEAD_STYLE.search(style)) or outline
            paras.append(Para(text, f"{name} p{i}", style, mono, header_row,
                              name.startswith("header"), heading, table))
    return paras


def extract_pptx(root_dir):
    paras = []
    sdir = os.path.join(root_dir, "ppt", "slides")
    files = [f for f in os.listdir(sdir) if re.match(r"slide\d+\.xml$", f)]
    files.sort(key=lambda f: int(re.findall(r"\d+", f)[0]))
    for f in files:
        root = ET.parse(os.path.join(sdir, f)).getroot()
        n = re.findall(r"\d+", f)[0]
        for sp in root.iter(PML + "sp"):
            is_title = False
            for ph in sp.iter(PML + "ph"):
                if ph.get("type") in ("title", "ctrTitle"):
                    is_title = True
            for p in sp.iter(DML + "p"):
                text = "".join((t.text or "") for t in p.iter(DML + "t"))
                if not text.strip():
                    continue
                faces = []
                for r in p.iter(DML + "r"):
                    rpr = r.find(DML + "rPr")
                    latin = rpr.find(DML + "latin") if rpr is not None else None
                    faces.append(latin.get("typeface", "") if latin is not None else "")
                mono = bool(faces) and all(MONO.search(x or "") for x in faces)
                paras.append(Para(text, f"slide {n}", "", mono, False, False, is_title, False))
        for gf in root.iter(DML + "tbl"):
            rows = list(gf.iter(DML + "tr"))
            for ri, tr in enumerate(rows):
                for tc in tr.iter(DML + "tc"):
                    text = "".join((t.text or "") for t in tc.iter(DML + "t"))
                    if text.strip():
                        paras.append(Para(text, f"slide {n} table", "", False, ri == 0, False, False, True))
    return paras


def extract_pdf(path):
    try:
        out = subprocess.run(["pdftotext", "-enc", "UTF-8", path, "-"], capture_output=True, check=True).stdout
        raw = out.decode("utf-8", "replace")
    except (OSError, subprocess.CalledProcessError):
        from pypdf import PdfReader
        raw = "\f".join((pg.extract_text() or "") for pg in PdfReader(path).pages)
    paras = []
    for pno, page in enumerate(raw.split("\f"), 1):
        block = []
        for line in page.split("\n") + [""]:
            if line.strip():
                block.append(line.strip())
                continue
            if block:
                joined = " ".join(block)
                head = len(block) == 1 and len(joined.split()) <= 6
                paras.append(Para(joined, f"page {pno}", heading=head))
                block = []
    return paras


def extract_text_lines(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    ext = os.path.splitext(path)[1].lower()
    paras, blocks = [], []
    if ext in (".html", ".htm"):
        raw = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", raw)
        raw = re.sub(r"(?is)<pre\b[^>]*>(.*?)</pre>", lambda m: "\n```\n" + m.group(1) + "\n```\n", raw)
        raw = re.sub(r"(?i)<h[1-6][^>]*>", "\n# ", raw)
        raw = re.sub(r"(?i)</(p|div|li|tr|h[1-6]|table|section)>|<br\s*/?>", "\n", raw)
        raw = html.unescape(re.sub(r"<[^>]+>", "", raw))
    in_code, lang, code, prev_table = False, "", [], False
    for ln, line in enumerate(raw.split("\n"), 1):
        s = line.strip()
        if s.startswith("```"):
            if in_code:
                blocks.append((lang, code, ln))
                in_code, code = False, []
            else:
                in_code, lang = True, s[3:].strip().lower()
            continue
        if in_code:
            code.append(line)
            paras.append(Para(line, f"line {ln}", mono=True))
            continue
        if not s:
            prev_table = False
            continue
        is_table = s.startswith("|")
        if is_table and re.match(r"^\|?\s*:?-{2,}", s):
            continue
        heading = s.startswith("#")
        text = s.lstrip("#").strip() if heading else s
        if is_table:
            cells = [c.strip() for c in s.strip("|").split("|")]
            for c in cells:
                if c:
                    paras.append(Para(c, f"line {ln}", header_row=not prev_table, table=True))
            prev_table = True
            continue
        prev_table = False
        paras.append(Para(text, f"line {ln}", heading=heading))
    return paras, blocks


# ----------------------------------------------------------------- code samples

def docx_code_blocks(paras):
    """Group consecutive monospace paragraphs into sample blocks."""
    blocks, cur, last_part, last_idx = [], [], None, None
    for p in paras:
        part, idx = p.where.rsplit(" p", 1) if " p" in p.where else (p.where, "0")
        idx = int(idx) if idx.isdigit() else 0
        contiguous = cur and part == last_part and idx - last_idx <= 2
        if p.mono:
            if cur and not contiguous:
                blocks.append(("", [x.text for x in cur], cur[0].where))
                cur = []
            cur.append(p)
            last_part, last_idx = part, idx
        elif cur:
            blocks.append(("", [x.text for x in cur], cur[0].where))
            cur = []
    if cur:
        blocks.append(("", [x.text for x in cur], cur[0].where))
    return blocks


def _clean_sample(lines):
    out = []
    for raw in lines:
        for line in raw.split("\n"):
            s = line.strip()
            if not s or s.startswith("#") or s.startswith("<?xml"):
                continue
            line = re.sub(r"(>)\s+#\s.*$", r"\1", line)
            out.append(line)
    return out


def check_samples(blocks, report):
    msg_ids, req_ids, org_ids = set(), [], {}
    parsed = 0
    for bno, (lang, lines, where) in enumerate(blocks, 1):
        body = _clean_sample(lines)
        start = next((i for i, l in enumerate(body) if l.lstrip()[:1] in ("<", "{", "[")), None)
        if start is None:
            continue
        body = body[start:]
        first = body[0].lstrip()[:1]
        text = "\n".join(body)
        if first == "<" or lang == "xml":
            prefixes = set(re.findall(r"</?\s*([A-Za-z_][\w.\-]*):[A-Za-z_]", text))
            prefixes |= set(re.findall(r"\s([A-Za-z_][\w.\-]*):[A-Za-z_][\w.\-]*\s*=", text))
            prefixes -= {"xmlns", "xml"}
            decl = " ".join(f'xmlns:{p}="urn:gate:{p}"' for p in sorted(prefixes))
            wrapped = f"<gate_root {decl}>\n{text}\n</gate_root>"
            try:
                root = ET.fromstring(wrapped)
            except ET.ParseError as e:
                line = e.position[0] - 1 if e.position else 0
                hint = body[line - 1].strip()[:70] if 0 < line <= len(body) else body[0].strip()[:70]
                report.fail("sample", where, f"XML sample {bno} does not parse ({e.msg}) near: {hint}")
                continue
            parsed += 1
            for el in root.iter():
                local = el.tag.split("}")[-1]
                for k, v in el.attrib.items():
                    kl = k.split("}")[-1]
                    if kl.lower() == "msgid":
                        msg_ids.add(v)
                    elif kl.lower() == "reqmsgid":
                        req_ids.append((v, where))
                    elif kl.lower() == "orgid":
                        org_ids[v] = org_ids.get(v, 0) + 1
        elif first in "{[":
            try:
                json.loads(text)
                parsed += 1
            except ValueError as e:
                report.fail("sample", where, f"JSON sample {bno} does not parse ({e})")
    for v, where in req_ids:
        if v not in msg_ids:
            report.fail("sample", where, f"reqMsgId {v} matches no msgId in the samples")
    report.info(f"samples parsed: {parsed}")
    if org_ids:
        report.info("distinct orgIds (one per role expected): " +
                    ", ".join(f"{k} x{v}" for k, v in sorted(org_ids.items())))


# ----------------------------------------------------------------- package checks

def _read_part(src, name):
    if os.path.isdir(src):
        p = os.path.join(src, *name.split("/"))
        return open(p, "rb").read() if os.path.exists(p) else None
    with zipfile.ZipFile(src) as z:
        return z.read(name) if name in z.namelist() else None


def check_patch(out, source, house_style, report):
    s_styles, o_styles = _read_part(source, "word/styles.xml"), _read_part(out, "word/styles.xml")
    if not house_style and s_styles is not None:
        if o_styles is None or hashlib.sha256(s_styles).digest() != hashlib.sha256(o_styles).digest():
            report.fail("patch", "word/styles.xml", "styles.xml differs from the source (scoped patch must keep it byte identical)")
    s_custom = _read_part(source, "docProps/custom.xml")
    if s_custom and b"MSIP_Label_" in s_custom:
        names = set(re.findall(rb'name="(MSIP_Label_[^"]+)"', s_custom))
        o_custom = _read_part(out, "docProps/custom.xml") or b""
        missing = names - set(re.findall(rb'name="(MSIP_Label_[^"]+)"', o_custom))
        if missing:
            report.fail("patch", "docProps/custom.xml", f"MSIP sensitivity label lost ({len(missing)} properties missing)")
        ct = (_read_part(out, "[Content_Types].xml") or b"").decode("utf-8", "replace")
        rels = (_read_part(out, "_rels/.rels") or b"").decode("utf-8", "replace")
        if "/docProps/custom.xml" not in ct or "docProps/custom.xml" not in rels:
            report.fail("patch", "docProps/custom.xml", "label part not declared (content type override or package relationship missing)")
    for label, f in (("source", source), ("output", out)):
        doc = (_read_part(f, "word/document.xml") or b"").decode("utf-8", "replace")
        report.info(f"{label}: {doc.count('<w:p ') + doc.count('<w:p>')} paragraphs, "
                    f"{doc.count('<w:tbl>') + doc.count('<w:tbl ')} tables in word/document.xml")


# ----------------------------------------------------------------- report

class Report:
    def __init__(self, allow, quiet):
        self.fails, self.warns, self.infos = [], [], []
        self.allow = [a.lower() for a in allow]
        self.quiet = quiet

    def _allowed(self, excerpt):
        e = excerpt.lower()
        return any(a in e for a in self.allow)

    def fail(self, rule, where, excerpt):
        if not self._allowed(excerpt):
            self.fails.append((rule, where, excerpt))

    def warn(self, rule, where, excerpt):
        if not self._allowed(excerpt):
            self.warns.append((rule, where, excerpt))

    def info(self, msg):
        self.infos.append(msg)


def ctx(text, m, width=40):
    a, b = max(0, m.start() - width), min(len(text), m.end() + width)
    return text[a:b].replace("\n", " ").replace("\t", " ").strip()


def run_text_checks(paras, brand, api, report):
    for p in paras:
        t = p.text
        for m in DASH.finditer(t):
            report.fail("dash", p.where, ctx(t, m))
        for m in UNVER_TAG.finditer(t):
            report.fail("unverified", p.where, ctx(t, m))
        for m in EMOJI.finditer(t):
            report.fail("emoji", p.where, ctx(t, m))
        for m in DINGBAT.finditer(t):
            report.warn("dingbat", p.where, ctx(t, m))
        for rx in FORBID:
            for m in rx.finditer(t):
                report.fail("brand", p.where, f"forbidden name for this brand: {ctx(t, m)}")
        if brand and p.in_header:
            report.fail("brand", p.where, f"header carries text (logo only): {t.strip()[:60]}")
        if api:
            for rx, why in CANON_FAIL:
                for m in rx.finditer(t):
                    report.fail("sample", p.where, f"{why}: {ctx(t, m)}")
        if p.mono:
            continue
        for m in BANNED.finditer(t):
            report.fail("banned", p.where, ctx(t, m))
        if not NOTICE.search(t):
            for m in SELFREF.finditer(t):
                report.fail("selfref", p.where, ctx(t, m))
            if NARRATION.search(t):
                report.warn("narration", p.where, t.strip()[:60])
        for m in CITE_TAG.finditer(t):
            report.fail("citation", p.where, ctx(t, m))
        for m in CITE_NUM.finditer(t):
            report.warn("citation", p.where, ctx(t, m))
        if not UNVER_TAG.search(t):
            for m in UNVER_WORD.finditer(t):
                report.warn("unverified", p.where, ctx(t, m))
        if (p.heading or not p.table) and HEADING_BANNED.match(t.strip()) and (p.heading or len(t.split()) <= 6):
            report.fail("heading", p.where, f"banned section heading: {t.strip()}")
        if p.header_row and t.strip().lower() == "source":
            (report.fail if brand else report.warn)("srccol", p.where, "Source column in a table")
        if OPENER.search(t):
            report.warn("opener", p.where, t.strip()[:60])
        if CLOSER.search(t):
            report.warn("closer", p.where, t.strip()[:60])
        for m in HEDGE.finditer(t):
            report.warn("hedge", p.where, ctx(t, m))
        for m in DOCVER.finditer(t):
            report.warn("docref", p.where, f"source document named with a version: {ctx(t, m)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--brand", help="brand name: header text and Source column rules apply")
    ap.add_argument("--forbid", action="append", default=[], help="text that must not appear (another brand's name)")
    ap.add_argument("--canon", help="JSON list of [regex, reason] pairs for retired or misspelt project tokens")
    ap.add_argument("--api", action="store_true")
    ap.add_argument("--source")
    ap.add_argument("--house-style", action="store_true",
                    help="house style ran on purpose (skeleton or plain document); skip the styles.xml identity check")
    ap.add_argument("--allow", action="append", default=[], help="suppress hits whose excerpt contains PHRASE")
    ap.add_argument("--quiet", action="store_true", help="print FAIL lines and the result only")
    a = ap.parse_args()
    for t in a.forbid:
        FORBID.append(re.compile(re.escape(t), re.I))
    if a.canon:
        for rx, why in json.load(open(a.canon)):
            CANON_FAIL.append((re.compile(rx), why))

    src = a.file
    if not os.path.exists(src):
        sys.exit(f"doc_gate: no such file: {src}")
    report = Report(a.allow, a.quiet)
    ext = os.path.splitext(src)[1].lower()
    tmp = None
    blocks = []
    try:
        root = src
        kind = ext.lstrip(".") or "dir"
        if os.path.isfile(src) and ext in (".docx", ".dotx", ".docm", ".pptx", ".potx"):
            tmp = tempfile.mkdtemp(prefix="gate_")
            with zipfile.ZipFile(src) as z:
                z.extractall(tmp)
            root = tmp
        if os.path.isdir(root) and os.path.isdir(os.path.join(root, "word")):
            kind = "docx"
            paras = extract_docx(root)
            if a.api:
                blocks = docx_code_blocks(paras)
        elif os.path.isdir(root) and os.path.isdir(os.path.join(root, "ppt")):
            kind = "pptx"
            paras = extract_pptx(root)
        elif ext == ".pdf":
            paras = extract_pdf(src)
        elif ext in (".md", ".markdown", ".txt", ".html", ".htm"):
            paras, fenced = extract_text_lines(src)
            blocks = [(lang, code, f"line {ln}") for lang, code, ln in fenced] if a.api else []
        else:
            sys.exit(f"doc_gate: unsupported input {src}")

        run_text_checks(paras, a.brand, a.api, report)
        if a.api:
            check_samples(blocks, report)
        if a.source:
            if kind != "docx":
                report.info("--source applies to DOCX outputs only; skipped")
            else:
                check_patch(root, a.source, a.house_style, report)
    finally:
        if tmp:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)

    print(f"doc_gate: {src} ({kind}, {len(paras)} text blocks)")
    for rule, where, ex in report.fails:
        print(f"FAIL [{rule}] {where}: {ex}")
    if not a.quiet:
        for rule, where, ex in report.warns:
            print(f"WARN [{rule}] {where}: {ex}")
        for msg in report.infos:
            print(f"INFO {msg}")
    if report.fails:
        print(f"RESULT: FAIL ({len(report.fails)} hard, {len(report.warns)} warnings)")
        sys.exit(1)
    print(f"RESULT: CLEAN ({len(report.warns)} warnings)")


if __name__ == "__main__":
    main()
