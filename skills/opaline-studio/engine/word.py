"""A Word report from the same content. Words are real styles, tables are real tables, charts are live charts, drawings are native grouped shapes."""
import copy, io, math, os, re, tempfile, shutil
import numpy as np
from pixels import jpeg
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from docx.shared import Emu, Inches, Pt, RGBColor
from pptx import Presentation
import base, deck, kit, upright
from base import E, X, theme_xml
from content import CODE, MORE, dec, show, tokens
from light import field, frost, palette, seed_of
from scene import Reader, draw_chart
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'; P_ = 'http://schemas.openxmlformats.org/presentationml/2006/main'; a_ = lambda t: f'{{{A}}}{t}'; p_ = lambda t: f'{{{P_}}}{t}'
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup" xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart"')
PW, PH, M = 8.27, 11.69, .80; CW = PW - 2 * M; LM = .60; LW = PH - 2 * LM
HEAD = ('Title', 'Reading', 'Document', 'Basis', 'Page', 'Page scale', 'Page now', 'Footer band'); WIDE = ('combo', 'cards', 'versus', 'batch', 'sequence', 'lanes', 'stack', 'graph', 'model', 'board', 'kinds', 'risk', 'funnel', 'moment', 'bridge', 'flowmap', 'heat', 'matrix', 'plan', 'arch', 'phones', 'journey')
plain = lambda t: re.sub(r'\*\*', '', t).replace('\n', ' ')


def inline(p, t, bold=None):
    """Words with `names` in them: the names stand in Consolas on a light chip with dark letters."""
    for k, q in enumerate(t.split('`') if t.count('`') > 1 else [t]):
        if not q: continue
        u = p.add_run(q); u.bold = bold
        if k % 2: u.font.name = 'Consolas'; u.font.color.rgb = RGBColor.from_string('16233D'); u._r.get_or_add_rPr().append(parse_xml(f'<w:shd {NS} w:val="clear" w:color="auto" w:fill="E7EDF7"/>'))
    return p


