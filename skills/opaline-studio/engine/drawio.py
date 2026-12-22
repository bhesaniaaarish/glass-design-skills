"""The same pages as a draw.io (diagrams.net) file: native shapes, real connectors that stay attached, words you can type over."""
import base64, html, re, urllib.parse, zlib
import numpy as np
from pixels import BOX, jpeg, picture, resize
from base import at_page
from pptx import Presentation
from scene import Reader, flatten
U = 100; n1 = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.') if '.' in f'{v:.1f}' else f'{v:.1f}'; esc = lambda t: html.escape(str(t), True)
SKIP = (' far shadow', ' frost', ' light', ' colour')


def pack(t):
    """draw.io's own packing for stencils: URL-encode, raw deflate, base64."""
    c = zlib.compressobj(9, zlib.DEFLATED, -15); return base64.b64encode(c.compress(urllib.parse.quote(t, safe="~()*!.'").encode()) + c.flush()).decode()
def stencil(it):
    w, h = max(it['w'], .01) * U, max(it['h'], .01) * U; d = ''
    for p in it['paths']:
        for c in p: v = [n1(q * U) for q in c[1:]]; d += {'M': lambda: f'<move x="{v[0]}" y="{v[1]}"/>', 'L': lambda: f'<line x="{v[0]}" y="{v[1]}"/>', 'C': lambda: f'<curve x1="{v[0]}" y1="{v[1]}" x2="{v[2]}" y2="{v[3]}" x3="{v[4]}" y3="{v[5]}"/>', 'Z': lambda: '<close/>'}[c[0]]()
    cl = any(c[0] == 'Z' for p in it['paths'] for c in p); return (f'shape=stencil(' + str(pack((f"<shape w=\"{n1(w)}\" h=\"{n1(h)}\" aspect=\"variable\" strokewidth=\"inherit\"><foreground><path>{d}</path><" + str("fillstroke" if cl and it["fill"] else "stroke") + f"/></foreground></shape>"))) + f');')
def fill(f):
    if not f: return 'fillColor=none;'
    if f[0] == 'solid': return f'fillColor=#{f[1]};' + (f'fillOpacity={round(f[2] * 100)};' if f[2] < 1 else '')
    a, b = f[1][0], f[1][-1]; al = sum(q[2] for q in f[1]) / len(f[1])
    if f[2] in (0, 360): return f'fillColor=#{a[1]};gradientColor=#{b[1]};gradientDirection=east;' + (f'fillOpacity={round(al * 100)};' if al < 1 else '')
    return f'fillColor=#{a[1]};gradientColor=#{b[1]};gradientDirection=south;' + (f'fillOpacity={round(al * 100)};' if al < 1 else '')
def pen(l): return 'strokeColor=none;' if not l else f'strokeColor=#{l["c"]};strokeWidth={n1(l["w"] * 1.35)};' + (f'strokeOpacity={round(l["a"] * 100)};' if l['a'] < 1 else '') + (f'dashed=1;dashPattern={"6 4" if l["dash"] == "dash" else "2 3"};' if l['dash'] else '')
def label(tx):
    J = {'l': 'left', 'ctr': 'center', 'r': 'right'}; F = {'light': 'Calibri Light,Segoe UI Light,Helvetica Neue,Arial', 'text': 'Calibri,Carlito,Segoe UI,Arial', 'mono': 'Consolas,Menlo,monospace'}; out = ''
    for p in tx: out += f'<div style="text-align:{J[p["al"]]};line-height:{1.18 * p["line"]:.2f};margin-bottom:{p["after"]:g}px">' + ''.join(f'<span style="font-family:{F[r["f"]]};font-size:{r["sz"] * U / 72:.1f}px;color:#{r["c"]};' + ('font-weight:700;' if r['b'] else 'font-weight:300;' if r['f'] == 'light' else '') + '">' + esc(r['t']).replace('  ', '&nbsp; ') + '</span>' for r in p['runs']) + '</div>'
    return esc(out)
def radius(it): c = next((c for p in it['paths'] for c in p if c[0] == 'M'), None); return c[1] * .72 if c else 0


