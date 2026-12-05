#!/usr/bin/env python3
"""Post-fix for docx-js output (spacing rules, ids, bookmarks, border order, field runs). Usage: postfix.py unpacked_dir [--toc]
- lineRule auto on every w:spacing with w:line and no rule
- unique wp:docPr ids across all parts
- bookmark ids paired and renumbered
- w:pBdr children ordered top, left, bottom, right, between, bar
- runs holding w:fldChar / w:instrText split so each field part has its own run
- optional: wrap prefilled TOC paragraphs (styles TOC1/TOC2) in a live TOC field
"""
import sys, os, glob, copy
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
WP = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
q = lambda t: '{%s}%s' % (W, t)

def parts(root):
    ps = [os.path.join(root, 'word', 'document.xml')]
    ps += sorted(glob.glob(os.path.join(root, 'word', 'header*.xml')))
    ps += sorted(glob.glob(os.path.join(root, 'word', 'footer*.xml')))
    ps.append(os.path.join(root, 'word', 'styles.xml'))
    return [p for p in ps if os.path.exists(p)]

def main(root, toc):
    docpr = 1; stats = {'lineRule': 0, 'docPr': 0, 'bm': 0, 'pBdr': 0, 'fld': 0, 'toc': 0}
    for p in parts(root):
        tree = etree.parse(p); r = tree.getroot()
        for sp in r.iter(q('spacing')):
            if sp.get(q('line')) is not None and sp.get(q('lineRule')) is None:
                sp.set(q('lineRule'), 'auto'); stats['lineRule'] += 1
        for d in r.iter('{%s}docPr' % WP):
            d.set('id', str(docpr)); docpr += 1; stats['docPr'] += 1
        order = ['top', 'left', 'bottom', 'right', 'between', 'bar']
        for pb in r.iter(q('pBdr')):
            kids = list(pb)
            kids.sort(key=lambda e: order.index(etree.QName(e).localname) if etree.QName(e).localname in order else 99)
            for k in kids: pb.remove(k)
            for k in kids: pb.append(k)
            stats['pBdr'] += 1
        # split field runs
        for run in list(r.iter(q('r'))):
            kids = [k for k in run if etree.QName(k).localname != 'rPr']
            if len(kids) > 1 and any(etree.QName(k).localname in ('fldChar', 'instrText') for k in kids):
                rpr = run.find(q('rPr')); parent = run.getparent(); idx = parent.index(run)
                for i, k in enumerate(kids):
                    nr = etree.Element(q('r'))
                    if rpr is not None: nr.append(copy.deepcopy(rpr))
                    nr.append(k)
                    parent.insert(idx + 1 + i, nr)
                parent.remove(run); stats['fld'] += 1
        if p.endswith('document.xml'):
            # bookmarks: pair by name order, renumber ids
            starts = list(r.iter(q('bookmarkStart'))); ends = {e.get(q('id')): e for e in r.iter(q('bookmarkEnd'))}
            n = 0
            for s in starts:
                old = s.get(q('id')); e = ends.get(old)
                n += 1; s.set(q('id'), str(n))
                if e is not None: e.set(q('id'), str(n))
                stats['bm'] += 1
            if toc:
                body = r.find(q('body'))
                tocps = [pp for pp in body.iter(q('p')) if (pp.find(q('pPr')) is not None and pp.find(q('pPr')).find(q('pStyle')) is not None and pp.find(q('pPr')).find(q('pStyle')).get(q('val')) in ('TOC1', 'TOC2'))]
                if tocps and not any(x.get(q('fldCharType')) == 'begin' for x in tocps[0].iter(q('fldChar'))):
                    def fr(kind=None, instr=None):
                        rr = etree.Element(q('r'))
                        if kind:
                            fc = etree.SubElement(rr, q('fldChar')); fc.set(q('fldCharType'), kind)
                        else:
                            it = etree.SubElement(rr, q('instrText')); it.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); it.text = instr
                        return rr
                    first, last = tocps[0], tocps[-1]
                    ppr = first.find(q('pPr')); pos = list(first).index(ppr) + 1
                    for i, el in enumerate([fr('begin'), fr(instr=' TOC \\o "1-1" \\h \\z \\u '), fr('separate')]):
                        first.insert(pos + i, el)
                    last.append(fr('end')); stats['toc'] = len(tocps)
        tree.write(p, xml_declaration=True, encoding='UTF-8', standalone=True)
    print('postfix', stats)

if __name__ == '__main__':
    main(sys.argv[1], '--toc' in sys.argv)
