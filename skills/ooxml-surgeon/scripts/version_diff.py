#!/usr/bin/env python3
"""version_diff.py: two versions of a DOCX into a tracked-changes redline, a
per-section change list and draft changelog rows, each change classed as new
scope, removal or revision for the author to confirm (working-protocol: versions for
new scope are reported apart from versions that correct an error).

Engine: scripts/redline.mjs (docxodus, Word-grade compare, offline once
installed). This script then reads the redline's w:ins, w:del and moves,
attributes each to its section heading (numbered as the document numbers it)
and to table rows and columns.

Usage:
  version_diff.py OLD.docx NEW.docx --out DIR [--version V1.3] [--date 2026-11-05]
                  [--author NAME] [--pdf] [--threshold 0.15]

Writes DIR/<NEW>_redline.docx (author and date set on every revision),
DIR/changes.md, DIR/changes.json, DIR/changelog_row.md, and with --pdf the
redline rendered through LibreOffice. The originals are never modified.
The version history or changelog section itself is listed apart, not as a change.
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
HIST = re.compile(r"version (?:history|control)|change ?log|revision history|document (?:history|control)|amendment (?:history|record)", re.I)
SENT = re.compile(r"(?<=[.;:])\s+")


def q(tag):
    return W + tag


def style_map(zf):
    styles = {}
    if "word/styles.xml" not in zf.namelist():
        return styles
    root = ET.fromstring(zf.read("word/styles.xml"))
    for st in root.iter(q("style")):
        sid = st.get(q("styleId"))
        name_el = st.find(q("name"))
        ppr = st.find(q("pPr"))
        based = st.find(q("basedOn"))
        lvl = None
        has_num = False
        if ppr is not None:
            o = ppr.find(q("outlineLvl"))
            if o is not None:
                lvl = int(o.get(q("val")))
            has_num = ppr.find(q("numPr")) is not None
        name = name_el.get(q("val")) if name_el is not None else sid
        m = re.match(r"heading\s*(\d)", name or "", re.I)
        if m and lvl is None:
            lvl = int(m.group(1)) - 1
        styles[sid] = {"name": name, "lvl": lvl, "num": has_num,
                       "based": based.get(q("val")) if based is not None else None}
    for sid, s in styles.items():
        b, hops = s["based"], 0
        while b and b in styles and hops < 10:
            if s["lvl"] is None and styles[b]["lvl"] is not None and not re.match(r"toc", s["name"] or "", re.I):
                s["lvl"] = styles[b]["lvl"]
            s["num"] = s["num"] or styles[b]["num"]
            b, hops = styles[b]["based"], hops + 1
    return styles


def para_parts(p):
    """[(state, text)] in reading order; state is same, ins, del."""
    parts = []

    def runs(node, state):
        for ch in node:
            tag = ch.tag
            if tag in (q("ins"), q("moveTo")):
                runs(ch, "ins")
            elif tag in (q("del"), q("moveFrom")):
                runs(ch, "del")
            elif tag == q("r"):
                txt = []
                for t in ch:
                    if t.tag in (q("t"), q("delText")):
                        txt.append(t.text or "")
                    elif t.tag == q("tab"):
                        txt.append(" ")
                    elif t.tag in (q("br"), q("cr")):
                        txt.append(" ")
                if txt:
                    parts.append((state, "".join(txt)))
            elif tag in (q("hyperlink"), q("smartTag"), q("fldSimple"), q("customXml")):
                runs(ch, state)
            elif tag == q("sdt"):
                c = ch.find(q("sdtContent"))
                if c is not None:
                    runs(c, state)
    runs(p, "same")
    return parts


def mark_state(p):
    rpr = p.find(f"{q('pPr')}/{q('rPr')}")
    if rpr is None:
        return "same"
    if rpr.find(q("ins")) is not None or rpr.find(q("moveTo")) is not None:
        return "ins"
    if rpr.find(q("del")) is not None or rpr.find(q("moveFrom")) is not None:
        return "del"
    return "same"


def texts(parts):
    before = "".join(t for s, t in parts if s != "ins")
    after = "".join(t for s, t in parts if s != "del")
    return before, after


def trim_pair(before, after, limit=220):
    """Keep only the sentences that differ, so a long paragraph reads as its change."""
    if before == after:
        return before, after
    b, a = SENT.split(before), SENT.split(after)
    i = 0
    while i < min(len(b), len(a)) and b[i] == a[i]:
        i += 1
    j = 0
    while j < min(len(b), len(a)) - i and b[-1 - j] == a[-1 - j]:
        j += 1
    b2 = " ".join(b[i:len(b) - j]) or ""
    a2 = " ".join(a[i:len(a) - j]) or ""

    def cut(s):
        return s if len(s) <= limit else s[:limit - 3].rstrip() + "..."
    return cut(b2.strip()), cut(a2.strip())


def walk(doc_root, styles):
    body = doc_root.find(q("body"))
    counters = [0] * 9
    section = {"label": "Front matter", "state": "same", "hist": False}
    changes, sections = [], []

    def heading_info(p):
        ppr = p.find(q("pPr"))
        sid, lvl, numbered = None, None, False
        if ppr is not None:
            ps = ppr.find(q("pStyle"))
            sid = ps.get(q("val")) if ps is not None else None
            o = ppr.find(q("outlineLvl"))
            if o is not None:
                lvl = int(o.get(q("val")))
            numbered = ppr.find(q("numPr")) is not None
        st = styles.get(sid, {})
        if re.match(r"toc|title|subtitle", st.get("name") or "", re.I):
            return None
        if lvl is None:
            lvl = st.get("lvl")
        if lvl is None or lvl > 8:
            return None
        return lvl, numbered or st.get("num", False)

    def record(kind, where, before, after, state):
        b, a = trim_pair(before, after)
        if state == "ins" or (not before.strip() and after.strip()):
            cls = "added"
        elif state == "del" or (before.strip() and not after.strip()):
            cls = "removed"
        else:
            cls = "modified"
        changes.append({"section": section["label"], "sectionState": section["state"], "hist": section["hist"],
                        "where": where, "kind": kind, "change": cls, "before": b, "after": a})

    def do_para(p, where="paragraph"):
        parts = para_parts(p)
        state = mark_state(p)
        if not any(s != "same" for s, _ in parts) and state == "same":
            return
        before, after = texts(parts)
        if not before.strip() and not after.strip():
            return
        if all(s == "ins" for s, _ in parts) and parts:
            state = "ins"
        if all(s == "del" for s, _ in parts) and parts:
            state = "del"
        record("text", where, before, after, state)

    for el in list(body):
        if el.tag == q("p"):
            h = heading_info(el)
            if h is not None:
                lvl, numbered = h
                parts = para_parts(el)
                before, after = texts(parts)
                title = (after or before).strip()
                if not title:
                    continue
                num = ""
                if numbered and not re.match(r"^\d+(\.\d+)*\.?\s", title):
                    counters[lvl] += 1
                    for k in range(lvl + 1, 9):
                        counters[k] = 0
                    num = ".".join(str(c) for c in counters[:lvl + 1] if c) + " "
                hstate = "same"
                if parts and all(s == "ins" for s, _ in parts):
                    hstate = "added"
                elif parts and all(s == "del" for s, _ in parts):
                    hstate = "removed"
                section = {"label": f"{num}{title}", "state": hstate, "hist": bool(HIST.search(title))}
                sections.append(section)
                if any(s != "same" for s, _ in parts) and hstate == "same":
                    record("heading", "heading", before, after, "same")
                continue
            do_para(el)
        elif el.tag == q("tbl"):
            rows = el.findall(q("tr"))
            header = []
            if rows:
                header = [texts(para_parts_cell(c))[1].strip() for c in rows[0].findall(q("tc"))]
            for ri, tr in enumerate(rows):
                cells = tr.findall(q("tc"))
                row_key = texts(para_parts_cell(cells[0]))[1].strip() if cells else f"row {ri}"
                trpr = tr.find(q("trPr"))
                row_state = "same"
                if trpr is not None and trpr.find(q("ins")) is not None:
                    row_state = "ins"
                if trpr is not None and trpr.find(q("del")) is not None:
                    row_state = "del"
                if row_state != "same":
                    vals = [texts(para_parts_cell(c)) for c in cells]
                    before = " | ".join(v[0].strip() for v in vals)
                    after = " | ".join(v[1].strip() for v in vals)
                    record("table row", f"row {row_key or ri}", before if row_state == "del" else "",
                           after if row_state == "ins" else "", row_state)
                    continue
                for ci, tc in enumerate(cells):
                    parts = para_parts_cell(tc)
                    if not any(s != "same" for s, _ in parts):
                        continue
                    before, after = texts(parts)
                    col = header[ci] if ci < len(header) and ri > 0 else f"column {ci + 1}"
                    record("table cell", f"row {row_key or ri}, {col}", before.strip(), after.strip(), "same")
        elif el.tag == q("sdt"):
            c = el.find(q("sdtContent"))
            gal = el.find(f".//{q('docPartGallery')}")
            if gal is not None and "Contents" in (gal.get(q("val")) or ""):
                continue
            if c is not None:
                for p in c.findall(q("p")):
                    do_para(p)
    return changes, sections


def para_parts_cell(tc):
    out = []
    for p in tc.iter(q("p")):
        out += para_parts(p)
        out.append(("same", " "))
    return out


def set_dates(path, date_iso):
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.startswith("word/") and item.filename.endswith(".xml"):
                data = re.sub(rb'w:date="[^"]*"', f'w:date="{date_iso}"'.encode(), data)
            zout.writestr(item, data)
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--out", required=True)
    ap.add_argument("--version", default="")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--author", default=os.environ.get("DOC_AUTHOR", "Author"))
    ap.add_argument("--threshold", default="0.15")
    ap.add_argument("--pdf", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    stem = os.path.splitext(os.path.basename(a.new))[0]
    red = os.path.join(a.out, f"{stem}_redline.docx")
    work = tempfile.mkdtemp(prefix="vd_")
    try:
        old_c, new_c = os.path.join(work, "old.docx"), os.path.join(work, "new.docx")
        shutil.copy(a.old, old_c)
        shutil.copy(a.new, new_c)
        r = subprocess.run(["node", os.path.join(here, "redline.mjs"), old_c, new_c, red,
                            "--author", a.author, "--threshold", a.threshold],
                           capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(red):
            sys.stderr.write(r.stderr[-2000:])
            sys.exit("redline engine failed")
        engine = json.loads([l for l in r.stdout.splitlines() if l.startswith("{")][-1])
    finally:
        shutil.rmtree(work, ignore_errors=True)
    set_dates(red, f"{a.date}T00:00:00Z" if len(a.date) == 10 else a.date)
    with zipfile.ZipFile(red) as zf:
        styles = style_map(zf)
        root = ET.fromstring(zf.read("word/document.xml"))
    changes, sections = walk(root, styles)

    body_changes = [c for c in changes if not c["hist"]]
    hist_changes = [c for c in changes if c["hist"]]
    by_sec = {}
    for c in body_changes:
        by_sec.setdefault(c["section"], []).append(c)

    def klass(sec, items):
        st = items[0]["sectionState"]
        if st == "added":
            return "New scope"
        if st == "removed":
            return "Removal"
        if all(i["change"] == "added" for i in items):
            return "Addition: confirm new scope or rework"
        return "Revision: confirm new scope or rework"

    md = [f"# Changes {os.path.basename(a.old)} to {os.path.basename(a.new)}", "",
          f"Engine revisions: {engine.get('revisions')} {json.dumps(engine.get('byType', {}))}; "
          f"attributed changes: {len(body_changes)} in {len(by_sec)} sections"
          + (f"; version history edits listed apart: {len(hist_changes)}" if hist_changes else ""), "",
          "| Section | Class | Where | Change | Before | After |", "|---|---|---|---|---|---|"]
    esc = lambda s: (s or "").replace("|", "/").replace("\n", " ")
    for sec, items in by_sec.items():
        k = klass(sec, items)
        if items[0]["sectionState"] in ("added", "removed"):
            md.append(f"| {esc(sec)} | {k} | whole section | {items[0]['sectionState']} | | |")
            continue
        for c in items:
            md.append(f"| {esc(sec)} | {k} | {esc(c['where'])} | {c['change']} | {esc(c['before'])} | {esc(c['after'])} |")
    if hist_changes:
        md += ["", "Version history edits (not counted as changes):", ""]
        md += [f"- {esc(c['where'])}: {esc(c['after'] or c['before'])}" for c in hist_changes]
    with open(os.path.join(a.out, "changes.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    with open(os.path.join(a.out, "changes.json"), "w", encoding="utf-8") as f:
        json.dump({"engine": engine, "changes": changes, "sections": [s["label"] for s in sections]},
                  f, indent=2, ensure_ascii=False)

    def secnum(label):
        m = re.match(r"^(\d+(?:\.\d+)*)\.?\s", label)
        return m.group(1) if m else label
    secs = ", ".join(secnum(s) for s in by_sec)
    summary = []
    for sec, items in by_sec.items():
        st = items[0]["sectionState"]
        name = re.sub(r"^\d+(?:\.\d+)*\.?\s", "", sec)
        if st == "added":
            summary.append(f"{name} added")
        elif st == "removed":
            summary.append(f"{name} removed")
        else:
            summary.append(f"{name} revised")
    row = f"| {a.version} | {a.date} | {secs} | {'; '.join(summary)} | {a.author} |"
    with open(os.path.join(a.out, "changelog_row.md"), "w", encoding="utf-8") as f:
        f.write("Draft row; rewrite the Change cell in the document's register from changes.md before use.\n\n" + row + "\n")
    print(f"redline: {red}")
    print(f"changes: {len(body_changes)} in {len(by_sec)} sections; classes: "
          + ", ".join(sorted({klass(s, i) for s, i in by_sec.items()})))
    print("draft changelog row: " + row)
    if a.pdf:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", a.out, red],
                       capture_output=True, timeout=300)
        pdf = os.path.splitext(red)[0] + ".pdf"
        print(f"redline pdf: {pdf if os.path.exists(pdf) else 'conversion failed'}")


if __name__ == "__main__":
    main()
