"""Native PowerPoint building blocks: parametric shapes, theme colours, live glass, icons, slide and deck."""
import copy, datetime, json, math, os, pathlib, re, shutil, struct, subprocess, tempfile
from xml.sax.saxutils import escape
from pptx import Presentation
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Emu
from light import frost, save
HERE = os.path.dirname(os.path.abspath(__file__)); ICONS = json.load(open(os.path.join(HERE, 'icons.json'), encoding='utf-8'))
NS = ' xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
E = lambda v: int(round(v * 914400)); X = lambda s: escape(str(s), {'"': '&quot;'})
CUR = {'dark': True, 'lift': 0, 'night': False}
LIFT = {'ink': 'FFFFFF', 'soft': 'E4EBFA', 'acc': ('a2', ('lumMod', 30000), ('lumOff', 70000), ('satMod', 78000)), 'a1': ('a2', ('lumMod', 48000), ('lumOff', 52000)), 'a4': 'E4EBFA', 'hi': 'FFB673', 'a3': 'FFB673', 'mute': '86E3AE'}
class lift:
    """Inside this block words and lines are drawn for the dark ground itself, not for the white glass."""
    def __enter__(q): CUR['lift'] += CUR['night']
    def __exit__(q, *a): CUR['lift'] -= CUR['night']
class ondark:
    """Inside this block words and lines are drawn for navy glass."""
    def __enter__(q): CUR['lift'] += 1
    def __exit__(q, *a): CUR['lift'] -= 1

SCH = {'ink': 'tx1', 'paper': 'bg1', 'soft': 'tx2', 'deep': 'bg2', 'a1': 'accent1', 'a2': 'accent2', 'a3': 'accent3', 'a4': 'accent4', 'a5': 'accent5', 'mute': 'accent6'}


def clr(c, a=None, mods=''):
    if CUR['lift'] and isinstance(c, str) and c in LIFT: c = LIFT[c]
    if c == 'hi': c = 'a3'
    if c == 'acc': c = ('a1', ('lumMod', 60000), ('lumOff', 40000)) if CUR['dark'] else 'a1'
    if isinstance(c, tuple): c, mods = c[0], ''.join(f'<a:{k} val="{v}"/>' for k, v in c[1:])
    if c in SCH and 'satMod' not in mods and (m := re.search(r'lumOff val="(\d+)', mods)) and int(m[1]) >= 30000: mods = '<a:satMod val="50000"/>' + mods
    al = f'<a:alpha val="{int(a * 1000)}"/>' if a is not None and a < 100 else ''
    return f'<a:schemeClr val="{SCH[c]}">{mods}{al}</a:schemeClr>' if c in SCH else f'<a:srgbClr val="{c}">{mods}{al}</a:srgbClr>'
solid = lambda c, a=None: f'<a:solidFill>{clr(c, a)}</a:solidFill>'
def grad(stops, ang=90): return '<a:gradFill rotWithShape="1"><a:gsLst>' + ''.join(f'<a:gs pos="{int(p * 1000)}">{clr(c, a)}</a:gs>' for p, c, a in stops) + f'</a:gsLst><a:lin ang="{int(ang * 60000)}" scaled="0"/></a:gradFill>'
def radial(stops, l=30, t=22): return '<a:gradFill rotWithShape="1"><a:gsLst>' + ''.join(f'<a:gs pos="{int(p * 1000)}">{clr(c, a)}</a:gs>' for p, c, a in stops) + f'</a:gsLst><a:path path="circle"><a:fillToRect l="{l * 1000}" t="{t * 1000}" r="{(100 - l) * 1000}" b="{(100 - t) * 1000}"/></a:path></a:gradFill>'
NOFILL, NOLINE = '<a:noFill/>', '<a:ln><a:noFill/></a:ln>'
def line_(c, a, w=.75): return f'<a:ln w="{int(w * 12700)}">{solid(c, a)}</a:ln>'
def shadow(c='000000', a=38, blur=.34, dist=.13): return f'<a:outerShdw blurRad="{E(blur)}" dist="{E(dist)}" dir="5400000" algn="t" rotWithShape="0">{clr(c, a)}</a:outerShdw>'