def page(pg, sl, k, T, img):
    items = [q for q in pg['items'] if not q['name'].startswith('Wallpaper')]; cells = []; gb = {}; ids = {}; o = lambda s, *a: cells.append(s)
    edges = {}; [edges.__setitem__((q['g'], q['name'][:-5]), q) for q in items if q['k'] == 'shape' and q['name'].endswith(' edge') and q['g'] is not None]
    for q in items:
        if q['g'] is not None and q['k'] != 'wire': b = gb.setdefault(q['g'], [1e9, 1e9, -1e9, -1e9]); b[0] = min(b[0], q['x']); b[1] = min(b[1], q['y']); b[2] = max(b[2], q['x'] + q['w']); b[3] = max(b[3], q['y'] + q['h'])
    seen = set(); wires = []; has = lambda q, e: q['name'].endswith(e)
    def geo(q, w=None): g = gb.get(q['g']) if q['g'] in seen else None; return f'<mxGeometry x="{n1((q["x"] - (g[0] if g else 0)) * U)}" y="{n1((q["y"] - (g[1] if g else 0)) * U)}" width="{n1(q["w"] * U)}" height="{n1(max(q["h"], .001) * U)}" as="geometry"/>'
    for i, q in enumerate(items):
        if q['k'] == 'wire': wires.append((i, q)); continue
        if q['g'] is not None and q['g'] not in seen:
            b = gb[q['g']]; seen.add(q['g']); nm = pg['groups'][q['g']]['name']; o(f'<mxCell id="p{k}g{q["g"]}" value="" style="group;connectable=0;" vertex="1" parent="1" tooltip="{esc(nm)}"><mxGeometry x="{n1(b[0] * U)}" y="{n1(b[1] * U)}" width="{n1((b[2] - b[0]) * U)}" height="{n1((b[3] - b[1]) * U)}" as="geometry"/></mxCell>')
        par = f'p{k}g{q["g"]}' if q['g'] is not None else '1'; cid = f'p{k}s{q["id"]}' if q.get('id') else f'p{k}n{i}'
        if q['k'] == 'pic': o(f'<mxCell id="{cid}" value="" style="shape=image;imageAspect=1;image=data:{q["type"]},{base64.b64encode(q["blob"]).decode()};" vertex="1" parent="{par}">{geo(q)}</mxCell>'); continue
        if q['k'] == 'table':
            o(f'<mxCell id="{cid}" value="" style="shape=table;startSize=0;container=1;collapsible=0;childLayout=tableLayout;fixedRows=1;rowLines=1;columnLines=0;strokeColor=#{T["scheme"]["accent2"]};strokeOpacity=60;fillColor=none;" vertex="1" parent="1">{geo(q)}</mxCell>'); yy = 0
            for a, r in enumerate(q['rows']):
                f = fill(r['cells'][0]['fill']); o(f'<mxCell id="{cid}r{a}" value="" style="shape=tableRow;horizontal=0;startSize=0;swimlaneHead=0;swimlaneBody=0;strokeColor=inherit;top=0;left=0;bottom=0;right=0;collapsible=0;dropTarget=0;{f}points=[[0,0.5],[1,0.5]];portConstraint=eastwest;" vertex="1" parent="{cid}"><mxGeometry y="{n1(yy * U)}" width="{n1(q["w"] * U)}" height="{n1(r["h"] * U)}" as="geometry"/></mxCell>'); yy += r['h']; xx = 0
                for b, c in enumerate(r['cells']): al = {'r': 'right', 'ctr': 'center'}.get(c['text'][0]['al'] if c['text'] else 'l', 'left'); o(f'<mxCell id="{cid}r{a}c{b}" value="{label(c["text"] or [])}" style="shape=partialRectangle;html=1;whiteSpace=wrap;connectable=0;strokeColor=inherit;overflow=hidden;fillColor=none;top=0;left=0;bottom=0;right=0;align={al};verticalAlign=middle;spacingLeft=12;spacingRight=12;" vertex="1" parent="{cid}r{a}"><mxGeometry x="{n1(xx * U)}" width="{n1(q["cols"][b] * U)}" height="{n1(r["h"] * U)}" as="geometry"/></mxCell>'); xx += q['cols'][b]
            continue
        if any(has(q, e) for e in SKIP) or q['soft']: continue
        base = has(q, ' base') or has(q, ' tint'); own = edges.get((q['g'], q['name'].rsplit(' ', 1)[0])) if base else None
        if has(q, ' edge') and any(z['g'] == q['g'] and z['name'] in (q['name'][:-5] + ' base', q['name'][:-5] + ' tint') for z in items): continue
        if not (q['fill'] or q['line'] or q['text']): continue
        st = ''; r = radius(q) if q['geom'] == 'custom' and base else 0
        if base: st = f'rounded=1;absoluteArcSize=1;arcSize={n1(r * 2 * U)};' if q['geom'] == 'custom' else {'diamond': 'rhombus;'}.get(q['geom'], ''); e = own['fill'][1][0] if own and own['fill'] else None; ln = f'strokeColor=#{e[1]};strokeOpacity={round(e[2] * 100)};strokeWidth=1;' if e else pen(q['line']); st += (f'fillColor=#{q["fill"][1][-1][1]};fillOpacity={92 if T["dark"] else 100};' if has(q, ' tint') else fill(q['fill'])) + ln + 'shadow=1;'
        elif q['geom'] == 'rect': st = fill(q['fill']) + pen(q['line']) if q['fill'] or q['line'] else 'text;strokeColor=none;fillColor=none;'
        elif q['geom'] == 'round': st = f'rounded=1;arcSize=50;' + fill(q['fill']) + pen(q['line'])
        elif q['geom'] in ('ellipse', 'diamond', 'triangle'): st = {'ellipse': 'ellipse;', 'diamond': 'rhombus;', 'triangle': 'triangle;direction=north;'}[q['geom']] + fill(q['fill']) + pen(q['line'])
        else: st = stencil(q) + fill(q['fill']) + pen(q['line'])
        if q['rot']: st += f'rotation={q["rot"]:.0f};'
        v = ''
        if q['text']:
            l, t, r_, b = q['ins']; al = q['text'][0]['al']; v = label(q['text']); st += f'html=1;whiteSpace={"wrap" if q["wrap"] else "nowrap"};overflow=visible;align={dict(l="left", ctr="center", r="right")[al]};verticalAlign={dict(t="top", ctr="middle", b="bottom")[q["anchor"]]};spacing=0;spacingLeft={n1(l * U)};spacingRight={n1(r_ * U)};spacingTop={n1(t * U - (4 if q["anchor"] == "t" else 0))};spacingBottom={n1(b * U)};'
        o(f'<mxCell id="{cid}" value="{v}" style="{st}" vertex="1" parent="{par}">{geo(q)}</mxCell>')
    P = ((.5, 0), (0, .5), (.5, 1), (1, .5), (.22, 1), (.78, 1))
    for i, q in wires:
        l = q['line']; st = 'html=1;rounded=1;arcSize=8;' + pen(l) + (f'endArrow=block;endFill=1;endSize={4 if l["w"] < 1.5 else 5};' if l['head'] else 'endArrow=none;'); pts = q['pts']; par = f'p{k}g{q["g"]}' if q['g'] in seen else '1'; gx, gy = (gb[q['g']][0], gb[q['g']][1]) if q['g'] in seen else (0, 0); pp = lambda p, a='': f'<mxPoint x="{n1((p[0] - gx) * U)}" y="{n1((p[1] - gy) * U)}"{a}/>'; mid = ''.join(pp(p) for p in pts[1:-1]); arr = f'<Array as="points">{mid}</Array>' if mid else ''
        if q['a'] and q['b']: a, b = P[q['a'][1]], P[q['b'][1]]; st += f'edgeStyle=orthogonalEdgeStyle;exitX={a[0]};exitY={a[1]};exitDx=0;exitDy=0;entryX={b[0]};entryY={b[1]};entryDx=0;entryDy=0;' if mid else f'exitX={a[0]};exitY={a[1]};exitDx=0;exitDy=0;entryX={b[0]};entryY={b[1]};entryDx=0;entryDy=0;'; o(f'<mxCell id="p{k}e{i}" value="" style="{st}" edge="1" parent="1" source="p{k}s{q["a"][0]}" target="p{k}s{q["b"][0]}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')
        else: s0, s1 = ' as="sourcePoint"', ' as="targetPoint"'; o(f'<mxCell id="p{k}e{i}" value="" style="{st}" edge="1" parent="{par}"><mxGeometry relative="1" as="geometry">{pp(pts[0], s0)}{pp(pts[-1], s1)}{arr}</mxGeometry></mxCell>')
    nm = re.sub(r'\*\*', '', sl['title']).replace('\n', ' '); return f'<diagram id="opaline{k}" name="{esc(f"{k}. {nm}"[:60])}"><mxGraphModel dx="1400" dy="800" grid="1" gridSize="5" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1333" pageHeight="750" background="#{T["scheme"]["dk1"] if T["dark"] else "FFFFFF"}" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="bg" value="Background" style="locked=1;" parent="0"/><mxCell id="p{k}bg" value="" style="shape=image;imageAspect=0;aspect=fixed;movable=0;resizable=0;image=data:image/jpeg,{img};" vertex="1" parent="bg"><mxGeometry width="1333.3" height="750" as="geometry"/></mxCell><mxCell id="1" value="Page" parent="0"/>{"".join(cells)}</root></mxGraphModel></diagram>'
def build(spec, pptx, T, out):
    d = []
    spec = dict(spec, slides=[q for q in spec['slides'] if q['page'] != 'text'])
    for k, (s, sl) in enumerate(zip(Presentation(pptx).slides, spec['slides']), 1):
        t = at_page(T, k); rd = Reader(t); pg = flatten(rd.page(s), t['scheme'][rd.map['tx1']]); w = next(q for q in pg['items'] if q['name'].startswith('Wallpaper')); im = resize(picture(w['blob']), (1000, 562), BOX); d.append(page(pg, sl, k, t, base64.b64encode(jpeg(im, 72)).decode()))
    open(out, 'w', encoding='utf8').write('<?xml version="1.0" encoding="UTF-8"?><mxfile host="Opaline" type="device" version="24.7.17">' + ''.join(d) + '</mxfile>'); return out
