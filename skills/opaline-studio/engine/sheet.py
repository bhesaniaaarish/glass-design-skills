"""An Excel workbook from the same content. Numbers are numbers, results are formulas, charts read the cells, drawings are native shapes."""
import calendar, copy, datetime as dt, io, os, re, subprocess, tempfile, warnings, zipfile
import xlsxwriter
from pixels import jpeg
from lxml import etree
from openpyxl import load_workbook
from xlsxwriter.color import Color
from xlsxwriter.utility import xl_cell_to_rowcol, xl_col_to_name, xl_rowcol_to_cell as rc
import base, deck
from base import E, theme_xml
from light import field, palette, seed_of
from content import MORE, dec, plain
from scene import Reader
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'; P_ = 'http://schemas.openxmlformats.org/presentationml/2006/main'; XD = 'http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing'
a_ = lambda t: f'{{{A}}}{t}'; p_ = lambda t: f'{{{P_}}}{t}'; x_ = lambda t: f'{{{XD}}}{t}'
TH = dict(paper=(0, 0), ink=(1, 0), tint=(2, 0), soft=(3, 0), a1=(4, 0), a2=(5, 0), hi=(6, 0), a4=(7, 0), a5=(8, 0), good=(9, 0))
C = lambda n: Color.theme(*TH[n]); RULE = '#D5DBE4'
NAMES = dict(combo='Page', arch='Systems', phones='Screens', journey='Journey', moment='Timing', sequence='Messages', lanes='Process', stack='Layers', graph='Flow', model='Records', trend='Trend', bridge='What changed', flowmap='Flows', heat='Hours', funnel='Steps', matrix='Options', plan='Plan', risk='Risks', table='List', end='Decisions')
HEAD = ('Title', 'Reading', 'Document', 'Basis', 'Page', 'Page scale', 'Page now', 'Footer band', 'Finding')


def number(t):
    """'0.60%' becomes 0.006 with its own format; words stay words."""
    m = re.fullmatch(r'([+\-\u2212]?)([\d,]*\.?\d+)\s*(.*)', str(t).strip())
    if not m: return None
    v = float(m[2].replace(',', '')) * (-1 if m[1] in ('-', '\u2212') else 1); dec = len(m[2].split('.')[1]) if '.' in m[2] else 0; f = '#,##0' + ('.' + '0' * dec if dec else '')
    if m[3] == '%': return v / 100, f + '%'
    return v, f + (f'" {m[3]}"' if m[3] else '')