def squircle(r, ss, ring=None, pill=False):
    """Continuous-corner rectangle, parametric like Microsoft's own shapes: the corner follows the short
    side, never distorts when stretched, and has a drag handle. ring gives the rim light only."""
    g = lambda n, f: f'<a:gd name="{n}" fmla="{f}"/>'; ad = min(50000, int(r * 1.42 / ss * 100000))
    gd = g('e', '*/ ss adj 100000') + g('c', f'*/ e {45 if pill else 27} 100') + g('xe', '+- r 0 e') + g('xc', '+- r 0 c') + g('ye', '+- b 0 e') + g('yc', '+- b 0 c') + g('q1', '*/ w 22 100') + g('q3', '*/ w 78 100')
    pt = lambda x, y: f'<a:pt x="{x}" y="{y}"/>'; m = lambda x, y: f'<a:moveTo>{pt(x, y)}</a:moveTo>'; l = lambda x, y: f'<a:lnTo>{pt(x, y)}</a:lnTo>'; q = lambda *p: '<a:cubicBezTo>' + ''.join(pt(*v) for v in p) + '</a:cubicBezTo>'
    d = m('e', 't') + l('xe', 't') + q(('xc', 't'), ('r', 'c'), ('r', 'e')) + l('r', 'ye') + q(('r', 'yc'), ('xc', 'b'), ('xe', 'b')) + l('e', 'b') + q(('c', 'b'), ('l', 'yc'), ('l', 'ye')) + l('l', 'e') + q(('l', 'c'), ('c', 't'), ('e', 't')) + '<a:close/>'
    av = g('adj', f'val {ad}')
    if ring:
        av += g('rim', f'val {max(1, int(ring / ss * 100000))}'); gd += g('n', '*/ ss rim 100000') + g('nc', '+- c n 0') + g('nr', '+- r 0 n') + g('nb', '+- b 0 n') + g('mr', '+- xc 0 n') + g('mb', '+- yc 0 n')
        d += m('e', 'n') + q(('nc', 'n'), ('n', 'nc'), ('n', 'e')) + l('n', 'ye') + q(('n', 'mb'), ('nc', 'nb'), ('e', 'nb')) + l('xe', 'nb') + q(('mr', 'nb'), ('nr', 'mb'), ('nr', 'ye')) + l('nr', 'e') + q(('nr', 'nc'), ('mr', 'n'), ('xe', 'n')) + l('e', 'n') + '<a:close/>'
    return f'<a:custGeom><a:avLst>{av}</a:avLst><a:gdLst>{gd}</a:gdLst><a:ahLst><a:ahXY gdRefX="adj" minX="0" maxX="50000"><a:pos x="e" y="t"/></a:ahXY></a:ahLst><a:cxnLst><a:cxn ang="16200000"><a:pos x="hc" y="t"/></a:cxn><a:cxn ang="10800000"><a:pos x="l" y="vc"/></a:cxn><a:cxn ang="5400000"><a:pos x="hc" y="b"/></a:cxn><a:cxn ang="0"><a:pos x="r" y="vc"/></a:cxn><a:cxn ang="5400000"><a:pos x="q1" y="b"/></a:cxn><a:cxn ang="5400000"><a:pos x="q3" y="b"/></a:cxn></a:cxnLst><a:rect l="l" t="t" r="r" b="b"/><a:pathLst><a:path>{d}</a:path></a:pathLst></a:custGeom>'
prst = lambda n, *adj: f'<a:prstGeom prst="{n}"><a:avLst>' + ''.join(f'<a:gd name="{k}" fmla="val {int(v)}"/>' for k, v in adj) + '</a:avLst></a:prstGeom>'
def icon_geom(name):
    P = lambda x, y: f'<a:pt x="{int(x * 100)}" y="{int(y * 100)}"/>'; d = ''
    if name not in ICONS:
        import difflib, sys; near = (difflib.get_close_matches(name, ICONS, 1, .5) or ['check'])[0]; print(f'There is no icon called "{name}". "{near}" is used. The names are in PAGES.md', file=sys.stderr); name = near
    for s in ICONS[name]:
        if s[0] == 'M': d += f'<a:moveTo>{P(*s[1:])}</a:moveTo>'
        elif s[0] == 'L': d += f'<a:lnTo>{P(*s[1:])}</a:lnTo>'
        elif s[0] == 'C': d += '<a:cubicBezTo>' + P(s[1], s[2]) + P(s[3], s[4]) + P(s[5], s[6]) + '</a:cubicBezTo>'
        else: d += '<a:close/>'
    # two empty corner points keep the 256 grid, so the icon never shifts in its box
    return f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="25600" h="25600">{d}</a:path></a:pathLst></a:custGeom>'