def group(rd, items, tree, k, x0, y0, w, h, flat=False, fill='FFFFFF', start=1):
    """The page's own shapes, carried into one Word drawing group. k scales the words; the group scales the shapes."""
    ids = {q['id'] for q in items if q.get('id')}; out = []; n = [start]; J = {'l': 'left', 'ctr': 'center', 'r': 'right'}
    def fixc(e):
        for c in list(e.iter(a_('schemeClr'))):
            if flat: hx, al = rd.colour(c); q = parse_xml(f'<a:srgbClr xmlns:a="{A}" val="{hx}">' + (f'<a:alpha val="{round(al * 100000)}"/>' if al < 1 else '') + '</a:srgbClr>'); c.getparent().replace(c, q)
        return e
    def paras(tb):
        o = ''
        for p in rd.words(tb) or []:
            rs = ''
            for r in p['runs']:
                f = {'light': 'Calibri Light', 'text': 'Calibri', 'mono': 'Consolas'}[r['f']]; th = ''
                if not flat and r['src'] is not None and r['src'].tag == a_('schemeClr') and not len([q for q in r['src'] if q.tag != a_('alpha')]): z = {'tx1': 'text1', 'tx2': 'text2', 'bg1': 'background1', 'bg2': 'background2'}.get(r['src'].get('val'), r['src'].get('val')); th = f' w:themeColor="{z}"'
                rs += f'<w:r><w:rPr><w:rFonts w:ascii="{f}" w:hAnsi="{f}" w:cs="{f}"/>' + ('<w:b/>' if r['b'] else '') + f'<w:color w:val="{r["c"]}"{th}/>' + (f'<w:spacing w:val="{round(r["spc"] * 20 * k)}"/>' if r['spc'] else '') + f'<w:sz w:val="{max(12, int(r["sz"] * k * 2 + .15))}"/></w:rPr><w:t xml:space="preserve">{X(r["t"])}</w:t></w:r>'
            o += f'<w:p><w:pPr><w:spacing w:before="0" w:after="{round(p["after"] * 20 * k)}" w:line="{round(240 * p["line"])}" w:lineRule="auto"/><w:jc w:val="{J[p["al"]]}"/></w:pPr>{rs}</w:p>'
        return o
    for q in items:
        e = tree.get(q.get('id'))
        if q['k'] == 'pic' and PLACE[0]:                    # a picture keeps its place inside the drawing
            n[0] += 1; out.append(f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{q["id"]}" name="{X(q["name"])}" descr="{X(q["alt"])}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{PLACE[0](q["blob"])}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="{E(q["x"])}" y="{E(q["y"])}"/><a:ext cx="{E(q["w"])}" cy="{E(q["h"])}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'); continue
        if q['k'] == 'pic' or e is None and q['k'] != 'shape': continue
        n[0] += 1
        if e is None:                                       # a chart drawn as shapes
            path = ''.join({'M': lambda c: f'<a:moveTo><a:pt x="{E(c[1])}" y="{E(c[2])}"/></a:moveTo>', 'L': lambda c: f'<a:lnTo><a:pt x="{E(c[1])}" y="{E(c[2])}"/></a:lnTo>', 'C': lambda c: '<a:cubicBezTo>' + ''.join(f'<a:pt x="{E(c[i])}" y="{E(c[i + 1])}"/>' for i in (1, 3, 5)) + '</a:cubicBezTo>', 'Z': lambda c: '<a:close/>'}[c[0]](c) for p in q['paths'] for c in p); col = lambda h_, al: f'<a:srgbClr val="{h_}"><a:alpha val="{round(al * 100000)}"/></a:srgbClr>'; f = q['fill']
            fl = '<a:noFill/>' if not f else f'<a:solidFill>{col(f[1], f[2])}</a:solidFill>' if f[0] == 'solid' else '<a:gradFill><a:gsLst>' + ''.join(f'<a:gs pos="{round(g[0] * 100000)}">{col(g[1], g[2])}</a:gs>' for g in f[1]) + f'</a:gsLst><a:lin ang="{round(f[2] * 60000)}" scaled="0"/></a:gradFill>'; l = q['line']; lnx = f'<a:ln w="{round(l["w"] * 12700 * k)}"><a:solidFill>{col(l["c"], l["a"])}</a:solidFill></a:ln>' if l else '<a:ln><a:noFill/></a:ln>'
            tx = ''
            if q['text']: r = q['text'][0]['runs'][0]; tx = f'<wps:txbx><w:txbxContent><w:p><w:pPr><w:spacing w:before="0" w:after="0"/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:color w:val="{r["c"]}"/><w:sz w:val="{max(12, round(r["sz"] * k * 2))}"/></w:rPr><w:t>{X(r["t"])}</w:t></w:r></w:p></w:txbxContent></wps:txbx>'
            out.append(f'<wps:wsp><wps:cNvPr id="{9000 + n[0]}" name="{X(q["name"])}"/><wps:cNvSpPr/><wps:spPr><a:xfrm><a:off x="{E(q["x"])}" y="{E(q["y"])}"/><a:ext cx="{max(1, E(q["w"]))}" cy="{max(1, E(q["h"]))}"/></a:xfrm><a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{max(1, E(q["w"]))}" h="{max(1, E(q["h"]))}">{path}</a:path></a:pathLst></a:custGeom>{fl}{lnx}</wps:spPr>{tx}<wps:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/></wps:wsp>'); continue
        if q['name'].endswith(' frost'): continue
        sp = fixc(copy.deepcopy(e.find(p_('spPr')))); from lxml import etree
        if e.get('useBgFill') == '1':
            g = sp.find(a_('custGeom')); g = g if g is not None else sp.find(a_('prstGeom')); g.addnext(parse_xml(f'<a:solidFill xmlns:a="{A}"><a:srgbClr val="{fill}"/></a:solidFill>'))
        for l in sp.iter(a_('ln')): l.get('w') and l.set('w', str(max(3175, round(int(l.get('w')) * max(k, .8)))))
        for s_ in sp.iter(a_('outerShdw')): [s_.set(z, str(round(int(s_.get(z)) * k))) for z in ('blurRad', 'dist')]
        if q.get('text') and not q.get('fill') and not q.get('line') and not q.get('bg') and len(q['text']) == 1 and (xf := sp.find(a_('xfrm'))) is not None and not xf.get('rot'):
            r0 = q['text'][0]; ln_ = ''.join(z['t'] for z in r0['runs']); sz_ = max([z['sz'] for z in r0['runs']] or [10]); wd = sum(kit.tw(z['t'], z['sz'], z['b']) for z in r0['runs'])
            if ln_ and wd <= q['w'] + .06 and q['h'] < 2.1 * sz_ * .0172:   # one line: a little room to spare, since Word measures type its own way
                o_, x_ = xf.find(a_('off')), xf.find(a_('ext')); gw, gh = E(max(.12, wd * .14)), E(max(0, sz_ * .0205 - q['h']) + .04); al = r0['al']; x_.set('cx', str(int(x_.get('cx')) + gw)); x_.set('cy', str(int(x_.get('cy')) + gh)); o_.set('x', str(int(o_.get('x')) - (0 if al == 'l' else gw if al == 'r' else gw // 2))); o_.set('y', str(int(o_.get('y')) - (gh // 2 if q['anchor'] == 'ctr' else gh if q['anchor'] == 'b' else 0))); a_x, b_x = int(o_.get('x')), int(o_.get('x')) + int(x_.get('cx')); lo_, hi_ = max(a_x, min(E(x0), E(q['x']))), min(b_x, max(E(x0 + w), E(q['x'] + q['w']))); o_.set('x', str(lo_)); x_.set('cx', str(hi_ - lo_))      # never past the edge of the drawing, or the whole group shifts
        body = ''.join(etree.tostring(z, encoding='unicode') for z in sp); nm = X(q['name']); i = q['id']
        if q['k'] == 'wire':
            c = ''.join(f'<a:{t} id="{z[0]}" idx="{z[1]}"/>' for t, z in (('stCxn', q['a']), ('endCxn', q['b'])) if z and z[0] in ids); out.append(f'<wps:wsp><wps:cNvPr id="{i}" name="{nm}"/><wps:cNvCnPr>{c}</wps:cNvCnPr><wps:spPr>{body}</wps:spPr><wps:bodyPr/></wps:wsp>'); continue
        tx = paras(e.find(p_('txBody'))) if q['text'] else ''; l, t, r, b = (E(v * k) for v in q['ins']); out.append(f'<wps:wsp><wps:cNvPr id="{i}" name="{nm}"/><wps:cNvSpPr/><wps:spPr>{body}</wps:spPr>' + (f'<wps:txbx><w:txbxContent>{tx}</w:txbxContent></wps:txbx>' if tx else '') + f'<wps:bodyPr rot="0" vert="horz" wrap="{"square" if q["wrap"] else "none"}" lIns="{l}" tIns="{t}" rIns="{r}" bIns="{b}" anchor="{q["anchor"]}" anchorCtr="0"><a:noAutofit/></wps:bodyPr></wps:wsp>')
    return f'<wpg:wgp><wpg:cNvGrpSpPr/><wpg:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{E(w * k)}" cy="{E(h * k)}"/><a:chOff x="{E(x0)}" y="{E(y0)}"/><a:chExt cx="{E(w)}" cy="{E(h)}"/></a:xfrm></wpg:grpSpPr>{"".join(out)}</wpg:wgp>'


PLACE = [None]; LEFT = {}
def left_out(sl, items):
    """Words of the content that the drawing has no room for. They are told, never dropped in silence."""
    norm = lambda t: re.sub(r'[^a-z0-9]+', ' ', str(t).lower()).split(); have = set(norm(' '.join(r['t'] for q in items for p in q.get('text') or [] for r in p['runs']))); KEYS = ('text', 'sub', 'meta', 'top', 'foot', 'name', 'owner', 'when', 'how', 'do', 'says', 'does', 'cats', 'state', 'facts', 'note', 'rows', 'phases')
    def walk(v, k=''):
        if isinstance(v, dict):
            if v.get('kind') in ('svg', 'code', 'image'): return
            if v.get('kind') == 'phone': return walk([str(z[1]) for z in v.get('screen', []) if len(z) > 1 and isinstance(z[1], str)], 'text')
            for a, b in v.items(): a in ('docx', 'data') or walk(b, a)
        elif isinstance(v, list): [walk(b, k) for b in v]
        elif isinstance(v, str) and len(v) > 1 and k in KEYS and [w for w in norm(v) if w not in have]: LEFT.setdefault(plain(sl['title']), []); v in LEFT[plain(sl['title'])] or LEFT[plain(sl['title'])].append(v)
    [walk(v, k) for k, v in sl.items() if k not in ('title', 'lead', 'note', 'doc', 'docx', 'page', 'notes', 'facts')]
class Report:
    def __init__(d, spec, look, art, brand=None):
        d.paper = spec.get('paper') or 'portrait'
        d.spec, d.look, d.art, d.brand = spec, look, art, brand; d.T0 = palette(look, brand); d.T = palette(dict(look, light=True, pal=dict(look['pal'])) if not look['light'] else look, brand); d.P = d.T['scheme']; d.n = 0; d.toc = []; d.fig = 0; d.figs = []; d.sec = any(s['page'] == 'section' for s in spec['slides']); d.deep = d.sec or any(b['type'] == 'h2' for s in spec['slides'] if s['page'] == 'text' for b in s['blocks']); d.doc = Document(); PLACE[0] = lambda b: d.doc.part.get_or_add_image(io.BytesIO(b))[0]; d.setup()
    def st(d, n, sz, c='ink', b=False, before=0, after=0, line=1.0, font='Calibri', keep=False, ind=0):
        S = d.doc.styles; y = S[n] if n in [q.name for q in S] else S.add_style(n, WD_STYLE_TYPE.PARAGRAPH); T = dict(ink=('dk1', 'text1'), soft=('dk2', 'text2'), acc=('accent1', 'accent1'), hi=('accent3', 'accent3'), paper=('lt1', 'background1'))[c]; y.font.name, y.font.size, y.font.bold, y.font.italic = font, Pt(sz), b, False; y.font.color.rgb = RGBColor.from_string(d.P[T[0]]); rp = y.element.get_or_add_rPr(); f = rp.find(qn('w:rFonts')); [f.attrib.pop(qn('w:' + k), None) for k in ('asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme')]; [f.set(qn('w:' + k), font) for k in ('ascii', 'hAnsi', 'cs', 'eastAsia')]; rp.find(qn('w:color')).set(qn('w:themeColor'), T[1])
        p = y.paragraph_format; p.space_before, p.space_after, p.line_spacing, p.keep_with_next, p.left_indent = Pt(before), Pt(after), line, keep, Inches(ind); bd = y.element.pPr.find(qn('w:pBdr')); bd is not None and y.element.pPr.remove(bd); z = rp.find(qn('w:spacing')); z is not None and rp.remove(z); return y
    def setup(d):
        D = d.doc; t = [r.target_part for r in D.part.rels.values() if r.reltype.endswith('/theme')][0]; t._blob = theme_xml(t.blob.decode(), d.P).encode(); c = D.core_properties; c.last_modified_by = d.spec.get('author', ''); c.created = c.modified = __import__('datetime').datetime.now(); c.title, c.author, c.comments, c.keywords = d.spec['title'], d.spec.get('author', ''), '', f'opaline:{d.look["seed"]}'
        d.st('Normal', 11, 'soft', after=8, line=1.18); d.st('Heading 1', 26, 'ink', before=0, after=6, line=.95, font='Calibri Light', keep=True); d.st('Heading 2', 16, 'ink', before=14, after=4, font='Calibri Light', keep=True); d.st('Lead', 13, 'soft', after=10, line=1.14, keep=True); d.st('Caption', 9.5, 'soft', before=5, after=12); d.st('Contents Title', 34, 'ink', after=16, font='Calibri Light'); d.st('Heading 3', 13, 'ink', True, before=10, after=3, keep=True); d.st('Page Title', 26, 'ink', before=0, after=6, line=.95, font='Calibri Light', keep=True); D.styles['Page Title'].element.get_or_add_pPr().append(parse_xml(f'<w:outlineLvl {NS} w:val="1"/>')); d.st('TOC 1', 11.5, 'ink', d.deep, before=6 if d.deep else 0, after=3 if d.deep else 6); d.st('TOC 2', 11, 'soft', after=2, ind=.22); d.st('TOC 3', 10.5, 'soft', after=1, ind=.44); d.st('table of figures', 11, 'soft', after=4); d.st('Front Heading', 13, 'ink', True, before=12, after=4, keep=True); d.st('Notice', 9.5, 'soft', after=6, line=1.12); d.st('Cell', 10.5, 'soft', line=1.05); d.st('Cell Head', 10.5, 'ink', True, line=1.05); d.st('List Bullet', 11, 'soft', line=1.15); d.st('List Number', 11, 'soft', line=1.15); [D.styles[q].element.pPr.remove(e) for q in ('List Bullet', 'List Number') for e in D.styles[q].element.pPr.findall(qn('w:ind'))]; d.st('Header', 9, 'soft'); d.st('Footer', 9, 'soft')
        d.numbers(); z = D.settings.element; q = z.find(qn('w:zoom')); q is not None and q.set(qn('w:percent'), '100'); cp = z.find(qn('w:compat'))
        if cp is None: cp = OxmlElement('w:compat'); z.append(cp)
        [cp.remove(e) for e in cp.findall(qn('w:compatSetting')) if e.get(qn('w:name')) == 'compatibilityMode']; cp.append(parse_xml(f'<w:compatSetting {NS} w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/>'))
    def numbers(d):
        """Headings number themselves: 1, 1.1, 1.1.1. The list is tied to the styles, so a heading added by hand is numbered too."""
        N = d.doc.part.numbering_part.element; st = (['Heading1', 'PageTitle'] if d.sec else ['Heading1']) + ['Heading2', 'Heading3']; RC = f'<w:rPr><w:color w:val="{d.P["accent1"]}" w:themeColor="accent1"/></w:rPr>'; lv = ''.join(f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="{q}"/><w:lvlText w:val="{".".join(f"%{z + 1}" for z in range(i + 1))}"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr>{"" if i == 0 and d.sec else RC}</w:lvl>'.replace('<w:lvlText', '<w:suff w:val="space"/><w:lvlText') for i, q in enumerate(st)); e = parse_xml(f'<w:abstractNum {NS} w:abstractNumId="90"><w:multiLevelType w:val="multilevel"/>{lv}</w:abstractNum>'); f = N.find(qn('w:num')); f.addprevious(e) if f is not None else N.append(e); N.append(parse_xml(f'<w:num {NS} w:numId="90"><w:abstractNumId w:val="90"/></w:num>'))
        for i, q in enumerate(st): next(s for s in d.doc.styles if s.style_id == q).element.get_or_add_pPr().insert(0, parse_xml(f'<w:numPr {NS}><w:ilvl w:val="{i}"/><w:numId w:val="90"/></w:numPr>'))
        d.count = [0] * 4
    # ---- drawings
    def jpg(d, im, q=90): return jpeg(im, q)
    def anchor(d, name, x, y, w, h, uri, inner, behind=True, alt='', rel='page'):
        d.n += 1; return f'<w:r><mc:AlternateContent><mc:Choice Requires="{"wpg" if uri.endswith("Group") else "wps"}">' * uri.endswith(('Group', 'Shape')) + ('<w:r>' if not uri.endswith(('Group', 'Shape')) else '') + f'<w:drawing><wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="{d.n}" behindDoc="{int(behind)}" locked="0" layoutInCell="1" allowOverlap="1"><wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="{rel}"><wp:posOffset>{E(x)}</wp:posOffset></wp:positionH><wp:positionV relativeFrom="{rel}"><wp:posOffset>{E(y)}</wp:posOffset></wp:positionV><wp:extent cx="{E(w)}" cy="{E(h)}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapNone/><wp:docPr id="{d.n}" name="{X(name)}" descr="{X(alt)}"/><wp:cNvGraphicFramePr/><a:graphic><a:graphicData uri="{uri}">{inner}</a:graphicData></a:graphic></wp:anchor></w:drawing>' + ('</mc:Choice></mc:AlternateContent>' if uri.endswith(('Group', 'Shape')) else '') + '</w:r>'
    def inline(d, name, w, h, uri, inner, alt=''):
        d.n += 1; dr = f'<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{E(w)}" cy="{E(h)}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{d.n}" name="{X(name)}" descr="{X(alt)}"/><wp:cNvGraphicFramePr/><a:graphic><a:graphicData uri="{uri}">{inner}</a:graphicData></a:graphic></wp:inline></w:drawing>'
        return f'<w:r><mc:AlternateContent><mc:Choice Requires="wpg">{dr}</mc:Choice></mc:AlternateContent></w:r>' if uri.endswith('Group') else f'<w:r>{dr}</w:r>'
    def picture(d, blob, x, y, w, h, name, alt='', part=None):
        r = (part or d.doc.part).get_or_add_image(io.BytesIO(blob))[0]; d.n += 1; return d.anchor(name, x, y, w, h, 'http://schemas.openxmlformats.org/drawingml/2006/picture', f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{d.n}" name="{X(name)}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{r}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>', alt=alt)
    def put(d, p, xml):
        for e in parse_xml(f'<w:p {NS}>{xml}</w:p>'): p._p.append(e)
        return p
    def draw(d, look, brand, size, make, keep=None):
        """Draw one page off-screen with the slide engine and read it back."""
        F = deck.Folio(dict(d.spec, slides=d.spec['slides']), look, d.art, brand); F.prs.slide_width, F.prs.slide_height = E(size[0]), E(size[1]); F.W, F.H = size; s = base.Slide(F, F.wall('doc', 'page')); make(s); s.morph(); rd = Reader(F.T); pg = rd.page(s.sl); tree = {int(e.find('.//' + p_('cNvPr')).get('id')): e for e in s.sl.shapes._spTree.iter(p_('sp'), p_('cxnSp'))}; return F, s, rd, [q for q in pg['items'] if not q['name'].startswith('Wallpaper') and (F.H > 10 or not (q['y'] > 6.95 and q['name'].startswith('Logo plaque')) and not (q['k'] == 'pic' and q['y'] > 6.95 and q['y'] < 7.5)) and q['name'] not in HEAD and not q['name'].startswith('Side fact') and (keep is None or keep(q))], tree
    # ---- pages
    def cover(d):
        s0 = d.spec['slides'][0]; s0 = s0 if s0['page'] == 'cover' else dict(title=d.spec['title'], lead='', points=[], control=[[k, v] for k, v in (('Author', d.spec.get('author', '')), ('Date', f'{__import__("datetime").date.today():%d %B %Y}'.lstrip('0'))) if v]); L = d.look; im = field(1654, 2338, L['pal'], seed_of(f'{L["seed"]}|cover'), L['light'], 'page' if s0.get('picture') else 'front', 'left'); D = not L['light']
        def make(s):
            s.tree = s.root; base.logo(s, .80, .72, .46); bare = not s0['points']; big_ = max(plain(s0['title']).split('\n'), key=len); s.text('Cover title', .74, 5.1 if bare else 1.75, 6.9, 3.6 if bare else 2.5, kit.rich2(s0['title'], min(74 if bare else 62, kit.fit(big_, 74, 6.7, 34, True)), line=88), 'b'); (lambda: [kit.CUR.__setitem__('lift', kit.CUR['lift'] + kit.CUR['night']), s0['lead'] and s.text('Cover summary', .82, 8.9 if bare else 4.42, 5.6, .95, [kit.rich(s0['lead'], 14.5, 'ink', line=108)]), kit.CUR.__setitem__('lift', kit.CUR['lift'] - kit.CUR['night'])])(); x, y, w, h = .72, 5.62, 6.84, 4.35; it = s0['points']; rh = (h - .72) / max(1, len(it))
            if s0.get('picture') and not it:
                from PIL import Image; a, b = Image.open(s0['picture']).size; q = min(6.6 / a, 4.75 / b); r = s.sl.shapes.add_picture(s0['picture'], E(7.75 - a * q), E(1.25), E(a * q), E(b * q)); r.name = 'Cover picture'; r._element.nvPicPr.cNvPr.set('descr', s0.get('alt', plain(s0['title'])))
            if it:
              with s.group('Card', x, y, w, h):
                kit.pane(s, 'Card', x, y, w, h, .26, lift=1.0); s.text('Card title', x + .30, y + .20, w - .6, .3, [kit.para(kit.run(s0['card'], 13, 'ink', True))], 'ctr'); s.text('Card key', x + w - 2.3, y + .20, 2.0, .3, [kit.para(kit.run(s0['key'], 10, 'soft'), 'r')], 'ctr')
                for j, q in enumerate(it):
                    v, t, u = q[:3]; yy = y + .62 + j * rh; hot = len(q) > 4 and q[4] == 'hot'; s.text(f'{t} value', x + .28, yy, 1.9, .56, [kit.para(kit.big(v, 30, 'hi' if hot else 'ink'))], 'ctr', wrap=False); s.text(t, x + 2.15, yy + .02, w - 2.4, .54, [kit.para(kit.run(t, 13, 'ink', True), line=94), kit.para(kit.run(u, 11, 'soft'), line=96)], 'ctr')
                    if len(q) > 3 and q[3]:
                        a, b = q[3][:2]; m = max(q[3]); full = w - .60; [kit.rule(s, f'{t} tick {i}', x + .30 + full * i / 40, yy + rh - .105, x + .30 + full * i / 40, yy + rh - (.07 if i % 10 else .04), 45) for i in range(41)]; s.sp(f'{t}, before', x + .30, yy + rh - .215, full * a / m, .03, kit.prst('rect'), kit.solid('ink', 26)); s.sp(f'{t}, now', x + .30, yy + rh - .165, full * b / m, .05, kit.prst('rect'), kit.solid('a3' if hot else 'a1'))
            c = s0['control']; need = [max(kit.tw(a, 10), kit.tw(b, 11.5, True), .7) + .22 for a, b in c]; q = min(1, 6.7 / sum(need)); z = max(9.5, 11.5 * q); pad = max(0, 6.7 - sum(need)) / len(c); at = .80
            with kit.lift(): kit.rule(s, 'Control rule', .80, 10.36, 7.47, 10.36, 40)
            for (a, b), w0 in zip(c, need):
              with kit.lift(): s.text(a, at, 10.46, w0 * q, .5, [kit.para(kit.run(a, 10, 'soft'), after=1), kit.para(kit.run(b, z, 'ink', True))])
              at += w0 * q + pad
        F, s, rd, it, tree = d.draw(L, d.brand, (PW, PH), make); q = frost(im, 30, 1.1, -.04 if D else .22, cap=88 if D else None); hx = '%02X%02X%02X' % tuple(int(v) for v in q[1200:2000, 200:1500].reshape(-1, 3).mean(0)); W = PW; V = [z for z in it if z['k'] != 'pic']; X0, Y0 = min(z['x'] for z in V), min(z['y'] for z in V); X1, Y1 = max(z['x'] + z['w'] for z in V), max(z['y'] + z['h'] for z in V); g = group(rd, V, tree, 1.0, X0, Y0, X1 - X0, Y1 - Y0, True, hx); p = d.doc.paragraphs[0] if d.doc.paragraphs else d.doc.add_paragraph(); pc = lambda: ''.join(d.picture(z['blob'], z['x'], z['y'], z['w'], z['h'], z['name'], z['alt']) for z in it if z['k'] == 'pic')
        d.put(p, d.picture(d.jpg(im, 92), 0, 0, PW, PH, 'Cover light', 'Generated blurred light') + d.anchor('Cover', X0, Y0, X1 - X0, Y1 - Y0, 'http://schemas.microsoft.com/office/word/2010/wordprocessingGroup', g, True, plain(s0['title'])) + pc()); s = d.doc.sections[0]; s.page_width, s.page_height = Inches(PW), Inches(PH); s.left_margin = s.right_margin = Inches(M); s.top_margin = Inches(1.0); s.bottom_margin = Inches(.9); s.header_distance = Inches(.42); s.footer_distance = Inches(.42)
    def turned(d, sl):
        """Which way a page stands. Upright, unless the user asked: paper is portrait, mixed (wide drawings lie across) or landscape; one page can say so for itself."""
        p = sl.get('paper') or d.paper; return p == 'landscape' or p == 'mixed' and (sl['page'] in WIDE or sl['page'] in MORE)
    def section(d, wide):
        s = d.doc.sections[-1]; now = s.orientation == WD_ORIENT.LANDSCAPE
        if len(d.doc.sections) > 1 and now == wide: return False
        s = d.doc.add_section(WD_SECTION.NEW_PAGE); s.orientation = WD_ORIENT.LANDSCAPE if wide else WD_ORIENT.PORTRAIT; s.page_width, s.page_height = (Inches(PH), Inches(PW)) if wide else (Inches(PW), Inches(PH)); s.left_margin = s.right_margin = Inches(LM if wide else M); s.top_margin = Inches(.95 if wide else 1.15); s.bottom_margin = Inches(.70 if wide else .9); s.header_distance = Inches(.36); s.footer_distance = Inches(.36); d.furniture(s, LW if wide else CW, wide); return True
    def furniture(d, s, w, wide):
        s.header.is_linked_to_previous = s.footer.is_linked_to_previous = False; m = LM if wide else M; pw = PH if wide else PW; p = s.header.paragraphs[0]; p.style = d.doc.styles['Header']; lk = dict(d.look, light=True) if not d.look['light'] else d.look; im = field(1400, 220, lk['pal'], seed_of(f'{d.look["seed"]}|band'), True, 'page'); d.put(p, d.picture(d.jpg(im, 88), 0, 0, pw, .62, 'Header light', part=s.header.part)); B = d.brand
        tab = lambda q: q._p.get_or_add_pPr().append(parse_xml(f'<w:tabs {NS}><w:tab w:val="clear" w:pos="4680"/><w:tab w:val="clear" w:pos="9360"/><w:tab w:val="clear" w:pos="4320"/><w:tab w:val="clear" w:pos="8640"/><w:tab w:val="right" w:pos="{round(w * 1440)}"/></w:tabs>'))
        if B: import struct; b = open(os.path.join(B['dir'], B['logo']), 'rb').read(); a, c = struct.unpack('>II', b[16:24]); h = .30; d.put(p, d.picture(b, m, .155, h * a / c, h, B['name'] + ' logo', B['name'], s.header.part))
        else: tab(p); p.add_run(d.spec['title']).bold = True; p.add_run('\t' + d.spec.get('author', ''))
        p = s.footer.paragraphs[0]; p.style = d.doc.styles['Footer']; tab(p); B and p._p.pPr.find(qn('w:tabs')).insert(4, parse_xml(f'<w:tab {NS} w:val="center" w:pos="{round(w * 720)}"/>')); r = p.add_run(B.get('confidential', '') if B else dict(d.spec['slides'][0].get('control', [])).get('Status', '')); r.bold = bool(B); B and p.add_run('\t' + B['name']); p.add_run('\tPage ' if B else '\t'); fld = lambda t: ''.join(f'<w:r><w:rPr><w:b/></w:rPr>{q}</w:r>' for q in ('<w:fldChar w:fldCharType="begin"/>', f'<w:instrText xml:space="preserve"> {t} </w:instrText>', '<w:fldChar w:fldCharType="separate"/>', '<w:t>1</w:t>', '<w:fldChar w:fldCharType="end"/>')); d.put(p, fld('PAGE')); B and (p.add_run(' of '), d.put(p, fld('NUMPAGES')))
        if B and B.get('stripe'): x = 0; [d.put(p, d.anchor(f'Stripe {i + 1}', pw * a, (PW if wide else PH) - .05, pw * b, .05, 'http://schemas.microsoft.com/office/word/2010/wordprocessingShape', f'<wps:wsp><wps:cNvSpPr/><wps:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{E(pw * b)}" cy="{E(.05)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{cc}"/></a:solidFill><a:ln><a:noFill/></a:ln></wps:spPr><wps:bodyPr/></wps:wsp>')) for i, (a, b, cc) in enumerate(((0, .62, B['stripe'][0]), (.62, .20, B['stripe'][1]), (.82, .18, B['stripe'][2])))]
    def heading(d, t, lvl=1, style=None):
        p = d.doc.add_paragraph(style=style or f'Heading {lvl}'); i = len(d.toc); d.count[lvl - 1] += 1; d.count[lvl:] = [0] * (4 - lvl); d.toc.append(('.'.join(str(max(1, q)) for q in d.count[:lvl]) + '   ' + plain(t), lvl)); d.put(p, f'<w:bookmarkStart w:id="{i + 1}" w:name="_Toc{i:04d}"/>'); [setattr(p.add_run(q), 'bold', bool(k % 2)) for k, q in enumerate(t.replace('\n', ' ').split('**')) if q]; [(setattr(r.font, 'name', 'Calibri'), r.font.color.__setattr__('rgb', RGBColor.from_string(d.P['accent1'])), r._r.rPr.find(qn('w:color')).set(qn('w:themeColor'), 'accent1')) for r in p.runs if r.bold]; d.put(p, f'<w:bookmarkEnd w:id="{i + 1}"/>')
        if d.brand and d.brand.get('stripe') and lvl <= 1 + d.sec and style != 'Heading 2':
            G = ''.join(f'<wps:wsp><wps:cNvPr id="{8000 + i * 4 + z}" name="Brand line {z + 1}"/><wps:cNvSpPr/><wps:spPr><a:xfrm><a:off x="{E(1.1 * u)}" y="0"/><a:ext cx="{E(1.1 * v)}" cy="{E(.045)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{c}"/></a:solidFill><a:ln><a:noFill/></a:ln></wps:spPr><wps:bodyPr/></wps:wsp>' for z, (u, v, c) in enumerate(zip((0, .62, .82), (.62, .20, .18), [d.brand.get('stripe_dark', {}).get(q, q) if getattr(d, 'dark', False) else q for q in d.brand['stripe']]))); q = d.doc.add_paragraph(); q.paragraph_format.space_after = Pt(6); q.paragraph_format.line_spacing = Pt(8); q.paragraph_format.keep_with_next = True; d.put(q, d.inline('Brand line', 1.1, .045, 'http://schemas.microsoft.com/office/word/2010/wordprocessingGroup', f'<wpg:wgp><wpg:cNvGrpSpPr/><wpg:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{E(1.1)}" cy="{E(.045)}"/><a:chOff x="0" y="0"/><a:chExt cx="{E(1.1)}" cy="{E(.045)}"/></a:xfrm></wpg:grpSpPr>{G}</wpg:wgp>', ''))
        return p
    def rich(d, t, style='Normal'):
        p = d.doc.add_paragraph(style=style); [inline(p, q, True if k % 2 else None) for k, q in enumerate(t.split('**')) if q]; return p
    def table(d, cols, rows, W, focus=None, widths=None):
        t = d.doc.add_table(0, len(cols)); t.autofit = False; pr = t._tbl.tblPr; e = pr.find(qn('w:tblStyle')); e is not None and pr.remove(e); ws = widths or [1] * len(cols); ws = [W * v / sum(ws) for v in ws]; lo = [max(kit.tw(q, 11, True) for r in [cols] + rows for q in str(r[i]).split() or ['']) + .24 for i in range(len(cols))]; short = sum(max(0, l - v) for l, v in zip(lo, ws)); spare = sum(max(0, v - l) for l, v in zip(lo, ws)); ws = [l if v < l else v - short * (v - l) / spare if spare > short else v for l, v in zip(lo, ws)]; [g.set(qn('w:w'), str(round(v * 1440))) for g, v in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), ws)]; lay = pr.find(qn('w:tblLayout')); (lambda z: pr.find(qn('w:tblLook')).addprevious(z) if pr.find(qn('w:tblLook')) is not None else pr.append(z))(parse_xml(f'<w:tblCellMar {NS}><w:top w:w="70" w:type="dxa"/><w:left w:w="110" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/><w:right w:w="110" w:type="dxa"/></w:tblCellMar>'))
        for j, row in enumerate([cols] + rows):
            r = t.add_row(); tp = r._tr.get_or_add_trPr(); tp.append(parse_xml(f'<w:cantSplit {NS}/>')); j == 0 and tp.append(parse_xml(f'<w:tblHeader {NS}/>')); hot = j and j - 1 == focus
            for i, (c, v) in enumerate(zip(r.cells, row)):
                c.width = Inches(ws[i]); q = c._tc.get_or_add_tcPr(); q.append(parse_xml((f'<w:tcBorders {NS}><w:bottom w:val="single" w:sz="{12 if j == 0 else 4}" w:space="0" w:color="{d.P["accent2"] if j == 0 else "D5DBE4"}"' + str(" w:themeColor=\"accent2\"" if j == 0 else "") + f'/></w:tcBorders>'))); (hot or j == 0 or j % 2 == 0) and q.append(parse_xml(f'<w:shd {NS} w:val="clear" w:color="auto" w:fill="{d.P["accent1"]}" w:themeFill="accent1"/>' if j == 0 else f'<w:shd {NS} w:val="clear" w:color="auto" w:fill="{d.P["lt2"]}" w:themeFill="background2"{"" if hot else " w:themeFillTint=" + chr(34) + "66" + chr(34)}/>')); q.append(parse_xml(f'<w:vAlign {NS} w:val="center"/>')); p = c.paragraphs[0]; p.style = d.doc.styles['Cell Head' if j == 0 or i == 0 else 'Cell']; v = str(v); mono = len(v) > 2 and v[0] == v[-1] == '`' and v.count('`') == 2; v = v.replace('`', ''); u = p.add_run(v); mono and u.font.__setattr__('name', 'Consolas'); j == 0 and u.font.color.__setattr__('rgb', RGBColor(255, 255, 255)); al = 2 if i and rows and all(re.fullmatch(r'[\u2212+-]?[\d.,]+ ?(%|ms|m)?|', str(z[i])) for z in rows) else 0; p.alignment = al; hot and i == 0 and (u.font.color.__setattr__('rgb', RGBColor.from_string(d.P['accent3'])), u._r.rPr.find(qn('w:color')).set(qn('w:themeColor'), 'accent3'))
        if len(rows) <= 7:                                   # a short table stays in one piece, with its heading
            for r in t.rows[:-1]: [setattr(p.paragraph_format, 'keep_with_next', True) for c in r.cells for p in c.paragraphs]
        g = d.doc.add_paragraph(); g.paragraph_format.space_after = Pt(4); g.paragraph_format.line_spacing = Pt(8); return t
    def facts(d, F, W):
        """Key figures in one quiet row."""
        if not F: return
        t = d.doc.add_table(1, len(F)); t.autofit = False; t.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {NS}/>'))
        for c, (v, x) in zip(t.rows[0].cells, F): c.width = Inches(min(3.2, W / len(F))); p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); r = p.add_run(v + '  '); r.font.name, r.font.size = 'Calibri Light', Pt(20); r.font.color.rgb = RGBColor.from_string(d.P['accent1']); r = p.add_run(x); r.font.size = Pt(10.5)
    def caption(d, t):
        d.fig += 1; d.figs.append(t); p = d.doc.add_paragraph(style='Caption'); d.put(p, f'<w:bookmarkStart w:id="{5000 + d.fig}" w:name="_Fig{d.fig:04d}"/>'); r = p.add_run('Figure '); r.bold = True; d.put(p, ''.join(f'<w:r><w:rPr><w:b/></w:rPr>{q}</w:r>' for q in ('<w:fldChar w:fldCharType="begin"/>', '<w:instrText xml:space="preserve"> SEQ Figure \\* ARABIC </w:instrText>', '<w:fldChar w:fldCharType="separate"/>', f'<w:t>{d.fig}</w:t>', '<w:fldChar w:fldCharType="end"/>'))); p.add_run('  ' + t); d.put(p, f'<w:bookmarkEnd w:id="{5000 + d.fig}"/>')
    def figure(d, sl, wide, W, less=0):
        """The slide's drawing, redrawn for paper: light family, the page's own width."""
        lk = dict(d.look, light=True) if not d.look['light'] else d.look; keepv = (deck.L_, deck.R_, deck.W_, deck.TOP, deck.BOT)
        up = None if wide else upright.DRAW.get(sl['page']) or getattr(deck, 'U_' + sl['page'], None)
        if not wide and not up: deck.W_ = 9.4; deck.R_ = .62 + 9.4
        fc = deck.facts(sl) if wide else []
        if up:                                               # the drawing takes what the title, the lead, the caption and the key figures leave
            tl, ld = plain(sl['title']), plain(sl.get('lead', '')); upright.TALL = min(8.10, 9.50 - .42 * math.ceil(sum(kit.tw(q, 26, i % 2 == 1) for i, q in enumerate(('0' * len(str(next((i for i, q in enumerate(d.spec['slides']) if q.get('title') == sl['title']), 10))) + ' ' + sl['title']).split('**'))) / (CW - .05)) - (.14 + .25 * kit.rows(ld, 13, False, CW) if ld else 0) - .46 - (.62 if deck.facts(sl) else 0)) - less
        def beside(s):
            """The key figures stand to the right of the drawing, so the page is full."""
            s.tree = s.root; st_ = 5.6 / max(3, len(fc)); [(kit.rule(s, f'Figure rule {j}', 13.10, .95 + j * st_, 15.70, .95 + j * st_, 40), kit.stat(s, f'Key figure {j + 1}', 13.10, 1.05 + j * st_, 2.60, v, t_, 40, 'a1' if j else 'hi')) for j, (v, t_) in enumerate(fc)]
        try: F, s, rd, it, tree = d.draw(lk, d.brand, (13.333, 7.5) if not up else (13.333, 16), lambda s: (setattr(s, 'tree', s.root), up(s, sl)) if up else (getattr(deck, 'P_' + sl['page'])(s, sl, 1), beside(s)))
        finally: deck.L_, deck.R_, deck.W_, deck.TOP, deck.BOT = keepv
        if sl['page'] == 'moment' and wide: it = [q for q in it if q['name'] not in ('Big number',)]
        flat = []; [flat.extend(draw_chart(dict(q, ink=d.P['dk1'])) if q['k'] == 'chart' else [q]) for q in it if q['k'] != 'table']; vis = [q for q in flat if q['k'] != 'shape' or q['fill'] or q['bg'] or q['line'] or q['text']]; x0, y0 = min(q['x'] for q in vis) - .04, min(q['y'] for q in vis) - .04; x1, y1 = max(min(q['x'] + q['w'], 15.8 if fc else 12.95) for q in vis) + .04, max(q['y'] + q['h'] for q in vis if not (up and q['k'] == 'wire')) + .10 + getattr(s, 'drop', 0); x0, x1 = (upright.X, upright.X + getattr(s, 'wide', upright.W)) if up else (x0, x1); up and [q.update(w=min(q['x'] + q['w'], x1) - max(q['x'], x0), x=max(q['x'], x0)) for q in flat if q['k'] == 'shape' and q['text'] and not (q['fill'] or q['line'] or q['bg']) and (q['x'] < x0 or q['x'] + q['w'] > x1)]; up and left_out(sl, flat); k = min(W / (x1 - x0), 1.0 if up else 9); H = (y1 - y0) * k; mx = 5.05 if wide else 8.25
        if up and H > mx + .01 and less < 1: return d.figure(sl, wide, W, less + H - mx + .03)      # too tall: laid out again with less height, never made narrower than the text
        if H > mx: k *= mx / H; H = mx
        p = d.doc.add_paragraph(); p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(0); d.put(p, d.inline(plain(sl['title']), (x1 - x0) * k, H, 'http://schemas.microsoft.com/office/word/2010/wordprocessingGroup', group(rd, flat, tree, k, x0, y0, x1 - x0, y1 - y0), plain(sl['title']) + '. ' + sl.get('lead', ''))); return k
    def live(d, title, kind, cats, series, W, H, **o):
        """A live chart with its own data sheet: right-click, Edit Data."""
        lk = dict(d.look, light=True) if not d.look['light'] else d.look; F = deck.Folio(d.spec, lk, d.art, d.brand); s = base.Slide(F, F.wall('doc', 'page')); gf = kit.chart(s, title, kind, 1, 1, W, H, cats, series, sz=9.5, axis=True, **o); cp = gf.chart.part; pk = d.doc.part.package; i = len([q for q in pk.iter_parts() if '/word/charts/chart' in q.partname]) + 1; from lxml import etree
        x = cp._element; [q.getparent().remove(q) for q in x.findall('{*}externalData')]; wb = [r.target_part for r in cp.rels.values() if 'package' in r.reltype][0].blob; W_ = Part(PackURI(f'/word/embeddings/Data{i}.xlsx'), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', wb, pk); C = Part(PackURI(f'/word/charts/chart{i}.xml'), 'application/vnd.openxmlformats-officedocument.drawingml.chart+xml', b'', pk); rid = C.relate_to(W_, RT.PACKAGE)
        ext = parse_xml(f'<c:externalData {NS} r:id="{rid}"><c:autoUpdate val="0"/></c:externalData>'); us = x.find('{*}userShapes'); us.addprevious(ext) if us is not None else x.append(ext); C._blob = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True); r = d.doc.part.relate_to(C, RT.CHART); p = d.doc.add_paragraph(); p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(0); d.put(p, d.inline(title + ' chart', W, H, 'http://schemas.openxmlformats.org/drawingml/2006/chart', f'<c:chart r:id="{r}"/>', title))
    def block(d, b):
        """Ordinary writing: h2, text, list, steps, table, code, note."""
        k = b['type']; D = d.doc; box = lambda fill, bar: f'<w:pBdr {NS}><w:top w:val="single" w:sz="2" w:space="8" w:color="{fill}"/><w:left w:val="single" w:sz="{bar[1]}" w:space="12" w:color="{bar[0]}"/><w:bottom w:val="single" w:sz="2" w:space="8" w:color="{fill}"/><w:right w:val="single" w:sz="2" w:space="12" w:color="{fill}"/></w:pBdr>'
        if k in ('h2', 'h3'): d.heading(b['text'], (2 if k == 'h2' else 3) + d.sec, 'Heading 2' if k == 'h2' else 'Heading 3')
        elif k == 'text': d.rich(b['text'])
        elif k == 'quote': p = d.rich(b['text']); [(setattr(r.font, 'name', 'Calibri Light'), setattr(r.font, 'size', Pt(17)), r.font.color.__setattr__('rgb', RGBColor.from_string(d.P['accent3']))) for r in p.runs]; p.paragraph_format.left_indent = Inches(.35); p.paragraph_format.right_indent = Inches(.6); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(14)
        elif k == 'status':
            hx = {'good': 'accent6', 'watch': 'accent3', 'info': 'accent1', 'none': 'dk2'}.get(b.get('tone', 'info')); c = d.P[hx] if hx else 'B3261E'; fl = ''.join(f'{round(255 - (255 - int(c[i:i + 2], 16)) * .10):02X}' for i in (0, 2, 4)); T = [b['title']] if b.get('title') else []
            for i, t in enumerate(T + [b['text']]): p = d.rich(t); pp = p._p.get_or_add_pPr(); pp.append(parse_xml(box(fl, (c, 24)))); pp.append(parse_xml(f'<w:shd {NS} w:val="clear" w:color="auto" w:fill="{fl}"/>')); p.paragraph_format.left_indent = p.paragraph_format.right_indent = Inches(.2); p.paragraph_format.space_after = Pt(0 if i < len(T) else 16); p.paragraph_format.space_before = Pt(12 if i == 0 else 0); p.paragraph_format.keep_with_next = i < len(T); [(setattr(r.font, 'bold', True), setattr(r.font, 'size', Pt(13)), r.font.color.__setattr__('rgb', RGBColor.from_string(c))) for r in p.runs if T and i == 0]
        elif k == 'image': p = D.add_paragraph(); p.paragraph_format.keep_with_next = True; p.add_run().add_picture(b['path'], width=Inches(min(CW, b.get('width', CW)))); d.caption(b.get('caption', ''))
        elif k in ('list', 'steps'):
            for t in b['items']: p = d.rich(t, 'List Bullet' if k == 'list' else 'List Number'); p.paragraph_format.space_after = Pt(4)
        elif k == 'table': d.table(b['cols'], b['rows'], CW, b.get('focus'), b.get('widths'))
        elif k == 'note':
            p = d.rich(b['text']); pp = p._p.get_or_add_pPr(); fl = d.P['lt2']; pp.append(parse_xml(box(fl, (d.P['accent1'], 24)))); pp.append(parse_xml(f'<w:shd {NS} w:val="clear" w:color="auto" w:fill="{fl}" w:themeFill="background2"/>')); p.paragraph_format.left_indent = p.paragraph_format.right_indent = Inches(.2); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(16)
        elif k == 'code':
            if b.get('title'): p = D.add_paragraph(); p.add_run(b['title']).font.color.rgb = RGBColor.from_string('FFFFFF'); p.runs[0].bold = True; p.runs[0].font.size = Pt(9.5); b.get('lang') and (p.add_run('    ' + b['lang']), setattr(p.runs[1].font, 'size', Pt(9)), p.runs[1].font.color.__setattr__('rgb', RGBColor.from_string('9FB0CC'))); q = p._p.get_or_add_pPr(); hd = CODE['bar']; q.append(parse_xml(box(hd, (d.P['accent1'], 2)))); q.append(parse_xml(f'<w:shd {NS} w:val="clear" w:color="auto" w:fill="{hd}"/>')); p.paragraph_format.left_indent = p.paragraph_format.right_indent = Inches(.2); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(0); p.paragraph_format.keep_with_next = True
            p = D.add_paragraph(); pp = p._p.get_or_add_pPr(); bg = CODE['ground']; pp.append(parse_xml(box(bg, (bg, 2)))); pp.append(parse_xml(f'<w:shd {NS} w:val="clear" w:color="auto" w:fill="{bg}"/>')); p.paragraph_format.left_indent = p.paragraph_format.right_indent = Inches(.2); p.paragraph_format.space_before = Pt(0 if b.get('title') else 12); p.paragraph_format.space_after = Pt(16); p.paragraph_format.line_spacing = 1.12
            for i, l in enumerate(b['text'].split('\n')):
                for v, c in tokens(l): u = p.add_run(v); u.font.name, u.font.size = 'Consolas', Pt(9.5); u.font.color.rgb = RGBColor.from_string(c)
                i < b['text'].count('\n') and (p.runs[-1] if l else p.add_run()).add_break()
    # ---- the report
    def data(d, sl, W):
        """The figures behind the page, as a real table."""
        k = sl['page']; g = lambda v: f'{v:g}'.replace('-', '\u2212')
        if k == 'trend': q = dec(sl['now'] + sl['last']); L = sl['last']; d.table([sl['each'] or 'Period', sl['now_name']] + ([sl['last_name'], 'Above, percent'] if L else []), [[str(c), show(a, q)] + ([show(L[i], q), f'{100 * (a / L[i] - 1):.0f}%'] if L else []) for i, (c, a) in enumerate(zip(sl['cats'], sl['now']))], W, len(sl['now']) - 1)
    def control(d):
        """Who wrote it, who checked it, what changed, the short version, and the owner's notice."""
        B = d.brand or {}; H, V, S = d.spec['history'], d.spec['reviewers'], d.spec['summary']; d.ctl = bool(H or V or B.get('notice') or S)
        if not d.ctl: return
        D = d.doc; D.add_paragraph('Document control', style='Contents Title'); c = d.spec['slides'][0].get('control', []); d.table(['Document', d.spec['title']], [[a, b] for a, b in c if not a.startswith('Review')], CW, None, [1, 3]); sub = lambda t: D.add_paragraph(t, style='Front Heading')
        if V: sub('Reviewers'); d.table(['Name', 'Role', 'Date'], [[q['name'], q['role'], q['date']] for q in V], CW, None, [1.6, 2, 1])
        if H: sub('Change history'); d.table(['Version', 'Date', 'Author', 'What changed'], H, CW, None, [.62, 1.42, 1.4, 2.9])
        if S: sub('Summary'); [d.rich(t) for t in ([S] if isinstance(S, str) else S)]
        if B.get('notice'): sub('Notice'); D.add_paragraph(B['notice'], style='Notice')
    def back(d):
        """The last page of a branded document: the light of the cover, the logo and the owner's line."""
        B = d.brand; L = d.look; s = d.doc.add_section(WD_SECTION.NEW_PAGE); s.orientation = WD_ORIENT.PORTRAIT; s.page_width, s.page_height = Inches(PW), Inches(PH); s.left_margin = s.right_margin = Inches(M); s.header.is_linked_to_previous = s.footer.is_linked_to_previous = False; im = field(1654, 2338, L['pal'], seed_of(f'{L["seed"]}|back'), L['light'], 'front', 'left')
        def make(s_):
            s_.tree = s_.root; w, h = 5.4, 2.5; x, y = (PW - w) / 2, 4.3
            with s_.group('Card', x, y, w, h): kit.pane(s_, 'Card', x, y, w, h, .26)
            s_.tree = s_.root; import struct; f = os.path.join(B['dir'], B['logo_dark'] if not L['light'] and B.get('logo_dark') else B['logo']); a, b = struct.unpack('>II', open(f, 'rb').read()[16:24]); lh = .55; base.logo(s_, PW / 2 - lh * B.get('scale', 1) * a / b / 2, y + .42, lh, bare=not s_.T['dark'], ink=True); s_.text('Owner', x + .2, y + 1.52, w - .4, .30, [kit.para(kit.run(d.spec['title'], kit.fit(d.spec['title'], 13, w - .5, 9.5, True), 'ink', True), 'ctr')], 'ctr'); s_.text('Copyright', x + .2, y + 1.86, w - .4, .26, [kit.para(kit.run(B.get('copyright', '').format(year=__import__('datetime').date.today().year), 9.6, 'soft'), 'ctr')], 'ctr', wrap=False)
        F, s_, rd, it, tree = d.draw(L, B, (PW, PH), make); q = frost(im, 30, 1.1, -.04 if not L['light'] else .22, cap=88 if not L['light'] else None); hx = '%02X%02X%02X' % tuple(int(v) for v in q[900:1400, 300:1300].reshape(-1, 3).mean(0)); p = d.doc.add_paragraph(); d.put(p, d.picture(d.jpg(im, 92), 0, 0, PW, PH, 'Back light', 'Generated blurred light') + d.anchor('Back cover', 1.435, 4.3, 5.4, 2.5, 'http://schemas.microsoft.com/office/word/2010/wordprocessingGroup', group(rd, [z for z in it if z['k'] != 'pic'], tree, 1.0, 1.435, 4.3, 5.4, 2.5, True, hx), True, 'Back cover')); [d.put(p, d.picture(z['blob'], z['x'], z['y'], z['w'], z['h'], z['name'], z['alt'])) for z in it if z['k'] == 'pic']
    def opener(d, sl):
        """A section starts on its own page, on the same light as the cover."""
        new = d.section(False); D = not d.look['light']; im = field(1654, 900, d.look['pal'], seed_of(f'{d.look["seed"]}|section{sl["no"]}'), d.look['light'], 'front', 'left'); p = d.doc.add_paragraph(); p.paragraph_format.page_break_before = not new; p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(40); d.put(p, d.picture(d.jpg(im, 90), 0, 0, PW, 4.5, 'Section light')); ink = 'FFFFFF' if D else d.P['dk1']; acc = d.T0['scheme']['accent1'] if D else d.P['accent1'];
        B = d.brand
        if B: import struct; f = os.path.join(B['dir'], B['logo_dark'] if D and B.get('logo_dark') else B['logo']); b = open(f, 'rb').read(); a, c = struct.unpack('>II', b[16:24]); lh = .40 * B.get('scale', 1); plate = D and not B.get('logo_dark'); plate and d.put(p, d.anchor('Logo plate', M - .12, .42, lh * a / c + .24, lh + .2, 'http://schemas.microsoft.com/office/word/2010/wordprocessingShape', f'<wps:wsp><wps:cNvSpPr/><wps:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{E(lh * a / c + .24)}" cy="{E(lh + .2)}"/></a:xfrm><a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val 22000"/></a:avLst></a:prstGeom><a:solidFill><a:srgbClr val="FFFFFF"><a:alpha val="94000"/></a:srgbClr></a:solidFill><a:ln><a:noFill/></a:ln></wps:spPr><wps:bodyPr/></wps:wsp>')); d.put(p, d.picture(b, M, .52, lh * a / c, lh, B['name'] + ' logo', B['name']))
        d.dark = D; h = d.heading(sl['title'], 1); d.dark = False; h.paragraph_format.space_before = Pt(72); h.paragraph_format.space_after = Pt(10); [(setattr(r.font, 'size', Pt(38)), r.font.color.__setattr__('rgb', RGBColor.from_string(acc if r.bold else ink))) for r in h.runs]; h._p.get_or_add_pPr().append(parse_xml(f'<w:rPr {NS}><w:color w:val="{acc}"/></w:rPr>')); q = d.rich(sl['lead'], 'Lead'); [r.font.color.__setattr__('rgb', RGBColor.from_string(ink)) for r in q.runs]; q.paragraph_format.space_after = Pt(96)
        S = d.spec['slides']; k = S.index(sl)
        for t in S[k + 1:]:
            if t['page'] == 'section': break
            t['page'] != 'contents' and d.rich('**' + plain(t['title']) + '**' + ('  ' + t['lead'] if t['lead'] else ''), 'List Bullet')
    def body(d):
        D = d.doc; S = d.spec['slides']; d.section(False); d.control(); D.add_paragraph('Contents', style='Contents Title').paragraph_format.page_break_before = d.ctl; d.mark = D.add_paragraph(); first = True
        for k, sl in enumerate(S):
            kd = sl['page']
            if kd in ('cover', 'contents', 'control'): continue
            if kd == 'section': d.opener(sl); continue
            wide = d.turned(sl); W = LW if wide else CW; new = d.section(wide); h = d.heading(sl['title'], 1 + d.sec, 'Page Title' if d.sec else None); last = S[k - 1]['page'] if k else ''; flows = kd == 'end' and last in ('text', 'table') or not (wide or new or d.sec) and kd != 'text' and last not in ('text', 'cover', 'contents', 'control', 'section', ''); h.paragraph_format.page_break_before = not new and not flows
            if flows: h.paragraph_format.space_before = Pt(26)
            if sl.get('lead'): d.rich(sl['lead'], 'Lead').paragraph_format.keep_with_next = True
            for t in sl.get('doc', []): d.rich(t)
            if kd == 'text': [d.block(b) for b in sl.get('blocks', [])]; continue
            if kd == 'table': C = sl['cols']; d.table([c[0] for c in C], sl['rows'], W, sl.get('focus'), [c[1] for c in C]); d.rich(sl.get('note', ''), 'Caption'); continue
            if kd == 'end': n_ = 4 if any(q['when'] for q in sl['items']) else 3; d.table(['Decision', 'Why', 'Who', 'When'][:n_], [[q['do'], q['why'], q['who'], q['when']][:n_] for q in sl['items']], W, 0, [1.3, 2.6, .9, .8][:n_]); continue
            if kd == 'trend': d.rich(f'**{sl.get("unit", sl["name"])}.** The strong line is {sl["now_name"][0].lower() + sl["now_name"][1:]}{", the broken line is " + sl["last_name"][0].lower() + sl["last_name"][1:] if sl["last"] else ""}.').paragraph_format.keep_with_next = True; d.live(sl['name'], 'area', sl['cats'], [(sl['now_name'], sl['now'])] + ([(sl['last_name'], sl['last'])] if sl['last'] else []) + [(sl['now_name'] + ' line', sl['now'])], W, 3.2, lines={sl['last_name']: ('ink', 1.25, 72, 'dash'), sl['now_name'] + ' line': ('a3', 2.75)}, lo=sl['lo'], hi=sl['hi'])
            elif kd == 'kinds' and not wide and len(sl['items']) > 8:      # a long gallery takes two or more drawings, so each one stays large
                it = sl['items']; n = math.ceil(len(it) / 6); c = math.ceil(len(it) / n / 2) * 2
                for i in range(n): d.figure(dict(sl, items=it[i * c:(i + 1) * c]), wide, W); i < n - 1 and d.caption(plain(sl['title']).rstrip('.') + f', part {i + 1} of {n}.')
            else: d.figure(sl, wide, W)
            d.caption(plain(sl['title']).rstrip('.') + '. ' + sl.get('note', '')); wide or d.facts(deck.facts(sl), W); d.data(sl, W)
        # contents: a real field, filled now and refreshed by Word on request
        def index(rows, style, code, name):
            for i, (t, lvl, mark, pg) in enumerate(rows):
                p = D.add_paragraph(style=style(lvl)); p._p.get_or_add_pPr().append(parse_xml(f'<w:tabs {NS}><w:tab w:val="right" w:leader="dot" w:pos="{round(CW * 1440)}"/></w:tabs>')); a = f'<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> {code} </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>' if i == 0 else ''; z = '<w:r><w:fldChar w:fldCharType="end"/></w:r>' if i == len(rows) - 1 else ''
                d.put(p, a + f'<w:hyperlink w:anchor="{mark}" w:history="1"><w:r><w:t>{X(t)}</w:t></w:r><w:r><w:tab/></w:r><w:r><w:t>{pg}</w:t></w:r></w:hyperlink>' + z); d.mark._p.addprevious(p._p)
        index([(t, l, f'_Toc{i:04d}', d.pages.get(i, '')) for i, (t, l) in enumerate(d.toc) if l < 4], lambda l: f'TOC {l}', 'TOC \\o "1-3" \\h \\z \\u', 'Contents')
        if len(d.figs) > 2: h = D.add_paragraph('Figures', style='Contents Title'); h.paragraph_format.page_break_before = len(d.toc) + len(d.figs) > 26; h.paragraph_format.space_before = Pt(22); d.mark._p.addprevious(h._p); index([(f'Figure {i + 1}  {t.split(". ")[0]}', 1, f'_Fig{i + 1:04d}', d.pages.get(f'f{i}', '')) for i, t in enumerate(d.figs)], lambda l: 'table of figures', 'TOC \\h \\z \\c "Figure"', 'Figures')
        d.mark._p.getparent().remove(d.mark._p)
        if d.brand: d.back()
    def build(d, out, pages=None):
        d.pages = pages or {}; d.cover(); d.body(); order = [qn('w:' + k) for k in 'pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens spacing ind contextualSpacing jc outlineLvl rPr sectPr'.split()]; roots = [d.doc.element.body, d.doc.styles.element] + [q._element for s in d.doc.sections[1:] for q in (s.header, s.footer)]
        for r in roots:
            for p in r.iter(qn('w:pPr')): [p.append(e) for e in sorted(list(p), key=lambda e: order.index(e.tag) if e.tag in order else 50)]
        d.doc.save(out); return out


def build(spec, look, out, art, brand=None):
    """Two passes, so the contents show the right page numbers."""
    import subprocess; R = Report(spec, look, art, brand); R.build(out); t = tempfile.mkdtemp(); pdf = base.office(out, 'pdf', t); pg = {}
    if pdf and shutil.which('pdftotext'):
        tx = [re.sub(r'\s+', '', q) for q in subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')]; sq = lambda t: re.sub(r'\s+', '', t); at = 1 + max([i for i, q in enumerate(tx[:8]) if q.count('....') > 1] or [1])
        now = at
        for i, (t, _) in enumerate(R.toc): now = next((n for f in (sq(t), sq(t.split('   ', 1)[1])) for n in range(now, len(tx)) if f in tx[n]), now); pg[i] = now + 1
        for i, t in enumerate(R.figs): pg[f'f{i}'] = next((n + 1 for n in range(at, len(tx)) if sq(f'Figure {i + 1}  {t[:40]}') in tx[n]), '')
    return Report(spec, look, art, brand).build(out, pg)