class Book:
    def __init__(d, spec, look, out, art, brand=None, cache=None):
        d.spec, d.out, d.art, d.brand, d.cache = spec, out, art, brand, cache or {}; d.look = look if look['light'] else dict(look, light=True); d.T = palette(d.look, brand); d.P = d.T['scheme']; d.fm = {}; d.names = {}; d.draws = {}; d.links = []; d.all = []
        d.wb = xlsxwriter.Workbook(out); d.wb.set_calc_mode('auto'); d.wb.set_properties(dict(title=spec['title'], author=spec.get('author', ''), keywords=f'opaline:{look["seed"]}')); d.wb.set_size(2400, 1500)
    # ---- parts
    def f(d, c='soft', sz=11, b=False, al=None, num=None, fill=None, rule=None, wrap=False, font='Calibri', va='vcenter', top=None, ind=0, unlock=False):
        if rule == 'head': c, fill = 'white', 'a1'
        k = (c, sz, b, al, num, fill, rule, wrap, font, va, top, ind)
        if k not in d.fm:
            q = dict(font_name=font, font_size=sz, bold=b, font_color='#FFFFFF' if c == 'white' else C(c), valign=va, text_wrap=wrap)
            if al: q['align'] = al
            if num: q['num_format'] = num
            if fill: q['bg_color'] = C(fill) if fill in TH else fill
            if rule: q['bottom'], q['bottom_color'] = (2, C('a1')) if rule == 'head' else (1, RULE)
            if top: q['top'], q['top_color'] = 1, C('a1')
            if ind: q['indent'] = ind
            d.fm[k] = d.wb.add_format(q)
        return d.fm[k]
    def sheet(d, name, title, lead, widths, tab='a1', land=True):
        n = d.names[name] = d.names.get(name, 0) + 1; nm = f'{name} {n}' if n > 1 else name; ws = d.wb.add_worksheet(nm); ws.hide_gridlines(2); ws.set_column(0, 0, 2.6); [ws.set_column(i + 1, i + 1, w, d.f()) for i, w in enumerate(widths)]; ws.set_default_row(19); ws.set_row(0, 34); ws.set_row(1, 40); ws.set_row(2, 22); ws.set_row(3, 12); ws.set_tab_color(C(tab)); ws.set_zoom(100)
        im = field(2600, 60, d.look['pal'], seed_of(f'{d.look["seed"]}|band'), True, 'page'); b = io.BytesIO(jpeg(im, 90)); ws.insert_image(0, 0, 'band.jpg', dict(image_data=b, x_scale=1940 / 2600, y_scale=45 / 60, object_position=3, decorative=True))
        B = d.brand
        if B: import struct; q = open(os.path.join(B['dir'], B['logo']), 'rb').read(); w, h = struct.unpack('>II', q[16:24]); s = 28 / h; ws.insert_image(0, 1, 'logo.png', dict(image_data=io.BytesIO(q), x_scale=s, y_scale=s, x_offset=2, y_offset=8, object_position=3, description=B['name'] + ' logo'))
        big, acc = d.wb.add_format(dict(font_name='Calibri Light', font_size=24, font_color=C('ink'))), d.wb.add_format(dict(font_name='Calibri', font_size=24, bold=True, font_color=C('a1'))); pt = [(acc if i % 2 else big, q) for i, q in enumerate(title.replace('\n', ' ').split('**')) if q]; cell = d.f('ink', 24, font='Calibri Light')
        ws.write_rich_string(1, 1, *[z for q in pt for z in q], cell) if len(pt) > 1 else ws.write(1, 1, plain(title), cell); ws.write(2, 1, lead, d.f('soft', 12)); ws.set_landscape() if land else ws.set_portrait(); ws.set_paper(9); ws.fit_to_pages(1, 1); ws.set_margins(.4, .4, .5, .5); B = d.brand; ws.set_footer(f'&L&9{"&B" + B["confidential"] + "&B" if B and B.get("confidential") else d.spec["title"]}&C&9{B["name"] if B else ""}&R&9Page &P of &N'); name != 'Overview' and (ws.set_row(3, 16), ws.write_url(3, 1, "internal:'Overview'!A1", d.f('a1', 9.5), 'Contents', 'Back to the first sheet')); d.links.append((nm, plain(title))); ws.nm = nm; ws.wd = [2.6] + list(widths); ws.edge = [0, len(widths)]; d.all.append(ws); return ws
    def calc(d, ws, r, c, fx, fmt): ws.write_formula(r, c, fx, fmt, d.cache.get((ws.nm, rc(r, c)), 0))
    def heads(d, ws, r, cols, c0=1): ws.set_row(r, 24); [ws.write(r, c0 + i, h, d.f('ink', 11, True, 'right' if al == 'r' else 'center' if al == 'c' else None, rule='head', ind=int(not al and c0 + i > 1))) for i, (h, al) in enumerate(cols)]
    def put(d, ws, r, c, v, hot=False, b=False, al=None, num=None, **k):
        q = number(v) if isinstance(v, str) and al == 'r' else None; F = d.f('hi' if hot and b else 'ink' if b else 'soft', 11, b, 'right' if al == 'r' else 'center' if al == 'c' else None, q[1] if q else num, 'tint' if hot else None, 'row', wrap=not (q or num or al), ind=int(not al and c > 1), **k); al or isinstance(v, str) and len(v) * 1.0 > (ws.wd[c] if c < len(ws.wd) else 9) * 1.06 and ws.set_row(r, 36); ws.write(r, c, q[0] if q else v, F)
    def note(d, ws, r, t): t and ws.write(r, 1, t, d.f('soft', 9.5))
    def chart(d, kind, sub=None, legend=True, fmt='#,##0', gap=48, lo=None, hi=None, grid=True):
        c = d.wb.add_chart(dict(type=kind, **(dict(subtype=sub) if sub else {}))); T = dict(name='Calibri', size=10, color=C('soft')); c.set_chartarea(dict(border=dict(none=True), fill=dict(color=C('paper')))); c.set_plotarea(dict(fill=dict(none=True))); c.set_legend(dict(position='top', font=T) if legend else dict(none=True))
        if kind not in ('doughnut', 'pie'): v = dict(num_font=T, num_format=fmt, line=dict(none=True), major_gridlines=dict(visible=grid, line=dict(color='#E4E8EE', width=.5))); lo is not None and v.update(min=lo); hi is not None and v.update(max=hi); k = dict(num_font=T, line=dict(color='#A9B3C1', width=.75), major_tick_mark='none'); (c.set_y_axis(v), c.set_x_axis(k)) if kind != 'bar' else (c.set_y_axis(dict(k, reverse=True)), c.set_x_axis(v))
        kind == 'line' or c.set_title(dict(none=True)); return c
    def reach(d, ws, r, px):
        '''Remember how far a sheet goes, so it prints to its own edge.'''
        x = c = 0
        while x < px: x += round((ws.wd[c] if c < len(ws.wd) else 8.43) * 7 + 5); c += 1
        ws.edge = [max(ws.edge[0], r), max(ws.edge[1], c - 1)]
    def place(d, ws, r, c, ch, w, h, alt): d.reach(ws, r + h // 25 + 1, sum(round((ws.wd[i] if i < len(ws.wd) else 8.43) * 7 + 5) for i in range(c)) + w); ch.set_size(dict(width=w, height=h)); ws.insert_chart(r, c, ch, dict(description=alt, object_position=2))
    # ---- drawings
    def drawing(d, ws, sl, r, W=11.6):
        """The page's own shapes and glued lines, as Excel shapes."""
        F = deck.Folio(dict(d.spec), d.look, d.art, d.brand); s = base.Slide(F, F.wall('doc', 'page')); getattr(deck, 'P_' + sl['page'])(s, sl, 1); pg = Reader(F.T).page(s.sl); it = [q for q in pg['items'] if q['k'] != 'pic' and q['name'] not in HEAD and not q['name'].startswith(('Wallpaper', 'Side fact'))]; ids = {q['id'] for q in it if q.get('id')}
        x0, y0 = min(q['x'] for q in it) - .05, min(q['y'] for q in it) - .05; x1, y1 = max(min(q['x'] + q['w'], 12.95) for q in it) + .12, max(q['y'] + q['h'] for q in it) + .16
        def conv(e):
            t = etree.QName(e).localname
            if t not in ('sp', 'cxnSp', 'grpSp') or t != 'grpSp' and int(e.find('.//' + p_('cNvPr')).get('id')) not in ids or (e.find('.//' + p_('cNvPr')).get('name') or '').endswith(' frost'): return None
            o = etree.Element(x_(t)); t != 'grpSp' and o.set('macro', ''); t == 'sp' and o.set('textlink', '')
            for c in e:
                n = etree.QName(c).localname
                if n in ('sp', 'cxnSp', 'grpSp'): q = conv(c); q is not None and o.append(q); continue
                if n.startswith('nv'):
                    q = etree.SubElement(o, x_(n))
                    for z in c:
                        if etree.QName(z).localname != 'nvPr': w = copy.deepcopy(z); w.tag = x_(etree.QName(z).localname); q.append(w)
                elif n in ('spPr', 'grpSpPr', 'txBody'): w = copy.deepcopy(c); w.tag = x_(n); o.append(w)
            if e.get('useBgFill') == '1': sp = o.find(x_('spPr')); g = sp.find(a_('custGeom')); g = g if g is not None else sp.find(a_('prstGeom')); q = etree.Element(a_('solidFill')); etree.SubElement(q, a_('schemeClr')).set('val', 'bg1'); g.addnext(q)
            return None if t == 'grpSp' and not len([c for c in o if etree.QName(c).localname in ('sp', 'cxnSp', 'grpSp')]) else o
        kids = [q for q in (conv(e) for e in s.root) if q is not None]; k = len(d.draws) + 1; w, h = E(x1 - x0), E(y1 - y0); nm = base.X(plain(sl['title']))
        g = etree.fromstring(f'<xdr:oneCellAnchor xmlns:xdr="{XD}" xmlns:a="{A}"><xdr:from><xdr:col>1</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>{r}</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from><xdr:ext cx="{w}" cy="{h}"/><xdr:grpSp><xdr:nvGrpSpPr><xdr:cNvPr id="{9000 + k}" name="Drawing" descr="{nm}"/><xdr:cNvGrpSpPr/></xdr:nvGrpSpPr><xdr:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{w}" cy="{h}"/><a:chOff x="{E(x0)}" y="{E(y0)}"/><a:chExt cx="{w}" cy="{h}"/></a:xfrm></xdr:grpSpPr></xdr:grpSp><xdr:clientData/></xdr:oneCellAnchor>')
        [g.find(x_('grpSp')).append(q) for q in kids]; d.draws[k] = etree.tostring(g).decode(); d.reach(ws, r + int((y1 - y0) * 72 / 19) + 1, 30 + (x1 - x0) * 96); ws.insert_textbox(r, 1, f'OPALINE:{k};', dict(width=200, height=60)); return r + int((y1 - y0) * 72 / 19) + 2
    # ---- sheets
    def s_moment(d, sl):
        a, b = sl['rows'][:2]; ws = d.sheet(NAMES['moment'], sl['title'], sl['lead'], [24, 15, 15, 15, 15]); r = 4; d.heads(ws, r, [('Stage', ''), (a['name'], 'r'), (b['name'], 'r'), ('Saved', 'r'), ('Saved, percent', 'r')]); n = len(a['parts'])
        for i, (p, q) in enumerate(zip(a['parts'], b['parts'])): z = r + 1 + i; hot = p[0] in sl.get('focus', []); d.put(ws, z, 1, p[0], hot, True); d.put(ws, z, 2, p[1], hot, al='r', num='#,##0'); d.put(ws, z, 3, q[1], hot, al='r', num='#,##0'); B = 'tint' if hot else None; d.calc(ws, z, 4, f'=C{z + 1}-D{z + 1}', d.f('soft', 11, al='right', num='#,##0', fill=B, rule='row')); d.calc(ws, z, 5, f'=E{z + 1}/C{z + 1}', d.f('soft', 11, al='right', num='0%', fill=B, rule='row'))
        z = r + 1 + n; ws.write(z, 1, 'Total', d.f('ink', 11, True, top=1)); [d.calc(ws, z, c, f'=SUM({xl_col_to_name(c)}{r + 2}:{xl_col_to_name(c)}{z})', d.f('a1' if c == 3 else 'ink', 11, True, 'right', '#,##0', top=1)) for c in (2, 3, 4)]; d.calc(ws, z, 5, f'=E{z + 1}/C{z + 1}', d.f('ink', 11, True, 'right', '0%', top=1)); d.note(ws, z + 1, {'ms': 'Milliseconds'}.get(sl['per'], sl['per'].capitalize()) + '. ' + sl['note'].split('. ')[0].rstrip('.') + '.')
        c = d.chart('bar', 'stacked', gap=40); fc = sl.get('focus', []); cl = [C('a1') if p[0] in fc else Color.theme(5, (0, 3)[i % 2]) for i, p in enumerate(a['parts'])]; [c.add_series(dict(name=[ws.nm, r + 1 + i, 1], categories=[ws.nm, r, 2, r, 3], values=[ws.nm, r + 1 + i, 2, r + 1 + i, 3], fill=dict(color=cl[i]), border=dict(color=C('paper'), width=1), gap=46, data_labels=dict(value=True, font=dict(name='Calibri', size=10, color=C('paper'), bold=True)))) for i in range(n)]; d.place(ws, r, 7, c, 720, 250, plain(sl['title']))
    def s_sequence(d, sl):
        ws = d.sheet(NAMES['sequence'], sl['title'], sl['lead'], [7, 18, 18, 24, 19, 12, 12, 12, 12]); r = d.drawing(ws, sl, 4); d.heads(ws, r, [('Step', 'c'), ('From', ''), ('To', ''), ('Message', ''), ('Call or answer', ''), *([(f'Takes, {sl["unit"]}', 'r'), (f'Starts, {sl["unit"]}', 'r'), (f'Ends, {sl["unit"]}', 'r'), ('Share', 'r')] if sl['total'] else [])]); M, N = sl['messages'], [a['name'] for a in sl['actors']]; e = r + 1 + len(M)
        for i, m in enumerate(M):
            z = r + 1 + i; hot = m[0] in sl.get('focus', []) and m[5] == 'reply'; B = 'tint' if hot else None; d.put(ws, z, 1, i + 1, hot, al='c', num='0'); [d.put(ws, z, c, v, hot, c == 4) for c, v in ((2, N[m[0]]), (3, N[m[1]]), (4, m[2]))]; ws.write(z, 5, m[3], d.f('soft', 10, fill=B, rule='row', font='Consolas'))
            if not sl['total']: continue
            d.put(ws, z, 6, m[4], hot, hot, 'r', '#,##0'); q = d.f('soft', 11, al='right', num='#,##0', fill=B, rule='row')
            d.calc(ws, z, 7, '=0' if i == 0 else f'=I{z}', q); d.calc(ws, z, 8, f'=H{z + 1}+G{z + 1}', q); d.calc(ws, z, 9, f'=G{z + 1}/SUM(G${r + 2}:G${e})', d.f('soft', 11, al='right', num='0%', fill=B, rule='row'))
        if not sl['total']: d.note(ws, e + 1, sl.get('note')); return
        ws.write(e, 4, 'Total', d.f('ink', 11, True, top=1)); [ws.write_blank(e, c, None, d.f('ink', 11, True, top=1)) for c in (5, 7, 8, 9)]; d.calc(ws, e, 6, f'=SUM(G{r + 2}:G{e})', d.f('a1', 11, True, 'right', '#,##0', top=1)); ws.conditional_format(r + 1, 6, e - 1, 6, dict(type='data_bar', bar_color='#' + d.P['accent2'], bar_solid=True, bar_border_color='#' + d.P['accent2'], min_type='num', min_value=0, max_type='num', max_value=max(1, max(m[4] for m in M)) * 2.6)); d.note(ws, e + 1, sl.get('note'))
    def s_lanes(d, sl):
        ws = d.sheet(NAMES['lanes'], sl['title'], sl['lead'], [7, 20, 26, 26, 14, 40]); r = d.drawing(ws, sl, 4); d.heads(ws, r, [('Step', 'c'), ('Who', ''), ('What', ''), ('Detail', ''), ('Takes', ''), ('Then', '')]); by = {n['id']: n for n in sl['nodes']}
        for i, n in enumerate(sl['nodes']): z = r + 1 + i; hot = n.get('kind') == 'hot'; th = '; '.join((f'{l["text"]}: ' if l.get('text') else '') + by[l['b']]['text'] for l in sl['links'] if l['a'] == n['id']); d.put(ws, z, 1, i + 1, hot, al='c', num='0'); [d.put(ws, z, c, v, hot, c == 3) for c, v in ((2, sl['lanes'][n['lane']]['name']), (3, n['text']), (4, n.get('sub', '')), (5, n.get('meta', '')), (6, th))]
    def s_combo(d, sl):
        rows = [[q.get('name') or q.get('text') or q.get('value') or '', q['kind'], '; '.join(' '.join(map(str, z[:2])) if isinstance(z, (list, tuple)) else str(z) for z in q.get('items', [])) or q.get('sub', '')] for q in sl.get('parts', [])]
        ws = d.sheet(sl.get('sheet', NAMES['combo']), sl['title'], sl['lead'], [28, 14, 90]); r = d.drawing(ws, sl, 4)
        if rows: d.heads(ws, r, [('Name', ''), ('Part', ''), ('Holds', '')]); [d.put(ws, r + 1 + i, 1 + j, v, False, j == 0) for i, R in enumerate(rows) for j, v in enumerate(R)]
        d.note(ws, r + len(rows) + 1, sl.get('note')); K = [q for q in sl.get('parts', []) if q['kind'] == 'chart' and q.get('series')]
        if not K: return
        ws = d.sheet('Charts', sl['title'], 'The figures behind each chart. Change one and its chart follows.', [18, 13, 13, 13, 13, 3, 12, 12, 12, 12, 12]); r = 4
        for q in K:
            kd = q.get('draw', 'column'); X = q['series'][:4]; pts = kd in ('scatter', 'bubble'); un = q.get('unit', ''); nm = q.get('name', 'Chart')
            if pts: X = X[:1]; V = X[0][1]; cs = [str(p[3]) if len(p) > 3 else f'{i}' for i, p in enumerate(V, 1)]; cols = ['Across', 'Up', 'Size'][:min(3, len(V[0]))]; col = lambda j: [p[j] for p in V]
            else: cs = q.get('cats') or [str(i + 1) for i in range(len(X[0][1]))]; cols = [str(s[0]) for s in X]; col = lambda j: X[j][1]
            n = len(cs); d.heads(ws, r, [(nm, '')] + [(c, 'r') for c in cols])
            for i, c in enumerate(cs): d.put(ws, r + 1 + i, 1, str(c), b=True); [d.put(ws, r + 1 + i, 2 + j, v, al='r', num='#,##0.##' if isinstance(v, float) and v % 1 else '#,##0') for j in range(len(cols)) for v in [col(j)[i]]]
            if not pts and kd != 'radar': d.put(ws, r + 1 + n, 1, 'Total', b=True); [d.calc(ws, r + 1 + n, 2 + j, f'=SUM({rc(r + 1, 2 + j)}:{rc(r + n, 2 + j)})', d.f('ink', 11, True, 'right', '#,##0.##' if any(v % 1 for v in col(j)) else '#,##0', rule='row')) for j in range(len(cols))]
            T_ = dict(line='line', area='area', bar='bar', doughnut='doughnut', radar='radar', scatter='scatter', bubble='bubble').get(kd, 'column'); c = d.chart(T_, 'stacked' if kd == 'stacked' else 'filled' if kd == 'radar' else None, len(cols) > 1 and not pts or kd == 'doughnut'); at = lambda j: [ws.nm, r + 1, 2 + j, r + n, 2 + j]
            if pts: c.add_series(dict(name=nm, categories=at(0), values=at(1), **(dict(sizes=at(2)) if kd == 'bubble' and len(cols) > 2 else {}), fill=dict(color=C('a1'), transparency=25), **(dict(marker=dict(type='circle', size=8, fill=dict(color=C('a1')), border=dict(color=C('paper')))) if kd == 'scatter' else {})))
            else:
                for j, k in zip(range(len(cols)), ('a1', 'a5', 'a2', 'a4')): c.add_series(dict(name=[ws.nm, r, 2 + j], categories=[ws.nm, r + 1, 1, r + n, 1], values=at(j), **(dict(points=[dict(fill=dict(color=C(z)), border=dict(color=C('paper'), width=1.5)) for z in ('a1', 'a5', 'a4', 'a2', 'good', 'hi')[:n]]) if kd == 'doughnut' else dict(line=dict(color=C(k), width=2.5)) if kd == 'line' else dict(fill=dict(color=C(k), **(dict(transparency=45) if kd in ('area', 'radar') else {})), **(dict(gap=60) if kd in ('column', 'bar', 'stacked') else {})))))
            kd == 'doughnut' and c.set_hole_size(62); d.place(ws, r, 7, c, 440, 225, f'{nm}, {kd} chart'); r += max(n + 3, 11)
    def s_graph(d, sl):
        ws = d.sheet(sl.get('sheet', NAMES['graph']), sl['title'], sl['lead'], [24, 30, 14, 16, 46]); r = d.drawing(ws, sl, 4); by = {n['id']: n for n in sl['nodes']}; d.heads(ws, r, [('Name', ''), ('Meaning', ''), ('Count', 'r'), ('Of what', ''), ('Then', '')])
        for i, n in enumerate(sl['nodes']):
            z = r + 1 + i; hot = n.get('kind') == 'hot'; ft = n.get('foot'); th = '; '.join((f'{e[2]}: ' if len(e) > 2 and e[2] else '') + by[e[1]]['text'] for e in sl['edges'] if e[0] == n['id']); d.put(ws, z, 1, n['text'], hot, True); d.put(ws, z, 2, n.get('sub', ''), hot)
            if n.get('split'): v = [number(q[1])[0] for q in n['split']]; d.calc(ws, z, 3, '=' + '+'.join(f'{q:g}' for q in v), d.f('soft', 11, al='right', num='#,##0', fill='tint' if hot else None, rule='row')); d.put(ws, z, 4, ', '.join(f'{q[0].lower()} {q[1]}' for q in n['split']), hot)
            else: d.put(ws, z, 3, ft[1] if ft else '', hot, al='r'); d.put(ws, z, 4, ft[0] if ft else '', hot)
            d.put(ws, z, 5, th or 'Ends here', hot)
    def s_stack(d, sl):
        ws = d.sheet(NAMES['stack'], sl['title'], sl['lead'], [18, 24, 30, 14]); r = d.drawing(ws, sl, 4); d.heads(ws, r, [('Layer', ''), ('Part', ''), ('What it does', ''), ('Figure', 'r')]); z = r
        for t in sl['tiers']:
            for i, q in enumerate(t['items']): z += 1; hot = q.get('kind') == 'hot'; d.put(ws, z, 1, t['name'] if i == 0 else '', hot, True); d.put(ws, z, 2, q['text'], hot); d.put(ws, z, 3, q.get('sub', ''), hot); d.put(ws, z, 4, q.get('meta', ''), hot, al='r')
        d.side(ws, z + 2, sl)
    def s_phones(d, sl):
        ws = d.sheet(sl.get('sheet', NAMES['phones']), sl['title'], sl['lead'], [7, 22, 34, 26, 12, 12]); r = d.drawing(ws, sl, 4); d.heads(ws, r, [('Step', 'c'), ('Screen', ''), ('What it shows', ''), ('What the person does', ''), ('Takes', ''), ('Feels, 1 to 5', 'c')])
        for i, p in enumerate(sl['phones']): hot = i == sl['focus']; [d.put(ws, r + 1 + i, 1 + j, v, hot, j == 1, 'c' if j in (0, 5) else None, '0' if j in (0, 5) else None) for j, v in enumerate((i + 1, p['name'], p.get('sub', ''), p.get('does', ''), p.get('time', ''), p.get('feel', '')))]
    def s_journey(d, sl):
        S = sl['stages']; ws = d.sheet(sl.get('sheet', NAMES['journey']), sl['title'], sl['lead'], [22] + [max(18, 140 // len(S))] * len(S)); r = d.drawing(ws, sl, 4); d.heads(ws, r, [('', '')] + [(q['name'], '') for q in S])
        for j, R in enumerate(sl['rows']):
            z = r + 1 + j; d.put(ws, z, 1, R['name'], b=True); F = R['kind'] == 'feel'; [d.put(ws, z, 2 + i, v if F else (v[1] if isinstance(v, list) else v), i == sl['focus'], al='c' if F else None, num='0' if F else None) for i, v in enumerate(R['values'] if F else R['cells'])]
        fz = next((r + 1 + j for j, R in enumerate(sl['rows']) if R['kind'] == 'feel'), None)
        if fz: c = d.chart('line', legend=False, lo=0, hi=5); c.add_series(dict(name='How it feels', categories=[ws.nm, r, 2, r, 1 + len(S)], values=[ws.nm, fz, 2, fz, 1 + len(S)], line=dict(color=C('a1'), width=2.75), marker=dict(type='circle', size=8, fill=dict(color=C('hi')), border=dict(color=C('paper'))))); c.set_title(dict(none=True)); d.place(ws, r + len(sl['rows']) + 2, 1, c, 980, 210, 'How it feels, stage by stage')
    def s_arch(d, sl):
        ws = d.sheet(sl.get('sheet', NAMES['arch']), sl['title'], sl['lead'], [22, 26, 26, 24, 30]); r = d.drawing(ws, sl, 4); by, zone = {}, {}
        def walk(t, z=''): [walk(q, z) for q in t['kids']] if 'kids' in t else [(by.__setitem__(n['id'], n), zone.__setitem__(n['id'], t.get('name', ''))) for n in t['nodes']]
        walk(sl['tree']); d.heads(ws, r, [('Zone', ''), ('From', ''), ('To', ''), ('Carries', ''), ('How', '')])
        for i, q in enumerate(sl['links']): z = r + 1 + i; hot = q.get('flow') == 'hot'; [d.put(ws, z, c, v, hot, c == 2) for c, v in ((1, zone[q['a']]), (2, by[q['a']]['text']), (3, by[q['b']]['text']), (4, q.get('text', '')), (5, q.get('sub') or {f: t for t, f in (sl.get('key') or {}).get('lines', [])}.get({'side': 'main'}.get(q.get('flow'), q.get('flow', '')), '')))]
    def s_model(d, sl):
        ws = d.sheet(NAMES['model'], sl['title'], sl['lead'], [20, 20, 16, 12, 16], land=False); r = d.drawing(ws, sl, 4); d.heads(ws, r, [('Table', ''), ('Field', ''), ('Kind', ''), ('Key', ''), ('Rows', '')]); z = r
        for t in sl['tables']:
            for i, f in enumerate(t['fields']): z += 1; hot = bool(t.get('hot')); d.put(ws, z, 1, t['name'] if i == 0 else '', hot, True); d.put(ws, z, 2, f[0], hot); d.put(ws, z, 3, f[1], hot); d.put(ws, z, 4, {'PK': 'Main key', 'FK': 'Link'}.get(f[2] if len(f) > 2 else '', ''), hot); d.put(ws, z, 5, t.get('count', '') if i == 0 else '', hot)
        d.side(ws, z + 2, sl)
    def side(d, ws, r, sl):
        for i, (v, t) in enumerate(deck.facts(sl)): ws.set_row(r + i, 28); ws.write(r + i, 1, v, d.f('a1', 20, font='Calibri Light')); ws.write(r + i, 2, t, d.f('soft', 11, ind=1))
    def s_trend(d, sl):
        if any(s['page'] == 'board' and s['main']['a'][2] == sl['now'] for s in d.spec['slides']): return
        ws = d.sheet(NAMES['trend'], sl['title'], sl['lead'], [12, 16, 16, 16]); r = 4; n = len(sl['cats']); d.heads(ws, r, [(sl['each'] or 'Period', 'c'), (sl['now_name'], 'r')] + ([(sl['last_name'], 'r'), ('Above', 'r')] if sl['last'] else []))
        for i in range(n): z = r + 1 + i; d.put(ws, z, 1, sl['cats'][i], al='c'); d.put(ws, z, 2, sl['now'][i], al='r', num='0.00'); d.put(ws, z, 3, sl['last'][i], al='r', num='0.00'); d.calc(ws, z, 4, f'=C{z + 1}/D{z + 1}-1', d.f('soft', 11, al='right', num='0%', rule='row'))
        c = d.chart('line', fmt='0'); [c.add_series(dict(name=[ws.nm, r, q], categories=[ws.nm, r + 1, 1, r + n, 1], values=[ws.nm, r + 1, q, r + n, q], line=dict(color=C(k), width=w))) for q, k, w in ((2, 'hi', 2.75), (3, 'a4', 1.25))]; d.place(ws, r, 6, c, 760, 360, plain(sl['title']))
    def s_bridge(d, sl):
        ws = d.sheet(NAMES['bridge'], sl['title'], sl['lead'], [24, 12, 15, 28, 3, 11, 11, 11, 11]); r = 4; S = sl['steps']; n = len(S); d.heads(ws, r, [('Step', ''), ('Change', 'r'), ('Running total', 'r'), ('Note', '')]); d.heads(ws, r, [('Hidden', 'r'), ('Total', 'r'), ('Falls', 'r'), ('Rises', 'r')], 6)
        for i, (nm, v, k, t) in enumerate(S):
            z = r + 1 + i; x = z + 1; hot = nm == sl.get('focus'); last = k == 'total' and i; B = 'tint' if hot else None; q = d.f('soft', 11, al='right', num='0.00', fill=B, rule='row'); d.put(ws, z, 1, nm, hot, True); d.put(ws, z, 2, '' if last else v, hot, al='r', num='0.00' if k == 'total' else '+0.00;\u22120.00'); d.calc(ws, z, 3, f'=C{x}' if not i else f'=D{x - 1}' if last else f'=D{x - 1}+C{x}', q); d.put(ws, z, 4, t, hot); g = d.f('soft', 10, al='right', num='0.00;;', rule='row')
            fx = (['=0', f'=D{x}', '=0', '=0'] if k == 'total' else [f'=MIN(D{x - 1},D{x})', '=0', f'=MAX(-C{x},0)', f'=MAX(C{x},0)']); [d.calc(ws, z, 6 + j, q_, g) for j, q_ in enumerate(fx)]
        d.note(ws, r + n + 1, f'{sl["unit"]}. {sl.get("note", "")} Columns G to J feed the chart.'); c = d.chart('column', 'stacked', legend=False, fmt='0.0', lo=0, hi=sl.get('hi')); L = dict(name='Calibri', size=10, bold=True)
        for j, (k, lc) in enumerate((('paper', None), ('a1', 'paper'), ('hi', 'paper'), ('a5', 'paper'))): c.add_series(dict(name=[ws.nm, r, 6 + j], categories=[ws.nm, r + 1, 1, r + n, 1], values=[ws.nm, r + 1, 6 + j, r + n, 6 + j], gap=42, **(dict(fill=dict(none=True), border=dict(none=True)) if j == 0 else dict(fill=dict(color=C(k)), data_labels=dict(value=True, num_format='0.00;;', font=dict(L, color=C(lc)))))))
        d.place(ws, r + n + 3, 1, c, 980, 340, plain(sl['title']))
    def s_flowmap(d, sl):
        co = sl['cols']; ws = d.sheet(NAMES['flowmap'], sl['title'], sl['lead'], [20, 20, 13, 3] + [15] * 6); r = 4; d.heads(ws, r, [('From', ''), ('To', ''), ('Of 100' if '100' in sl['unit'] else 'Amount', 'r')]); n = len(sl['flows']); h = sl.get('hot', [])
        for i, (a, b, v) in enumerate(sl['flows']): z = r + 1 + i; hot = [a, b] == list(h); d.put(ws, z, 1, a, hot, hot); d.put(ws, z, 2, b, hot, hot); d.put(ws, z, 3, v, hot, hot, 'r', '0')
        q = r; rg = lambda c: f'${c}${r + 2}:${c}${r + 1 + n}'
        for l, m in zip(co, co[1:]):
            N = [k[0] for k in m['nodes']]; d.heads(ws, q, [(f'{l["name"]}, to {m["name"].lower()}', '')] + [(k, 'r') for k in N] + [('Total', 'r')], 5); c1 = 6 + len(N)
            for i, (nm, *_) in enumerate(l['nodes']): z = q + 1 + i; d.put(ws, z, 5, nm, b=True); [d.calc(ws, z, 6 + j, f'=SUMIFS({rg("D")},{rg("B")},$F{z + 1},{rg("C")},{xl_col_to_name(6 + j)}${q + 1})', d.f('soft', 11, al='right', num='0;;"\u00b7"', rule='row')) for j in range(len(N))]; d.calc(ws, z, c1, f'=SUM({rc(z, 6)}:{rc(z, c1 - 1)})', d.f('ink', 11, True, 'right', '0', rule='row'))
            z = q + 1 + len(l['nodes']); ws.write(z, 5, 'Total', d.f('ink', 11, True, top=1)); [d.calc(ws, z, j, f'=SUM({rc(q + 1, j)}:{rc(z - 1, j)})', d.f('ink', 11, True, 'right', '0', top=1)) for j in range(6, c1 + 1)]; ws.conditional_format(q + 1, 6, z - 1, c1 - 1, dict(type='2_color_scale', min_color='#FFFFFF', max_color='#' + tint(d.P['accent2'], .55))); q = z + 3
        ws.set_column(5, 5, 26); ws.wd[5] = 26; d.note(ws, r + n + 2, sl.get('note', 'Sample figures.'))
    def s_heat(d, sl):
        V = sl['values']; nc = len(V[0]); ws = d.sheet(NAMES['heat'], sl['title'], sl['lead'], [10] + [5.2] * nc + [11, 9]); r = 4; ws.set_row(r, 24); ws.write(r, 1, 'Day', d.f('ink', 11, True, rule='head')); [ws.write(r, 2 + i, sl['cols'][i], d.f('ink', 10, True, 'center', rule='head')) for i in range(nc)]; ws.write(r, nc + 2, sl.get('total_name', 'Total'), d.f('ink', 11, True, 'right', rule='head')); ws.write(r, nc + 3, 'Share', d.f('ink', 11, True, 'right', rule='head')); n = len(V); sc = sl.get('scale', 1); T = xl_col_to_name(nc + 2)
        for j, row in enumerate(V):
            z = r + 1 + j; ws.set_row(z, 26); ws.write(z, 1, sl['rows'][j], d.f('ink', 11, True)); [ws.write(z, 2 + i, round(v * sc, 1), d.f('ink', 9.5, al='center', num='0')) for i, v in enumerate(row)]; d.calc(ws, z, nc + 2, f'=SUM({rc(z, 2)}:{rc(z, nc + 1)})', d.f('ink', 11, True, 'right', '#,##0')); d.calc(ws, z, nc + 3, f'={T}{z + 1}/SUM({T}${r + 2}:{T}${r + 1 + n})', d.f('soft', 11, al='right', num='0%'))
        z = r + 1 + n; ws.write(z, 1, sl['all'], d.f('ink', 11, True, top=1)); [d.calc(ws, z, c, f'=SUM({rc(r + 1, c)}:{rc(z - 1, c)})', d.f('ink', 9.5 if c < nc + 2 else 11, True, 'center' if c < nc + 2 else 'right', '#,##0', top=1)) for c in range(2, nc + 3)]; ws.write_blank(z, nc + 3, None, d.f(top=1)); hv = f'$C${r + 2}:${xl_col_to_name(nc + 1)}${z}'
        ws.conditional_format(r + 1, 2, z - 1, nc + 1, dict(type='formula', criteria=f'=C{r + 2}>=LARGE({hv},3)', format=d.wb.add_format(dict(bg_color='#' + d.P['accent3'], font_color='#FFFFFF', bold=True)), stop_if_true=True)); ws.conditional_format(r + 1, 2, z - 1, nc + 1, dict(type='2_color_scale', min_color='#' + tint(d.P['accent2'], .10), max_color='#' + tint(d.P['accent2'], .92))); d.note(ws, z + 1, sl['peak_text'] + '. The three highest are marked. ' + sl['note'])
        c = d.chart('column', legend=False); c.add_series(dict(name=sl['all'], categories=[ws.nm, r, 2, r, nc + 1], values=[ws.nm, z, 2, z, nc + 1], fill=dict(color=C('a1')), gap=30)); d.place(ws, z + 3, 1, c, 1080, 230, plain(sl['title']))
    def s_funnel(d, sl):
        ws = d.sheet(NAMES['funnel'], sl['title'], sl['lead'], [24, 26, 13, 13, 16, 16]); r = 4; S = sl['steps']; n = len(S); d.heads(ws, r, [('Step', ''), ('Detail', ''), (sl['who'], 'r'), ('Leave here', 'r'), ('Go on', 'r'), ('Of all who open', 'r')])
        for i, (nm, v, t) in enumerate(S):
            z = r + 1 + i; x = z + 1; hot = i == sl.get('focus'); q = lambda f_: d.f('soft', 11, al='right', num=f_, fill='tint' if hot else None, rule='row'); d.put(ws, z, 1, nm, hot, True); d.put(ws, z, 2, t, hot); d.put(ws, z, 3, v, hot, hot, 'r', '#,##0'); (d.calc(ws, z, 4, f'=D{x}-D{x + 1}', q('#,##0')), d.calc(ws, z, 5, f'=D{x + 1}/D{x}', q('0%'))) if i < n - 1 else [ws.write_blank(z, c, None, q('0')) for c in (4, 5)]; d.calc(ws, z, 6, f'=D{x}/D${r + 2}', q('0%'))
        d.note(ws, r + n + 1, sl.get('note')); c = d.chart('bar', legend=False, lo=0, grid=False); c.add_series(dict(name=sl['who'], categories=[ws.nm, r + 1, 1, r + n, 1], values=[ws.nm, r + 1, 3, r + n, 3], fill=dict(color=C('a1')), gap=36, points=[dict(fill=dict(color=C('hi'))) if i == sl.get('focus') else None for i in range(n)], data_labels=dict(value=True, position='inside_end', font=dict(name='Calibri', size=11, bold=True, color=C('paper'))))); d.place(ws, r + n + 3, 1, c, 800, 290, plain(sl['title']))
    def s_matrix(d, sl):
        co = sl['cols']; ws = d.sheet(NAMES['matrix'], sl['title'], sl['lead'], [22, 40] + [z for q in co for z in ((14, 14) if any(isinstance(R['cells'][co.index(q)], (list, tuple)) for R in sl['rows']) else (28,))]); r = 4; h = [('Option', ''), ('How it works', '')]; bars = []
        for j, q in enumerate(co): h.append((q[0], '')); isinstance(sl['rows'][0]['cells'][j], (list, tuple)) and (bars.append(len(h) + 1), h.append(('0 to 1', '')))
        d.heads(ws, r, h); n = len(sl['rows'])
        for i, R in enumerate(sl['rows']):
            z = r + 1 + i; ws.set_row(z, 30); hot = bool(R.get('pick')); d.put(ws, z, 1, R['name'], hot, True); d.put(ws, z, 2, R['how'], hot); c = 3
            for v in R['cells']:
                d.put(ws, z, c, v[0] if isinstance(v, (list, tuple)) else v, hot); c += 1
                if isinstance(v, (list, tuple)): d.put(ws, z, c, v[1], hot, al='r', num='0.00'); c += 1
        [ws.conditional_format(r + 1, c, r + n, c, dict(type='data_bar', bar_only=True, bar_solid=True, bar_color='#' + d.P['accent1'], bar_border_color='#' + d.P['accent1'], min_type='num', min_value=0, max_type='num', max_value=1)) for c in bars]; d.note(ws, r + n + 1, sl.get('note', '') + ' Each bar is a number from 0 to 1 in its own cell: type a new one and it redraws.')
    def s_plan(d, sl):
        if not all(p in MONTHS for p in sl['periods']):
            ws = d.sheet(NAMES['plan'], sl['title'], sl['lead'], [22, 18, 28, 14, 14, 12]); r = 4; d.heads(ws, r, [('Work', ''), ('Owner', ''), ('Task', ''), ('Starts in', ''), ('Ends in', ''), ('No slack', 'c')]); z = r; P = sl['periods']; nm = lambda v, e=0: P[min(len(P) - 1, int(v - (1e-9 if e else 0)))]
            for R in sl['rows']:
                for a, b, t, k in R['bars'] + [[g[0], g[0], g[1], 'crit'] for g in R['gates']]: z += 1; hot = t == sl['focus']; [d.put(ws, z, 1 + i, v, hot, i == 0) for i, v in enumerate((R['name'], R['owner'], t, nm(a), nm(b, 1)))]; d.put(ws, z, 6, 'Yes' if k else 'No', hot, al='c')
            d.note(ws, z + 1, sl['note']); return
        y0 = dt.date.fromisoformat(sl.get('start') or f'{dt.date.today().year + 1}-{MONTHS.index(sl["periods"][0]) + 1 if sl["periods"][0] in MONTHS else 1:02d}-01')
        def day(v, end=False): m = int(v - 1e-9) if end else int(v); q = y0.month - 1 + m; Y, M = y0.year + q // 12, q % 12 + 1; k = calendar.monthrange(Y, M)[1]; return dt.date(Y, M, max(1, min(k, round((v - m) * k + (0 if end else 1)))))
        rows = []; [rows.extend([(R['name'], R['owner'], b[2], day(b[0]), day(b[1], True), b[3] == 'crit', False) for b in R.get('bars', [])] + [(R['name'], R['owner'], g[1], day(g[0]), day(g[0]), True, True) for g in R.get('gates', [])]) for R in sl['rows']]; nw = round(len(sl['periods']) * 30.5 / 7) + 1; mon = y0 - dt.timedelta(y0.weekday()); ws = d.sheet(NAMES['plan'], sl['title'], sl['lead'], [18, 15, 20, 11, 11, 7, 10] + [3.3] * nw); r = 5; ws.freeze_panes(r + 1, 4); D = 'd mmm yy'
        d.heads(ws, r, [('Work', ''), ('Owner', ''), ('Task', ''), ('Starts', 'r'), ('Ends', 'r'), ('Days', 'r'), ('No slack', 'c')]); W = [mon + dt.timedelta(7 * i) for i in range(nw)]; hd = d.f('soft', 8.5, al='center', num='d', rule='head'); [ws.write_datetime(r, 8, dt.datetime.combine(W[0], dt.time()), hd)] + [d.calc(ws, r, 8 + i, f'={rc(r, 7 + i)}+7', hd) for i in range(1, nw)]; seen = set()
        for i, q in enumerate(W): k = (q + dt.timedelta(6)).strftime('%B') if i == 0 else q.strftime('%B') if q.day <= 7 else None; k and k not in seen and (seen.add(k), ws.write(r - 1, 8 + i, k, d.f('ink', 11, True)))
        for i, (a, o, t, s, e, cr, gate) in enumerate(rows):
            z = r + 1 + i; x = z + 1; ws.set_row(z, 24); hot = t == sl.get('focus'); B = 'tint' if hot else None; d.put(ws, z, 1, a if not i or rows[i - 1][0] != a else '', hot, True); d.put(ws, z, 2, o if not i or rows[i - 1][0] != a else '', hot); d.put(ws, z, 3, t, hot, hot); [ws.write_datetime(z, c, dt.datetime.combine(v, dt.time()), d.f('soft', 11, al='right', num=D, fill=B, rule='row')) for c, v in ((4, s), (5, e))]; d.calc(ws, z, 6, f'=F{x}-E{x}+1', d.f('soft', 11, al='right', num='0', fill=B, rule='row')); d.put(ws, z, 7, 'Yes' if cr else 'No', hot, al='c'); [ws.write_blank(z, 8 + j, None, d.f(rule='row')) for j in range(nw)]
        a, b = r + 1, r + len(rows); hit = f'AND(I${r + 1}<=$F{a + 1},I${r + 1}+6>=$E{a + 1})'; ws.data_validation(a, 7, b, 7, dict(validate='list', source=['Yes', 'No'])); [ws.conditional_format(a, 8, b, 7 + nw, dict(type='formula', criteria=f'=AND({hit},{w})', format=d.wb.add_format(dict(bg_color='#' + c, font_color='#' + c)), stop_if_true=True)) for w, c in (('$G%d=1' % (a + 1), d.P['accent3']), ('$H%d="Yes"' % (a + 1), d.P['accent1']), ('TRUE', tint(d.P['accent2'], .6)))]; d.note(ws, b + 1, 'Change a date and the bars move. Dark bars have no slack; one-day gates are gold. ' + sl.get('note', ''))
    def s_risk(d, sl):
        W1, W2 = ['Rare', 'Unlikely', 'Possible', 'Likely', 'Certain'], ['Slight', 'Low', 'Medium', 'High', 'Severe']; ws = d.sheet(NAMES['risk'], sl['title'], sl['lead'], [5, 30, 12, 10, 10, 13, 13, 11, 44, 14, 17]); r = 4; R = sl['risks']; n = len(R); d.heads(ws, r, [('No.', 'c'), ('Risk', ''), ('How likely', 'c'), ('Harm', 'c'), ('Score', 'c'), ('Likely after', 'c'), ('Harm after', 'c'), ('Score after', 'c'), ('What we do', ''), ('Owner', ''), ('When', '')])
        for i, q in enumerate(R):
            z = r + 1 + i; x = z + 1; ws.set_row(z, 38); t = q.get('to', [q['p'], q['i']]); d.put(ws, z, 1, i + 1, al='c', num='0'); d.put(ws, z, 2, q['name'], b=True); [d.put(ws, z, c, v + 1, al='c', num='0') for c, v in ((3, q['p']), (4, q['i']), (6, t[0]), (7, t[1]))]; [d.calc(ws, z, c, f'={a}{x}*{b}{x}', d.f('ink', 12, True, 'center', '0', rule='row')) for c, a, b in ((5, 'D', 'E'), (8, 'G', 'H'))]; [d.put(ws, z, c, q[k]) for c, k in ((9, 'do'), (10, 'owner'), (11, 'when'))]
        for c in (5, 8): [ws.conditional_format(r + 1, c, r + n, c, dict(type='cell', criteria='>=', value=v, format=d.wb.add_format(dict(bg_color='#' + b, font_color='#' + f_)), stop_if_true=True)) for v, b, f_ in ((15, d.P['accent3'], 'FFFFFF'), (8, tint(d.P['accent2'], .45), d.P['dk1']), (1, tint(d.P['accent2'], .16), d.P['dk1']))]
        ws.data_validation(r + 1, 3, r + n, 4, dict(validate='integer', criteria='between', minimum=1, maximum=5)); ws.data_validation(r + 1, 6, r + n, 7, dict(validate='integer', criteria='between', minimum=1, maximum=5)); d.note(ws, r + n + 1, 'Score is likely times harm, each from 1 to 5. Fifteen or more needs a decision. ' + sl.get('note', '')); q = r + n + 3; ws.write(q, 2, 'Where the risks sit now', d.f('ink', 14, True))
        for i in range(5):
            z = q + 1 + i; ws.set_row(z, 30); ws.write(z, 2, W2[4 - i], d.f('ink', 11, al='right', ind=1))
            for j in range(5): s = (j + 1) * (5 - i); d.calc(ws, z, 3 + j, f'=COUNTIFS($D${r + 2}:$D${r + 1 + n},{j + 1},$E${r + 2}:$E${r + 1 + n},{5 - i})', d.f('ink', 13, True, 'center', '0;;', '#' + tint(d.P['accent2'], .08 + .5 * (s / 25)), 'row'))
        [ws.write(q + 6, 3 + j, w, d.f('ink', 10, al='center')) for j, w in enumerate(W1)]
    def s_cards(d, sl): d.s_table(dict(sl, cols=[['Name', 1.6], ['State', 1.4], ['Detail', 4.4]], rows=[[q['name'], q.get('state', ''), ' '.join([q['text']] + [f'{a}: {b}.' for a, b in q.get('facts', [])]).strip()] for q in sl['items']], focus=None))
    def s_versus(d, sl): d.s_table(dict(sl, cols=[['', 2]] + [[q['name'], 2.8] for q in sl['sides']], rows=[list(map(str, r)) for r in sl['rows']], focus=None))
    def s_batch(d, sl): d.s_table(dict(sl, cols=[['Group', 1.8], [sl['unit'].capitalize() or 'Count', 1, 'r'], ['Leaves as', 1.8], ['How', 2.4]], rows=[[q['name'], q['n'], q['out'], q.get('how', '')] for q in sl['groups']], focus=None))
    def s_table(d, sl):
        ws = d.sheet(sl.get('sheet', NAMES['table']), sl['title'], sl['lead'], [c[1] * 14 for c in sl['cols']]); r = d.drawing(ws, sl, 4) if sl['page'] in ('cards', 'versus', 'batch') else 4; d.heads(ws, r, [(c[0], c[2] if len(c) > 2 else '') for c in sl['cols']]); n = len(sl['rows'])
        for i, R in enumerate(sl['rows']): ws.set_row(r + 1 + i, 34); [d.put(ws, r + 1 + i, 1 + j, v, i == sl.get('focus'), j == 0, 'r' if len(sl['cols'][j]) > 2 and sl['cols'][j][2] == 'r' else None) for j, v in enumerate(R)]
        ws.autofilter(r, 1, r + n, len(sl['cols'])); r == 4 and ws.freeze_panes(r + 1, 2); d.note(ws, r + n + 1, sl.get('note'))
    def s_end(d, sl):
        ws = d.sheet(NAMES['end'], sl['title'], sl.get('lead', 'Choose a state for each one.'), [28, 60, 16, 16, 14], 'hi'); r = 4; d.heads(ws, r, [('Decision', ''), ('Why', ''), ('Who', ''), ('When', ''), ('State', '')]); n = len(sl['items'])
        for i, q in enumerate(sl['items']): z = r + 1 + i; ws.set_row(z, 40); [d.put(ws, z, 1 + j, q.get(k, ''), i == 0, j == 0) for j, k in enumerate(('do', 'why', 'who', 'when'))]; d.put(ws, z, 5, 'Open', i == 0)
        ws.data_validation(r + 1, 5, r + n, 5, dict(validate='list', source=['Open', 'Yes', 'No', 'Later'])); ws.conditional_format(r + 1, 5, r + n, 5, dict(type='cell', criteria='==', value='"Yes"', format=d.wb.add_format(dict(font_color='#' + d.P['accent6'], bold=True))))
    # ---- first sheet
    def data(d, sl):
        """The numbers behind the first sheet: the main chart, then every other line that has the same length."""
        m = sl['main']; F = sl['figures']; n = len(m['cats']); cols = []                  # name, unit, values, is it a share
        def add(nm, un, v): pc = '%' in un; cols.append((nm, un, v, pc)); return len(cols) - 1
        same = lambda v: next((i for i, c in enumerate(cols) if c[2] == v), None); fig = lambda v: next((f for f in F if f['spark'] == v), None)
        for z in 'ab': f = fig(m[z][2]); add(f['label'] if f else m[z][0], '%' if f and '%' in f['value'] else m[z][1], m[z][2])
        at = [None if len(f['spark']) != n else i if (i := same(f['spark'])) is not None else add(f['label'], '%' if '%' in f['value'] else '', f['spark']) for f in F]
        tr = next((s for s in d.spec['slides'] if s['page'] == 'trend' and s['now'] == m['a'][2] and s['last']), None); tr and add(tr['last_name'], m['a'][1], tr['last'])
        ws = d.sheet('Data', m['title'] or 'The numbers behind the charts', sl['lead'], [12] + [18] * (len(cols) + (tr is not None))); r = 4; d.heads(ws, r, [(tr['each'] if tr and tr['each'] else 'Period', 'c')] + [(c[0], 'r') for c in cols] + ([('Above', 'r')] if tr else []))
        for i in range(n):
            z = r + 1 + i; hot = i == m['mark']; q = m['cats'][i]; d.put(ws, z, 1, int(q) if str(q).isdigit() else q, hot, True, 'c', '0')
            for j, (_, _, v, pc) in enumerate(cols): k = dec(v); d.put(ws, z, 2 + j, v[i] / 100 if pc else v[i], hot, al='r', num='#,##0' + ('.' + '0' * k if k else '') + ('%' if pc else ''))
            if tr: d.calc(ws, z, 2 + len(cols), f'=C{z + 1}/{rc(z, 1 + len(cols))}-1', d.f('soft', 11, al='right', num='0%', fill='tint' if hot else None, rule='row'))
        ws.freeze_panes(r + 1, 2); d.note(ws, r + n + 1, ' '.join(q for q in ((f'{m["mark_text"]} at the marked row.' if m['mark_text'] else ''), '. '.join(f'{c[0]}: {c[1]}' for c in cols[:2] if c[1] and c[1] != '%') + '.', sl['note']) if q and q != '.')); d.wk = ws; return r, n, cols, at, tr
    def overview(d, sl):
        cv = d.spec['slides'][0]; cv = cv if cv['page'] == 'cover' else dict(title=d.spec['title'], lead='', control=[['Author', d.spec.get('author', '')]]); ws = d.sheet('Overview', cv['title'], cv['lead'], [19.5] * 11); d.links.pop(); d.ov = ws; ws.write(3, 1, '   \u00b7   '.join(f'{a}: {b}' for a, b in cv['control']), d.f('soft', 10)); ws.set_row(3, 20); r = 5; d.at = (r, 1); d.kpi = []
        if not sl: return
        R, n, cols, at, tr = d.data(sl); d.links.pop(); F = sl['figures']; w = 'Data'; g = lambda c: f"'{w}'!${xl_col_to_name(c)}${R + 2}:${xl_col_to_name(c)}${R + 1 + n}"; T = dict(name='Calibri', size=10, color=C('soft')); [ws.set_row(r + z, (24, 44, 20, 34)[z]) for z in range(4)]
        for j, f in enumerate(F):
            c = 1 + j * 3; nv = number(f['value']); hot = f.get('hot'); fx = None; [ws.write_blank(r + z, c + q, None, d.f(fill='tint')) for z in range(4) for q in range(2)]; ws.write(r, c, f['label'], d.f('ink', 12, True, fill='tint', ind=1))
            q = d.f('hi' if hot else 'ink', 30, num=nv[1] if nv else None, fill='tint', font='Calibri Light', al='left', ind=1); ws.merge_range(r + 1, c, r + 1, c + 1, '', q); v = nv[0] if nv else f['value']
            if nv and at[j] is not None:                     # a formula only when it gives the figure the page states
                a, pc, wt = cols[at[j]][2], cols[at[j]][3], cols[0][2]; vv = v * 100 if pc else v; tol = .6 * 10 ** -dec([float(re.sub(r'[^\d.]', '', f['value']))], 6); me, w0 = g(2 + at[j]), g(2)
                fx = next((x for x, y in ((f'=SUM({me})', sum(a)), (f'=SUMPRODUCT({me},{w0})/SUM({w0})', sum(p * z for p, z in zip(a, wt)) / (sum(wt) or 1)), (f"='{w}'!{xl_col_to_name(2 + at[j])}{R + 1 + n}", a[-1]), (f'=AVERAGE({me})', sum(a) / len(a))) if abs(y - vv) < tol), None); fx and d.kpi.append((rc(r + 1, c), v, tol / (100 if pc else 1), f['label']))
                ws.add_sparkline(r + 3, c, dict(range=me, series_color=C('hi' if hot else 'a1'), last_point=True, last_color=C('ink'), weight=2.25))
            d.calc(ws, r + 1, c, fx, q) if fx else ws.write(r + 1, c, v, q); word = f' on {sl["compare"]}' if sl['compare'] else ''; grow = tr and at[j] == 0 and number(f['delta'])
            if grow and abs(sum(tr['now']) / sum(tr['last']) - 1 - grow[0]) < .006: d.calc(ws, r + 2, c, f'=SUM({g(2)})/SUM({g(1 + len(cols))})-1', d.f('soft', 10.5, num=f'+0%"{word}";\u22120%"{word}"', fill='tint', al='left', ind=1))
            elif f['delta']: ws.write(r + 2, c, f['delta'].replace('-', '\u2212') + word, d.f('soft', 10.5, fill='tint', ind=1))
            ws.merge_range(r + 3, c, r + 3, c + 1, '', d.f(fill='tint'))
        [(ws.set_column(3 + j * 3, 3 + j * 3, 2.2), ws.wd.__setitem__(3 + j * 3, 2.2)) for j in range(3)]; r += 5; m, b, o = sl['main'], sl['bars'], sl['ring']; un = lambda k: cols[k][0] + (', percent' if cols[k][3] else f', {cols[k][1]}' if cols[k][1] else ''); ax = lambda k, top: dict(num_font=T, num_format='0.0%' if cols[k][3] else '#,##0' + ('.0' if dec([m['ab'[k] + 'step']]) else ''), min=0, max=top / 100 if cols[k][3] else top, line=dict(none=True)); hd = lambda t: dict(name=t, layout=dict(x=.02, y=.02), overlay=False, name_font=dict(name='Calibri', size=13, bold=True, color=C('ink')))
        c = d.chart('column'); c.add_series(dict(name=un(0), categories=[w, R + 1, 1, R + n, 1], values=[w, R + 1, 2, R + n, 2], fill=dict(color=Color.theme(5, 3)), gap=44)); c.set_y_axis(dict(ax(0, m['ahi']), major_gridlines=dict(visible=True, line=dict(color='#E4E8EE', width=.5)))); l = d.wb.add_chart(dict(type='line')); l.add_series(dict(name=un(1), categories=[w, R + 1, 1, R + n, 1], values=[w, R + 1, 3, R + n, 3], y2_axis=True, line=dict(color=C('hi'), width=2.75))); l.set_y2_axis(dict(ax(1, m['bhi']), major_gridlines=dict(visible=False))); c.combine(l); c.set_title(hd(m['title'] or cols[0][0])); d.place(ws, r, 1, c, 584, 330, un(0) + ' and ' + un(1))
        z = r + 18; d.heads(ws, z, [(b['title'], ''), ('Share', 'r')]); d.heads(ws, z, [(o['title'], ''), ('Share', 'r')], 4)
        for q, c0 in ((b, 1), (o, 4)): [(d.put(ws, z + 1 + i, c0, k, b=True), d.put(ws, z + 1 + i, c0 + 1, v / 100, al='r', num='0%')) for i, (k, v) in enumerate(zip(q['cats'], q['values']))]
        c = d.chart('bar', legend=False, fmt='0%', lo=0, grid=False); nb = len(b['cats']); c.add_series(dict(name=b['title'], categories=[ws.nm, z + 1, 1, z + nb, 1], values=[ws.nm, z + 1, 2, z + nb, 2], gap=60, fill=dict(color=C('a2')), points=[dict(fill=dict(color=C('a1')))], data_labels=dict(value=True, num_format='0%', font=dict(name='Calibri', size=10, bold=True, color=C('ink'))))); c.set_x_axis(dict(visible=False, major_gridlines=dict(visible=False))); c.set_title(hd(b['title'])); d.place(ws, r, 7, c, 283, 330, b['title'])
        c = d.wb.add_chart(dict(type='doughnut')); nr = len(o['cats']); c.add_series(dict(name=o['title'], categories=[ws.nm, z + 1, 4, z + nr, 4], values=[ws.nm, z + 1, 5, z + nr, 5], points=[dict(fill=dict(color=C(k)), border=dict(color=C('paper'), width=1.5)) for k in ('a1', 'a5', 'a4', 'a2', 'good')[:nr]])); c.set_hole_size(64); c.set_chartarea(dict(border=dict(none=True))); c.set_legend(dict(position='bottom', font=T)); c.set_title(hd(o['title'])); d.place(ws, r, 10, c, 283, 330, o['title']); d.at = (z, 7)
    def s_control(d, sl):
        S = d.spec; ws = d.sheet('Control', sl['title'], sl['lead'], [16, 20, 22, 60]); r = 4; d.heads(ws, r, [('Fact', ''), ('', ''), ('', '')]); c = S['slides'][0].get('control', [])
        for i, (a, b) in enumerate(q for q in c if not q[0].startswith('Review')): d.put(ws, r + 1 + i, 1, a, b=True); ws.write(r + 1 + i, 2, b, d.f('soft', 11, ind=1))
        r += len(c) + 3
        if S['reviewers']: d.heads(ws, r, [('Reviewer', ''), ('Role', ''), ('Date', '')]); [d.put(ws, r + 1 + i, 1 + j, q[k], b=j == 0) for i, q in enumerate(S['reviewers']) for j, k in enumerate(('name', 'role', 'date'))]; r += len(S['reviewers']) + 3
        d.heads(ws, r, [('Version', ''), ('Date', ''), ('Author', ''), ('What changed', '')]); [ws.write(r + 1 + i, 1 + j, v, d.f('ink' if j == 0 else 'soft', 11, j == 0, rule='row', ind=int(j > 0), wrap=j == 3)) for i, h in enumerate(S['history']) for j, v in enumerate(h)]; r += len(S['history']) + 2
        if S['summary']: ws.write(r, 1, 'In short', d.f('ink', 12, True)); ws.merge_range(r + 1, 1, r + 1, 4, (S['summary'] if isinstance(S['summary'], str) else ' '.join(S['summary'])).replace('**', ''), d.f('soft', 11, wrap=True, va='top')); ws.set_row(r + 1, 74); r += 3
        if d.brand and d.brand.get('notice'): ws.write(r, 1, 'Notice', d.f('ink', 12, True)); ws.merge_range(r + 1, 1, r + 1, 4, d.brand['notice'], d.f('soft', 9.5, wrap=True, va='top')); ws.set_row(r + 1, 118)
    def index(d):
        ws, (r, c) = d.ov, d.at; d.heads(ws, r, [('Sheet', ''), ('What it shows', ''), ('', ''), ('', '')], c); d.links.insert(0, ('Data', 'The numbers behind the charts')) if hasattr(d, 'wk') else None
        for i, (n, t) in enumerate(d.links): z = r + 1 + i; ws.write_url(z, c, f"internal:'{n}'!A1", d.f('a1', 11, True, ind=1), n, f'Open {n}'); ws.write(z, c + 1, t, d.f('soft', 11, ind=1))
    # ---- finish
    def fill(d, w):
        """The printed sheet takes the shape of the paper, and the band runs its whole width."""
        last = max(w.edge[0], w.dim_rowmax or 0); high = sum(w.row_sizes[i][0] if i in w.row_sizes else 19 for i in range(last + 1)) * 4 / 3; wide = lambda n: sum((w.wd[i] if i < len(w.wd) else 8.43) * 7 + 5 for i in range(n + 1)); n = w.edge[1] if w is not d.ov or w.charts else 5; wd = wide(n); land = min(10.89 / wd, 7.27 / high) >= min(7.47 / wd, 10.69 / high); w.set_landscape() if land else w.set_portrait(); need = high * (10.89 / 7.27 if land else 7.47 / 10.69)
        while wide(n) < need * .97: n += 1
        w.print_area(0, 0, last, n); w.images[0]._x_scale = max(wide(n), 1940) / 2600
    def close(d):
        [d.fill(w) for w in d.all]; d.wb.close(); src = zipfile.ZipFile(d.out); tmp = d.out + '.tmp'
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
            for i in src.infolist():
                b = src.read(i)
                if i.filename == 'xl/theme/theme1.xml': b = theme_xml(b.decode(), d.P).encode()
                elif re.fullmatch(r'xl/drawings/drawing\d+\.xml', i.filename) and b'OPALINE:' in b: b = re.sub(r'<xdr:(twoCell|oneCell|absolute)Anchor\b(?:(?!</xdr:\1Anchor>).)*?OPALINE:(\d+);.*?</xdr:\1Anchor>', lambda m: d.draws[int(m[2])], b.decode(), flags=re.S).encode()
                elif i.filename.startswith('xl/charts/'): b = re.sub(rb'(<a:schemeClr val="accent\d">)(<a:lumMod val="\d+"/><a:lumOff val="[3-9]\d{4}"/>)', rb'\1<a:satMod val="50000"/>\2', b)
                elif not d.cache and i.filename.startswith('xl/worksheets/sheet'): b = re.sub(rb'(</f>)<v>0</v>', rb'\1', b)
                z.writestr(i, b)
        src.close(); os.replace(tmp, d.out)


MONTHS = deck.MONTHS
def tint(h, k): return ''.join('%02X' % round(255 - (255 - int(h[i:i + 2], 16)) * k) for i in (0, 2, 4))


def build(spec, look, out, art, brand=None):
    """Two passes: the second stores every formula's answer, so previews that do not calculate still show it."""
    def once(o, cache):
        d = Book(spec, look, o, art, brand, cache); d.overview(next((s for s in spec['slides'] if s['page'] == 'board'), None)); [getattr(d, 's_' + s['page'], d.s_combo)(s) for s in spec['slides'] if hasattr(d, 's_' + s['page']) or s['page'] in MORE]; d.index(); d.ov.activate(); d.close(); return d
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, 'a.xlsx'); once(p, None); q = base.office(p, 'xlsx', os.path.join(t, 'o'))
        if not q: once(out, {}); return out                 # Excel works the answers out when it opens the file
        warnings.simplefilter('ignore'); wb = load_workbook(q, data_only=True); cache = {}
        for ws in wb:
            for row in ws.iter_rows():
                for c in row:
                    v = c.value
                    if v is None: continue
                    if isinstance(v, dt.time): v = 0
                    if isinstance(v, dt.datetime): v = (v - dt.datetime(1899, 12, 30)).days
                    cache[(ws.title, c.coordinate)] = v
    d = once(out, cache)
    for at, v, tol, nm in d.kpi:                             # the workbook must say what the page says
        q = cache.get(('Overview', at))
        if q is None or abs(q - v) > tol: raise ValueError(f'Overview, {nm}: the workbook gives {q}, the content says {v}')
    bad = {k: v for k, v in cache.items() if isinstance(v, str) and v.startswith('#')}
    if bad: raise ValueError(f'Formula errors: {bad}')
    return out