def step(sz):
    """Small words are set one step larger than the layout asks for."""
    return sz + (.4 if sz < 9.9 else .7 if sz <= 11.6 else .4 if sz < 13.1 else 0)
def run(t, sz, c='ink', b=False, i=False, spc=0, font=None, a=None):
    sz = step(sz)
    if c in ('a3', 'hi') and not CUR['lift'] and sz < 24: c = ('a3', ('lumMod', 79000))     # orange words stay readable on tinted glass
    f = font or '+mn'
    return f'<a:r><a:rPr lang="en-GB" sz="{int(sz * 100)}" b="{int(b)}" i="{int(i)}"' + (f' spc="{int(spc)}"' if spc else '') + f' dirty="0">{solid(c, a)}<a:latin typeface="{f + "-lt" if f[0] == "+" else f}"/><a:cs typeface="{f + "-cs" if f[0] == "+" else f}"/></a:rPr><a:t>{X(t)}</a:t></a:r>'
def para(runs, al='l', after=0, line=None, lvl=''):
    runs = runs if isinstance(runs, str) else ''.join(runs)
    return f'<a:p><a:pPr algn="{al}"{lvl}>' + (f'<a:lnSpc><a:spcPct val="{line * 1000}"/></a:lnSpc>' if line else '') + f'<a:spcBef><a:spcPts val="0"/></a:spcBef><a:spcAft><a:spcPts val="{int(after * 100)}"/></a:spcAft><a:buNone/></a:pPr>{runs}</a:p>'
def rich(t, sz, c='soft', bc='ink', al='l', after=0, line=None): return para([run(p, sz, bc if k % 2 else c, b=bool(k % 2)) for k, p in enumerate(str(t).split('**')) if p], al, after, line)


