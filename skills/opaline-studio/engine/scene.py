"""Read a finished page back as plain parts (shapes, wires, words, charts, tables), so every other format draws the same page with its own native objects."""
import colorsys, math, re
from pptx.oxml.ns import qn
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'; CH = 'http://schemas.openxmlformats.org/drawingml/2006/chart'; a_ = lambda t: f'{{{A}}}{t}'; c_ = lambda t: f'{{{CH}}}{t}'
IN = 914400


class Reader:
    def __init__(s, T): s.P, s.D = T['scheme'], T['dark']; s.map = dict(tx1='lt1', bg1='dk1', tx2='lt2', bg2='dk2') if s.D else dict(tx1='dk1', bg1='lt1', tx2='dk2', bg2='lt2')
    # ---- colour
    def colour(s, e):
        """(hex, alpha 0 to 1) from a colour element, with Office's own brightness and saturation maths."""
        v = e.get('val'); hx = s.P[s.map.get(v, v)] if e.tag == a_('schemeClr') else v; al = 1.0; r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)); h, l, q = colorsys.rgb_to_hls(r, g, b)
        for m in e:
            n = m.tag.split('}')[1]; k = int(m.get('val')) / 100000
            if n == 'alpha': al = k
            elif n == 'lumMod': l *= k
            elif n == 'lumOff': l += k
            elif n == 'satMod': q = min(1, q * k)
        r, g, b = colorsys.hls_to_rgb(h, min(1, max(0, l)), q); return '%02X%02X%02X' % tuple(round(255 * v) for v in (r, g, b)), al
    def paint(s, p):
        """None, ('solid', hex, a) or ('grad', [(pos, hex, a)], angle) for a parent that holds a fill."""
        for e in p:
            n = e.tag.split('}')[-1]
            if n == 'solidFill': return ('solid', *s.colour(e[0]))
            if n == 'gradFill' and (pt := e.find(a_('path'))) is not None:   # round light: ('grad', stops, 0, (centre across, centre down))
                r = pt.find(a_('fillToRect')); at = lambda k: int(r.get(k, 0)) / 100000 if r is not None else .5; return ('grad', [(int(g.get('pos')) / 100000, *s.colour(g[0])) for g in e.find(a_('gsLst'))], 0, ((at('l') + 1 - at('r')) / 2, (at('t') + 1 - at('b')) / 2))
            if n == 'gradFill': ln = e.find(a_('lin')); return ('grad', [(int(g.get('pos')) / 100000, *s.colour(g[0])) for g in e.find(a_('gsLst'))], int(ln.get('ang')) / 60000 if ln is not None else 0)
            if n == 'noFill': return None
        return None
    def stroke(s, ln):
        if ln is None: return None
        f = s.paint(ln)
        if not f: return None
        d = ln.find(a_('prstDash')); return dict(c=f[1], a=f[2], w=int(ln.get('w', 9525)) / 12700, dash=d.get('val') if d is not None else None, head=ln.find(a_('tailEnd')) is not None)
    # ---- outline
    def outline(s, sp, w, h):
        """Paths in inches from the part's top left corner: lists of ('M', x, y), ('L', x, y), ('C', x1, y1, x2, y2, x, y), ('Z',)."""
        g = sp.find(a_('custGeom'))
        if g is not None: return s._cust(g, w, h), 'custom'
        g = sp.find(a_('prstGeom')); n = g.get('prst'); adj = {q.get('name'): int(q.get('fmla').split()[1]) for q in g.iter(a_('gd'))}; m = min(w, h); k = .5523
        def rr(r1, r2):
            q = [('M', r1, 0), ('L', w - r1, 0)] + ([('C', w - r1 + r1 * k, 0, w, r1 - r1 * k, w, r1)] if r1 else []) + [('L', w, h - r2)] + ([('C', w, h - r2 + r2 * k, w - r2 + r2 * k, h, w - r2, h)] if r2 else []) + [('L', r2, h)] + ([('C', r2 - r2 * k, h, 0, h - r2 + r2 * k, 0, h - r2)] if r2 else []) + [('L', 0, r1)] + ([('C', 0, r1 - r1 * k, r1 - r1 * k, 0, r1, 0)] if r1 else []); return [q + [('Z',)]]
        if n == 'rect': return rr(0, 0), 'rect'
        if n == 'roundRect': return rr(*[m * min(50000, adj.get('adj', 16667)) / 100000] * 2), 'round'
        if n == 'round2SameRect': return rr(m * adj.get('adj1', 16667) / 100000, m * adj.get('adj2', 0) / 100000), 'custom'
        if n == 'ellipse': x, y = w / 2, h / 2; return [[('M', 0, y), ('C', 0, y - y * k, x - x * k, 0, x, 0), ('C', x + x * k, 0, w, y - y * k, w, y), ('C', w, y + y * k, x + x * k, h, x, h), ('C', x - x * k, h, 0, y + y * k, 0, y), ('Z',)]], 'ellipse'
        if n == 'diamond': return [[('M', w / 2, 0), ('L', w, h / 2), ('L', w / 2, h), ('L', 0, h / 2), ('Z',)]], 'diamond'
        if n == 'triangle': return [[('M', w / 2, 0), ('L', w, h), ('L', 0, h), ('Z',)]], 'triangle'
        return [[('M', 0, 0), ('L', w, h)]], 'line'
    def _cust(s, g, w, h):
        W, H = w * IN, h * IN; v = dict(l=0, t=0, r=W, b=H, w=W, h=H, hc=W / 2, vc=H / 2, ss=min(W, H), ls=max(W, H)); num = lambda q: v[q] if q in v else float(q)
        for q in list(g.find(a_('avLst')) if g.find(a_('avLst')) is not None else []) + list(g.find(a_('gdLst')) if g.find(a_('gdLst')) is not None else []):
            f = q.get('fmla').split(); v[q.get('name')] = num(f[1]) if f[0] == 'val' else num(f[1]) * num(f[2]) / num(f[3]) if f[0] == '*/' else num(f[1]) + num(f[2]) - num(f[3])
        out = []
        for p in g.find(a_('pathLst')):
            kx, ky = (W / float(p.get('w')) if p.get('w') else 1) / IN, (H / float(p.get('h')) if p.get('h') else 1) / IN; pt = lambda e: [q for z in e.findall(a_('pt')) for q in (num(z.get('x')) * kx, num(z.get('y')) * ky)]
            q = []
            for e in p: n = e.tag.split('}')[1]; q.append(('Z',) if n == 'close' else ({'moveTo': 'M', 'lnTo': 'L', 'cubicBezTo': 'C'}[n], *pt(e)))
            out.append(q)
        return out
    # ---- words
    def words(s, tx):
        if tx is None: return None
        out = []
        for p in tx.findall(a_('p')):
            pr = p.find(a_('pPr')); g = lambda t: (lambda e: int(e[0].get('val')) if e is not None else 0)(pr.find(a_(t)) if pr is not None else None); runs = []
            for r in p:
                if r.tag not in (a_('r'), a_('fld')): continue
                q = r.find(a_('rPr')); f = q.find(a_('solidFill')); c, al = s.colour(f[0]) if f is not None else (s.P[s.map['tx1']], 1); lt = q.find(a_('latin')); fn = lt.get('typeface') if lt is not None else '+mn-lt'
                runs.append(dict(t=r.find(a_('t')).text or '', sz=int(q.get('sz', 1200)) / 100, b=q.get('b') == '1', c=c, a=al, spc=int(q.get('spc', 0)) / 100, f='light' if fn == '+mj-lt' else 'mono' if fn == 'Consolas' else 'text', src=f[0] if f is not None else None))
            if runs: out.append(dict(runs=runs, al=(pr.get('algn', 'l') if pr is not None else 'l'), line=(g('lnSpc') or 100000) / 100000, after=g('spcAft') / 100))
        return out or None
    # ---- the page
    def page(s, slide):
        items = []; groups = []
        def walk(tree, g):
            for e in tree:
                n = e.tag.split('}')[-1]
                if n == 'grpSp': nm = e.find('.//' + qn('p:cNvPr')); groups.append(dict(id=len(groups), name=nm.get('name'), up=g)); keep = g is not None and groups[g]['name'].startswith('Actor: '); walk(e, g if keep else len(groups) - 1)
                elif n in ('sp', 'cxnSp'):
                    nv = e.find('.//' + qn('p:cNvPr')); sp = e.find(qn('p:spPr')); xf = sp.find(a_('xfrm')); o, x = xf.find(a_('off')), xf.find(a_('ext')); X, Y, W, H = int(o.get('x')) / IN, int(o.get('y')) / IN, int(x.get('cx')) / IN, int(x.get('cy')) / IN; it = dict(k='shape', id=int(nv.get('id')), name=nv.get('name'), g=g, x=X, y=Y, w=W, h=H, rot=int(xf.get('rot', 0)) / 60000, line=s.stroke(sp.find(a_('ln'))))
                    if n == 'cxnSp': it.update(k='wire', pts=s._wire(sp, xf, X, Y, W, H), a=s._end(e, 'stCxn'), b=s._end(e, 'endCxn')); items.append(it); continue
                    it['paths'], it['geom'] = s.outline(sp, W, H); it['bg'] = e.get('useBgFill') == '1'; it['fill'] = None if it['bg'] else s.paint(sp); ef = sp.find(a_('effectLst')); sh = ef.find(a_('outerShdw')) if ef is not None else None; sf = ef.find(a_('softEdge')) if ef is not None else None
                    it['shadow'] = dict(blur=int(sh.get('blurRad')) / IN, dy=int(sh.get('dist')) / IN, c=s.colour(sh[0])[0], a=s.colour(sh[0])[1]) if sh is not None else None; it['soft'] = int(sf.get('rad')) / IN if sf is not None else 0
                    tb = e.find(qn('p:txBody')); it['text'] = s.words(tb); b = tb.find(a_('bodyPr')); it['anchor'] = b.get('anchor', 't'); it['ins'] = [int(b.get(q, 0)) / IN for q in ('lIns', 'tIns', 'rIns', 'bIns')]; it['wrap'] = b.get('wrap') != 'none'; it['title'] = e.find('.//' + qn('p:ph')) is not None; items.append(it)
                elif n == 'graphicFrame':
                    nv = e.find('.//' + qn('p:cNvPr')); xf = e.find(qn('p:xfrm')); X, Y, W, H = (int(xf[i].get(q)) / IN for i, q in ((0, 'x'), (0, 'y'), (1, 'cx'), (1, 'cy'))); it = dict(id=int(nv.get('id')), name=nv.get('name'), g=g, x=X, y=Y, w=W, h=H); cr = e.find('.//' + c_('chart')); tb = e.find('.//' + a_('tbl'))
                    if cr is not None: part = slide.part.related_part(cr.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')); it.update(k='chart', part=part, **s._chart(part._element)); items.append(it)
                    elif tb is not None: it.update(k='table', cols=[int(q.get('w')) / IN for q in tb.iter(a_('gridCol'))], rows=[dict(h=int(r.get('h')) / IN, cells=[dict(text=s.words(q.find(a_('txBody'))), fill=s.paint(q.find(a_('tcPr'))), rule=s.stroke(q.find(a_('tcPr')).find(a_('lnB'))), ins=tuple(int(q.find(a_('tcPr')).get(m, 91440)) / IN for m in ('marL', 'marT', 'marR', 'marB'))) for q in r.findall(a_('tc'))]) for r in tb.findall(a_('tr'))]); items.append(it)
                elif n == 'pic':
                    nv = e.find('.//' + qn('p:cNvPr')); xf = e.find('.//' + a_('xfrm')); X, Y, W, H = (int(xf[i].get(q)) / IN for i, q in ((0, 'x'), (0, 'y'), (1, 'cx'), (1, 'cy'))); im = slide.part.related_part(e.find('.//' + a_('blip')).get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')); items.append(dict(k='pic', id=int(nv.get('id')), name=nv.get('name'), alt=nv.get('descr', ''), g=g, x=X, y=Y, w=W, h=H, blob=im.blob, type=im.content_type))
        walk(slide.shapes._spTree, None); return dict(items=items, groups=groups)
    def _end(s, e, t): q = e.find('.//' + a_(t)); return (int(q.get('id')), int(q.get('idx'))) if q is not None else None
    def _wire(s, sp, xf, X, Y, W, H):
        n = sp.find(a_('prstGeom')).get('prst'); gd = sp.find('.//' + a_('gd')); k = int(gd.get('fmla').split()[1]) / 100000 if gd is not None else .5; p = [(0, 0), (W, H)] if n == 'line' else [(0, 0), (W, 0), (W, H)] if n == 'bentConnector2' else [(0, 0), (W * k, 0), (W * k, H), (W, H)]
        fx, fy, r = xf.get('flipH') == '1', xf.get('flipV') == '1', math.radians(int(xf.get('rot', 0)) / 60000); out = []
        for x, y in p: x, y = (W - x if fx else x) - W / 2, (H - y if fy else y) - H / 2; out.append((X + W / 2 + x * math.cos(r) - y * math.sin(r), Y + H / 2 + x * math.sin(r) + y * math.cos(r)))
        return out
    def _chart(s, cs):
        pa = cs.find('.//' + c_('plotArea')); val = lambda e, t, d=None: (lambda q: q.get('val') if q is not None else d)(e.find(c_(t))); out = dict(plots=[], full=pa.find(c_('layout')) is not None and len(pa.find(c_('layout'))) > 0)
        nums = lambda e: [float(q.find(c_('v')).text) for q in sorted(e.iter(c_('pt')), key=lambda q: int(q.get('idx')))] if e is not None else []; txt = lambda e: [q.find(c_('v')).text for q in e.iter(c_('pt'))] if e is not None else []
        for p in pa:
            n = p.tag.split('}')[1]
            if not n.endswith('Chart'): continue
            sr = []
            for e in p.findall(c_('ser')):
                sp = e.find(c_('spPr')); mk = e.find(c_('marker')); ms = mk.find(c_('spPr')) if mk is not None else None; q = dict(name=''.join(txt(e.find(c_('tx')))), cats=txt(e.find(c_('cat'))), v=nums(e.find(c_('val'))) or nums(e.find(c_('yVal'))), xs=nums(e.find(c_('xVal'))), size=nums(e.find(c_('bubbleSize'))), fill=s.paint(sp) if sp is not None else None, line=s.stroke(sp.find(a_('ln'))) if sp is not None else None, dots=s.paint(ms) if ms is not None else None, pts={})
                for d in e.findall(c_('dPt')): z = d.find(c_('spPr')); q['pts'][int(val(d, 'idx'))] = (s.paint(z), s.stroke(z.find(a_('ln'))))
                sr.append(q)
            out['plots'].append(dict(kind=n, dir=val(p, 'barDir'), grouping=val(p, 'grouping'), gap=float(val(p, 'gapWidth', 150)), overlap=float(val(p, 'overlap', 0)), hole=float(val(p, 'holeSize', 60)), scale=float(val(p, 'bubbleScale', 100)), series=sr))
        va = pa.find(c_('valAx')); sc = va.find(c_('scaling')) if va is not None else None; out['lo'] = float(val(sc, 'min')) if sc is not None and val(sc, 'min') else None; out['hi'] = float(val(sc, 'max')) if sc is not None and val(sc, 'max') else None
        ca = pa.find(c_('catAx')); gone = ca.find(c_('delete')) if ca is not None else None; out['names'] = ca is not None and (gone is None or gone.get('val', '1') in ('0', 'false')); dl = next((e for e in pa.iter(c_('dLbls')) if val(e, 'showVal') in ('1', 'true')), None); nf = dl.find(c_('numFmt')) if dl is not None else None; out['labels'] = None if dl is None else (nf.get('formatCode') if nf is not None else '0'); return out


def draw_chart(it):
    """A chart as plain shapes, for formats that have no chart object of their own. Same data, same colours."""
    x, y, w, h = it['x'], it['y'], it['w'], it['h']; px, py = (0, 0) if it['full'] else (w * .03, h * .05); X, Y, W, H = x + px, y + py, w - 2 * px, h - 2 * py; out = []; n0 = it['name'].split(' (')[0]; V = [v for p in it['plots'] for q in p['series'] for v in q['v']]
    def add(nm, path, fill=None, line=None): xs = [v for c in path for v in c[1::2]]; ys = [v for c in path for v in c[2::2]]; a, b = min(xs), min(ys); out.append(dict(k='shape', id=None, name=nm, g=it['g'], x=a, y=b, w=max(max(xs) - a, .001), h=max(max(ys) - b, .001), rot=0, paths=[[(c[0], *[v - (a if i % 2 == 0 else b) for i, v in enumerate(c[1:])]) for c in path]], geom='custom', bg=False, fill=fill, line=line, shadow=None, soft=0, text=None, title=False))
    word = lambda nm, t, a, b, w_, al='ctr', bold=False: out.append(dict(k='shape', id=None, name=nm, g=it['g'], x=a, y=b, w=w_, h=.2, rot=0, paths=[box(0, 0, w_, .2)], geom='rect', bg=False, fill=None, line=None, shadow=None, soft=0, text=[dict(runs=[dict(t=str(t), sz=10, b=bold, c=it['ink'], a=1, spc=0, f='text', src=None)], al=al, line=1, after=0)], anchor='ctr', ins=[0] * 4, wrap=False, title=False))
    flat_ = it['plots'][0]['dir'] == 'bar'; C = it['plots'][0]['series'][0].get('cats') or []; named = not it['full'] and it.get('names') and C and it['plots'][0]['kind'] in ('barChart', 'lineChart', 'areaChart'); lab = it.get('labels') if not it['full'] and it['plots'][0]['kind'] == 'barChart' else None
    if named and not flat_: H -= .24
    if named and flat_: from kit import tw; g_ = max(tw(c, 10) for c in C) + .12; X, W = X + g_, W - g_
    if lab and not flat_: Y, H = Y + .18, H - .18
    if lab and flat_: W -= .45
    box = lambda a, b, c, d: [('M', a, b), ('L', a + c, b), ('L', a + c, b + d), ('L', a, b + d), ('Z',)]
    lo = it['lo'] if it['lo'] is not None else 0; tot = lambda p, i: sum(q['v'][i] for q in p['series'])
    nice = lambda v: (lambda m: next(k * m for k in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10) if k * m >= v * 1.04))(10 ** math.floor(math.log10(v)))
    hi = it['hi'] if it['hi'] is not None else nice(max([tot(p, i) if 'stacked' in (p['grouping'] or '') else max(q['v'][i] for q in p['series'] if i < len(q['v'])) for p in it['plots'] for i in range(max(len(q['v']) for q in p['series']))]))
    fy = lambda v: Y + H * (1 - (v - lo) / (hi - lo))
    for i, c in enumerate(C if named else ()):                # the names under the bars, or beside them
        if flat_: word(f'{n0} {c} name', c, X - g_, Y + H * (i + .5) / len(C) - .1, g_ - .08, 'r')
        else: q = W / len(C); at = X + q * (i + .5) if it['plots'][0]['kind'] != 'areaChart' else X + W * i / max(1, len(C) - 1); (q > .26 or i % math.ceil(.3 / q) == 0) and word(f'{n0} {c} name', c, at - max(q, .4) / 2, Y + H + .04, max(q, .4))
    for p in it['plots']:
        S = p['series']; n = max(len(q['v']) for q in S); st = p['grouping'] == 'stacked'; k = p['kind']
        if k == 'barChart':
            hz = p['dir'] == 'bar'; slot = (H if hz else W) / n; m = 1 if st else len(S); bw = slot / (m * (1 - p['overlap'] / 100) + p['overlap'] / 100 + p['gap'] / 100) if not st else slot / (1 + p['gap'] / 100); step = bw * (1 - p['overlap'] / 100) if not st else 0; o0 = (slot - (bw + step * (m - 1))) / 2; base = [0] * n
            for j, q in enumerate(S):
                for i, v in enumerate(q['v']):
                    f, l = q['pts'].get(i, (q['fill'], q['line'])); a = o0 + i * slot + j * step; b0 = base[i] if st else lo; b1 = b0 + v if st else v; base[i] = b1
                    add(f'{n0} {q["name"]} {i + 1}', box(X, Y + a, W * (b1 - lo) / (hi - lo), bw) if hz else box(X + a, fy(b1), bw, fy(b0) - fy(b1)), f, l)
                    if lab and not st: d_ = len(lab.split('.')[1].rstrip('%').rstrip('"')) if '.' in lab else 0; v_ = f'{v * (100 if "%" in lab else 1):,.{d_}f}' + '%' * ('%' in lab); word(f'{n0} {i + 1} value', v_, *((X + W * (b1 - lo) / (hi - lo) + .05, Y + a + bw / 2 - .1, .4, 'l', True) if hz else (X + a - .1, fy(b1) - .2, bw + .2, 'ctr', True)))
        elif k in ('lineChart', 'areaChart'):
            mid = lambda i: X + W * (i + .5) / n if it['full'] or k == 'lineChart' else X + W * i / (n - 1); base = [lo] * n
            for q in S:
                top = [base[i] + v if st else v for i, v in enumerate(q['v'])]; P = [('M' if i == 0 else 'L', mid(i), fy(v)) for i, v in enumerate(top)]
                if k == 'areaChart': add(f'{n0} {q["name"]}', P + [('L', mid(i), fy(base[i])) for i in range(n - 1, -1, -1)] + [('Z',)], q['fill'], None); base = top if st else base
                else: add(f'{n0} {q["name"]}', P, None, q['line'])
        elif k == 'doughnutChart':
            q = S[0]; t = sum(q['v']); R = min(W, H) / 2; r = R * p['hole'] / 100; cx, cy = X + W / 2, Y + H / 2; a0 = -math.pi / 2
            for i, v in enumerate(q['v']):
                a1 = a0 + 2 * math.pi * v / t; pt = lambda rr, a: (cx + rr * math.cos(a), cy + rr * math.sin(a)); m = max(1, math.ceil((a1 - a0) / 1.2)); da = (a1 - a0) / m; kk = 4 / 3 * math.tan(da / 4); path = [('M', *pt(R, a0))]
                def arc(rr, s0, d):
                    z = 4 / 3 * math.tan(d / 4); s1 = s0 + d; p0, p1 = pt(rr, s0), pt(rr, s1); return ('C', p0[0] - z * rr * math.sin(s0), p0[1] + z * rr * math.cos(s0), p1[0] + z * rr * math.sin(s1), p1[1] - z * rr * math.cos(s1), *p1)
                path += [arc(R, a0 + j * da, da) for j in range(m)] + [('L', *pt(r, a1))] + [arc(r, a1 - j * da, -da) for j in range(m)] + [('Z',)]; f, l = q['pts'].get(i, (q['fill'], q['line'])); add(f'{n0} {q["cats"][i] if i < len(q["cats"]) else i + 1}', path, f, l); a0 = a1
        elif k == 'radarChart':
            R = min(W, H) / 2 * .84; cx, cy = X + W / 2, Y + H * .55; pt = lambda v, i: (cx + R * v / hi * math.sin(2 * math.pi * i / n), cy - R * v / hi * math.cos(2 * math.pi * i / n)); g = S[0]['line']
            for z in (.5, 1): add(f'{n0} grid {z:g}', [('M' if i == 0 else 'L', *pt(hi * z, i)) for i in range(n)] + [('Z',)], None, dict(c=g['c'], a=.35, w=.5, dash=None, head=False))
            for q in S: add(f'{n0} {q["name"]}', [('M' if i == 0 else 'L', *pt(v, i)) for i, v in enumerate(q['v'])] + [('Z',)], q['fill'], q['line'])
            for i, t in enumerate(S[0]['cats']): a, b = pt(hi * (1 + .13 / R), i); a += .24 * math.sin(2 * math.pi * i / n); out.append(dict(k='shape', id=None, name=f'{n0} {t}', g=it['g'], x=a - .5, y=b - .1, w=1.0, h=.2, rot=0, paths=[box(0, 0, 1.0, .2)], geom='rect', bg=False, fill=None, line=None, shadow=None, soft=0, text=[dict(runs=[dict(t=t, sz=9.9, b=False, c=it['ink'], a=1, spc=0, f='text', src=None)], al='ctr', line=1, after=0)], anchor='ctr', ins=[0] * 4, wrap=False, title=False))
        elif k in ('scatterChart', 'bubbleChart'):
            xs = [v for q in S for v in q['xs']]; xh = nice(max(xs)); m = max([z for q in S for z in q['size']] or [1])
            for q in S:
                for i, (a, b) in enumerate(zip(q['xs'], q['v'])): d = .13 if k == 'scatterChart' else .25 * min(W, H) * p['scale'] / 100 * math.sqrt(q['size'][i] / m); cx, cy = X + W * a / xh, fy(b); z = d / 2; c = .5523 * z; add(f'{n0} {q["name"]} {i + 1}', [('M', cx - z, cy), ('C', cx - z, cy - c, cx - c, cy - z, cx, cy - z), ('C', cx + c, cy - z, cx + z, cy - c, cx + z, cy), ('C', cx + z, cy + c, cx + c, cy + z, cx, cy + z), ('C', cx - c, cy + z, cx - z, cy + c, cx - z, cy), ('Z',)], q['dots'] or q['fill'], q['line'] if k == 'bubbleChart' else dict(c='FFFFFF', a=.75, w=.75, dash=None, head=False))
    return out
def flatten(pg, ink):
    """The page with every chart replaced by its shapes."""
    out = []
    for it in pg['items']:
        if it['k'] == 'chart': it['ink'] = ink; out += draw_chart(it)
        else: out.append(it)
    return dict(items=out, groups=pg['groups'])