class Slide:
    def __init__(s, deck, wall, kind='content'):
        s.d, s.T = deck, deck.T; s.sl = deck.prs.slides.add_slide(deck.on.slide_layouts[5]); s.W, s.H = deck.W, deck.H
        for ph in list(s.sl.placeholders): ph._element.getparent().remove(ph._element)
        s.root = s.tree = s.sl.shapes._spTree; s.id = 100; s.left = []       # words with no room on the page go to the notes
        sharp, fro = wall
        _, rid = s.sl.part.get_or_add_image_part(fro)
        s.sl._element.cSld.insert(0, parse_xml(f'<p:bg{NS}><p:bgPr><a:blipFill dpi="0" rotWithShape="1"><a:blip r:embed="{rid}"/><a:srcRect/><a:stretch><a:fillRect/></a:stretch></a:blipFill><a:effectLst/></p:bgPr></p:bg>'))
        p = s.sl.shapes.add_picture(sharp, 0, 0, E(s.W), E(s.H)); p.name = 'Wallpaper (replace me)'; p._element.nvPicPr.cNvPr.set('descr', 'Generated blurred light'); s.root.remove(p._element); s.root.insert(2, p._element)

    def add(s, xml): s.tree.append(parse_xml(re.sub(r'^<(p:\w+)', lambda m: f'<{m[1]}{NS}', xml, count=1)))
    def nid(s):
        """A number no other part on the slide has, tables and charts included."""
        s.id = max([s.id] + [int(e.get('id')) for e in s.root.iterchildren('{*}graphicFrame', '{*}pic') for e in e.iter('{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr')]) + 1; return s.id
    def group(s, name, x, y, w, h):
        g = parse_xml(f'<p:grpSp{NS}><p:nvGrpSpPr><p:cNvPr id="{s.nid()}" name="{X(name)}"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/><a:chOff x="{E(x)}" y="{E(y)}"/><a:chExt cx="{E(w)}" cy="{E(h)}"/></a:xfrm></p:grpSpPr></p:grpSp>')
        s.root.append(g); s.tree = g; return s
    def __enter__(s): return s
    def __exit__(s, *a): s.tree = s.root

    def sp(s, name, x, y, w, h, geom, fill=NOFILL, line=NOLINE, eff='', paras=None, anchor='t', ins=(0, 0, 0, 0), bg=False, tx=False, ph='', rot=0, wrap=True, fit=False):
        body = ''.join(paras) if isinstance(paras, list) else (paras or '<a:p><a:endParaRPr lang="en-GB" sz="1200"/></a:p>')
        l, t, r, b = (E(v) for v in ins)
        s.add((f'<p:sp' + str(" useBgFill=\"1\"" if bg else "") + f'><p:nvSpPr><p:cNvPr id="{s.nid()}" name="{X(name)}"/><p:cNvSpPr' + str(" txBox=\"1\"" if tx else "") + f'/><p:nvPr>{ph}</p:nvPr></p:nvSpPr><p:spPr><a:xfrm' + str(f" rot=\"{int(rot * 60000)}\"" if rot else "") + f'><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm>{geom}{"" if bg else fill}{line}{f"<a:effectLst>{eff}</a:effectLst>" if eff else ""}</p:spPr><p:txBody><a:bodyPr wrap="{"square" if wrap else "none"}" lIns="{l}" tIns="{t}" rIns="{r}" bIns="{b}" rtlCol="0" anchor="{anchor}"><a:{"normAutofit" if fit else "noAutofit"}/></a:bodyPr><a:lstStyle/>{body}</p:txBody></p:sp>'))
    def text(s, name, x, y, w, h, paras, anchor='t', **k): s.sp(name, x, y, w, h, prst('rect'), paras=paras, anchor=anchor, tx=True, **k)
    def icon(s, name, x, y, d, ic, c='ink', a=None): s.sp(name, x, y, d, d, icon_geom(ic), solid(c, a))
    def arrow(s, name, x1, y1, x2, y2, c='ink', a=70, w=1.75, dash=None, head=True, tail=False):
        fh, fv = x2 < x1, y2 < y1
        s.add((f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{s.nid()}" name="{X(name)}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr><a:xfrm' + str(" flipH=\"1\"" if fh else "") + str(" flipV=\"1\"" if fv else "") + f'><a:off x="{E(min(x1, x2))}" y="{E(min(y1, y2))}"/><a:ext cx="{E(abs(x2 - x1))}" cy="{E(abs(y2 - y1))}"/></a:xfrm>{prst("line")}<a:ln w="{int(w * 12700)}" cap="rnd">{solid(c, a)}' + str(f"<a:prstDash val=\"{dash}\"/>" if dash else "") + f'<a:round/>' + str("<a:headEnd type=\"oval\" w=\"sm\" len=\"sm\"/>" if tail else "") + str("<a:tailEnd type=\"triangle\" w=\"med\" len=\"med\"/>" if head else "") + f'</a:ln></p:spPr></p:cxnSp>'))
    def morph(s):
        x = parse_xml('<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159"><p:transition spd="slow" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" p14:dur="1400"><p159:morph option="byObject"/></p:transition></mc:Choice><mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>')
        s.sl._element.append(x)


def logo(s, x, y, h, right=False, bare=False, ink=False):
    """Official supplied logo file, never redrawn; on a dark theme a coloured logo sits on a light glass plaque."""
    B = s.T.get('brand')
    if not B: return
    import struct; h *= B.get('scale', 1)
    f = os.path.join(B['dir'], B['logo_dark'] if s.T['shade'] and B.get('logo_dark') and not ink else B['logo']); w0, h0 = struct.unpack('>II', open(f, 'rb').read()[16:24]); w = h * w0 / h0; pl = s.T['shade'] and not B.get('logo_dark')
    pl = pl and not ink
    if right: x -= w
    if pl and not bare and y < 1: s.sp('Logo band', 0, 0, s.W, 1.18, prst('rect'), solid('F7F9FC')); stripe(s, 0, 1.18, s.W); y = .59 - h / 2; pl = False
    if pl and not bare: p_ = min(.16, h * .30); q_ = p_ * .42; s.group('Logo plaque', x - p_, y - q_, w + 2 * p_, h + 2 * q_); s.sp('Logo plaque', x - p_, y - q_, w + 2 * p_, h + 2 * q_, squircle(p_, h + 2 * q_), grad([(0, 'FFFFFF', 100), (100, 'EEF2FA', 100)], 60), eff=shadow(s.T['shadow'], 40, .25, .08)); s.tree = s.root
    p = s.sl.shapes.add_picture(f, E(x), E(y), E(w), E(h)); p.name = B['name'] + ' logo'; p._element.nvPicPr.cNvPr.set('descr', B['name'] + ' logo')
def stripe(s, x, y, w):
    B = s.T.get('brand')
    if B:
        s.group('Brand line', x, y, w, .035); q = x
        for c, f in zip(B.get('stripe', ()), (.62, .18, .20)): s.sp('Brand line', q, y, w * f, .035, prst('rect'), solid(B.get('stripe_dark', {}).get(c, c) if s.T['shade'] and B.get('logo_dark') else c)); q += w * f
        s.tree = s.root


BRANDS = os.path.join(HERE, 'brands')
def brand(name):
    """A brand pack is a folder in brands/ with brand.json and the supplied logo files. Nothing is drawn or recoloured."""
    if not name: return None
    d = os.path.join(os.environ.get('OPALINE_BRANDS', BRANDS), name); B = json.load(open(os.path.join(d, 'brand.json'), encoding='utf-8')); B['dir'] = d; B['key'] = name; B.setdefault('name', name); c = B.get('stripe'); B.update(stripe=(list(c) * 3)[:3]) if c else None; return B


SOFT = lambda c, k=1: f'<a:effectLst>{shadow(c, 30 * k, .045, .030)}</a:effectLst>'
class Deck:
    def __init__(d, spec, T, art, size=(13.333, 7.5)):
        d.spec, d.T, d.art = spec, T, art; d.W, d.H = size; os.makedirs(art, exist_ok=True); mood(T); CUR['serif'] = spec.get('fonts') == 'serif'; CUR['lift'] = 0; d.prs = Presentation(); d.prs.slide_width, d.prs.slide_height = E(d.W), E(d.H)
        m = d.prs.slide_masters[0]; d.clean = copy.deepcopy(m._element); d.dress(m, T); d.on = m
        now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None, microsecond=0); c = d.prs.core_properties; c.author = c.last_modified_by = spec.get('author', ''); c.title, c.comments, c.created, c.modified = spec.get('title', ''), '', now, now
    def dress(d, m, T, wide=True):
        t = [r.target_part for r in m.part.rels.values() if r.reltype.endswith('/theme')][0]; t._blob = theme_xml(t.blob.decode(), T['scheme']).encode()
        if T['dark']: cm = m._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}clrMap'); [cm.set(a, b) for a, b in (('bg1', 'dk1'), ('tx1', 'lt1'), ('bg2', 'dk2'), ('tx2', 'lt2'))]
        # a slide added by hand starts wide, on the same light, with the same title
        for lay in [m, *m.slide_layouts] if wide else [m]:
            for sh in lay.placeholders:
                if sh._element.spPr.find(qn('a:xfrm')) is not None: sh.left, sh.width = int(sh.left * d.W / 10), int(sh.width * d.W / 10)
        st = m._element.find(qn('p:txStyles')).find(qn('p:titleStyle')).find(qn('a:lvl1pPr')); st.set('algn', 'l'); st.find(qn('a:defRPr')).set('sz', '3400')
        if T.get('night'):
            q = st.find(qn('a:defRPr')); f = q.find(qn('a:solidFill')); f is not None and f.getparent().replace(f, parse_xml(f'<a:solidFill{NS}><a:srgbClr val="FFFFFF"/></a:solidFill>'))
    def another(d, T, pic):
        """A second slide master with its own theme colours, so one deck can hold pages in several looks and each page stays native."""
        from pptx.opc.constants import RELATIONSHIP_TYPE as RT
        from pptx.opc.package import Part
        from pptx.opc.packuri import PackURI
        from pptx.parts.slide import SlideLayoutPart, SlideMasterPart
        first = d.prs.slide_masters[0]; pk = d.prs.part.package; ids = [int(v) for m in d.prs.slide_masters for v in [e.get('id') for e in m._element.iter(qn('p:sldLayoutId'))]] + [int(e.get('id')) for e in d.prs.part._element.iter(qn('p:sldMasterId'))]; nx = max(ids) + 1
        el = copy.deepcopy(d.clean); mp = SlideMasterPart(pk.next_partname('/ppt/slideMasters/slideMaster%d.xml'), first.part.content_type, pk, el); r = d.prs.part.relate_to(mp, RT.SLIDE_MASTER); L = d.prs.part._element.find(qn('p:sldMasterIdLst')); L.append(parse_xml(f'<p:sldMasterId{NS} id="{nx}" r:id="{r}"/>')); nx += 1
        t = next(r.target_part for r in first.part.rels.values() if r.reltype == RT.THEME); mp.relate_to(Part(pk.next_partname('/ppt/theme/theme%d.xml'), t.content_type, pk, t.blob), RT.THEME); I = el.find(qn('p:sldLayoutIdLst')); [I.remove(e) for e in list(I)]
        for lay in first.slide_layouts:
            q = SlideLayoutPart(pk.next_partname('/ppt/slideLayouts/slideLayout%d.xml'), lay.part.content_type, pk, copy.deepcopy(lay._element)); r = mp.relate_to(q, RT.SLIDE_LAYOUT); q.relate_to(mp, RT.SLIDE_MASTER); I.append(parse_xml(f'<p:sldLayoutId{NS} id="{nx}" r:id="{r}"/>')); nx += 1
        m = mp.slide_master; d.dress(m, T, False)
        for sh in m.placeholders:
            if sh._element.spPr.find(qn('a:xfrm')) is not None: sh.left, sh.width = int(sh.left * d.W / 10), int(sh.width * d.W / 10)
        d.ground(pic, m); return m
    def ground(d, pic, m=None):
        m = m or d.prs.slide_masters[0]; r = m.part.get_or_add_image_part(pic)[1]; c = m._element.cSld; b = c.find(qn('p:bg')); b is not None and c.remove(b); c.insert(0, parse_xml(f'<p:bg{NS}><p:bgPr><a:blipFill dpi="0" rotWithShape="1"><a:blip r:embed="{r}"/><a:srcRect/><a:stretch><a:fillRect/></a:stretch></a:blipFill><a:effectLst/></p:bgPr></p:bg>'))
def mood(T):
    """Tell the drawing parts which light they stand in."""
    CUR['dark'] = T['dark']; CUR['night'] = T.get('night', False); from color import lch; CUR['cool'] = CUR['night'] and not 45 < lch(T['scheme']['accent2'])[2] < 118
def at_page(T, k):
    """The colours of page k, counted from 1: its own look, or that of the deck."""
    return T.get('pages', {}).get(k, T)
def theme_xml(x, P):
    """Put the palette and fonts into an Office theme part."""
    sch = ''.join(f'<a:{k}><a:srgbClr val="{P[k]}"/></a:{k}>' for k in ('dk1', 'lt1', 'dk2', 'lt2', 'accent1', 'accent2', 'accent3', 'accent4', 'accent5', 'accent6', 'hlink', 'folHlink'))
    x = re.sub(r'<a:clrScheme.*?</a:clrScheme>', f'<a:clrScheme name="Opaline">{sch}</a:clrScheme>', x, flags=re.S); x = re.sub(r'(<a:majorFont>\s*<a:latin typeface=")[^"]*', r'\g<1>Calibri Light', x); return re.sub(r'(<a:minorFont>\s*<a:latin typeface=")[^"]*', r'\g<1>Calibri', x)
def find_office():
    """LibreOffice, wherever this system keeps it. OPALINE_SOFFICE names another place."""
    at = [os.environ.get('OPALINE_SOFFICE', ''), shutil.which('soffice') or '', shutil.which('libreoffice') or '', '/Applications/LibreOffice.app/Contents/MacOS/soffice', *[os.path.join(os.environ.get(k, ''), 'LibreOffice', 'program', 'soffice.exe') for k in ('ProgramFiles', 'ProgramFiles(x86)', 'ProgramW6432')], '/usr/lib/libreoffice/program/soffice', '/snap/bin/libreoffice', '/opt/libreoffice/program/soffice']
    return next((q for q in at if q and os.path.isfile(q)), None)
def office(p, to, out):
    """Convert with LibreOffice in its own profile, so two builds can run at once. None when it is not installed."""
    exe = find_office()
    if not exe: return None
    with tempfile.TemporaryDirectory() as t: subprocess.run([exe, '-env:UserInstallation=' + pathlib.Path(t).resolve().as_uri(), '--headless', '--convert-to', to, '--outdir', out, p], capture_output=True, timeout=600)
    q = os.path.join(out, os.path.splitext(os.path.basename(p))[0] + '.' + to); return q if os.path.exists(q) else None
def to_pdf(p):
    q = office(p, 'pdf', os.path.dirname(os.path.abspath(p)))
    if not q: raise SystemExit('PDF and PNG are printed by Chrome, Edge, Chromium or LibreOffice, and none was found. The other formats need nothing. OPALINE_BROWSER or OPALINE_SOFFICE can name one.')
    return q
