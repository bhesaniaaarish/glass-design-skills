"""Opaline drawing kit: smoked glass, flat tiles with a fine edge, real shadows, exact lines and measured words.
Rules kept in code: one glass level, one highlight colour used once per page, no text under 9.5 pt, true minus signs."""
import json, math, os, re, sys
from PIL import ImageFont
from base import *
from icon import guess
import base
from pptx.chart.data import CategoryChartData, XyChartData, BubbleChartData
from pptx.enum.chart import XL_CHART_TYPE as XT, XL_MARKER_STYLE as MS, XL_TICK_MARK as TM, XL_LEGEND_POSITION as LP, XL_LABEL_POSITION as DP
from pptx.util import Pt
ln = line_; CN, AN = 'http://schemas.openxmlformats.org/drawingml/2006/chart', 'http://schemas.openxmlformats.org/drawingml/2006/main'
big = lambda t, sz, c='ink', a=None: run(t, sz, c, False, spc=-sz * (1.2 if (base.CUR['dark'] or base.CUR['lift']) and sz < 60 else 2.1), font='+mn' if (base.CUR['dark'] or base.CUR['lift']) and sz < 60 else '+mj', a=a)
SER = ['a1', 'a5', 'a4', 'a2', 'mute']; HI, HINK, GOOD = 'a3', 'paper', 'mute'
dk = lambda c, m=62: (c, ('lumMod', m * 1000)); lt = lambda c, m=60: (c, ('lumMod', m * 1000), ('lumOff', (100 - m) * 1000))
_F = {}
def tw(t, sz, b=False):
    """Width of a line of words in inches (Calibri metrics)."""
    if b not in _F:
        for p in (f'/usr/share/fonts/truetype/crosextra/Carlito-{"Bold" if b else "Regular"}.ttf', os.path.join(HERE, 'fonts', f'Carlito-{"Bold" if b else "Regular"}.ttf'), 'calibrib.ttf' if b else 'calibri.ttf', 'DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'):
            try: _F[b] = ImageFont.truetype(p, 200); break
            except OSError: continue
    return _F[b].getlength(re.sub(r'[\x00-\x1f]', ' ', str(t))) / 200 * step(sz) / 72


# ------------------------------------------------------------------ material
def cast(s, k=1.0): D = s.T['dark']; return shadow('000000' if D else s.T['shadow'], 58 if D else 26, .13 * k, .055 * k)
ROOT = {'Glass', 'Diagram', 'Process', 'Chart', 'Bridge', 'Flow', 'Heat', 'Options', 'Plan', 'Map', 'Table glass', 'Facts', 'History', 'Card'}
def pane(s, n, x, y, w, h, r=.22, lift=1.0, tint=None, ice=False):
    """Smoked glass: far and near shadow, frost that follows when moved, a dark tint, soft light from above, one fine edge."""
    D = s.T['dark']; m = min(w, h); r = min(r, m * .5); g = squircle(r, m); c = '000000' if D else s.T['shadow']
    if ice and not D:
        s.plated = getattr(s, 'plated', False); body(s, n, x, y, w, h, r, skin(s, 'task')[0], 'a1'); b = min(w * .34, h * .8); t = min(h * .7, 3.0); path(s, n + ' slant of light', [(x + r, y + .02), (x + r + b, y + .02), (x + r + b * .42, y + t), (x + .02, y + t), (x + .02, y + r)], grad([(0, 'FFFFFF', 15), (100, 'FFFFFF', 0)], 90)); return
    if s.T.get('night'):                                     # frosted white glass on the dark ground; a sheet inside a sheet is only a lighter pane
        if n in ROOT and w > 5 or not getattr(s, 'plated', False):
            s.plated = n in ROOT and w > 5; s.sp(n + ' far shadow', x, y, w, h, g, bg=True, eff=shadow('000000', 58, .58 * lift, .24 * lift)); s.sp(n + ' frost', x, y, w, h, g, bg=True, eff=shadow('000000', 34, .07, .025)); s.sp(n + ' tint', x, y, w, h, g, grad([(0, 'FFFFFF', 97), (100, 'EAF0FE', 95)], 90)); fine(s, n, x, y, w, h, r)
            s.sp(n + ' edge', x, y, w, h, squircle(r, m, .013), grad([(0, 'FFFFFF', 100), (55, 'FFFFFF', 86), (100, 'C9D8FB', 90)], 90))
        else:
            s.sp(n + ' sheet', x, y, w, h, g, grad([(0, 'FFFFFF', 100), (100, 'FCFDFF', 97)], 90), eff=shadow(c, 20, .16, .05)); s.sp(n + ' edge', x, y, w, h, squircle(r, m, .0095), grad([(0, 'a2', 20), (100, 'a2', 44)], 90))
        if tint: s.sp(n + ' colour', x, y, w, h, g, grad([(0, tint, 14), (100, tint, 6)], 90))
        return
    if not D:
        if n in ROOT and w > 5 or not getattr(s, 'plated', False):
            s.plated = n in ROOT and w > 5; s.sp(n + ' far shadow', x, y, w, h, g, bg=True, eff=shadow(c, 40, .62 * lift, .26 * lift)); s.sp(n + ' mid shadow', x, y, w, h, g, bg=True, eff=shadow(c, 26, .22 * lift, .09 * lift)); s.sp(n + ' frost', x, y, w, h, g, bg=True, eff=shadow(c, 24, .08, .03)); s.sp(n + ' tint', x, y, w, h, g, grad([(0, 'FFFFFF', 84), (48, 'FFFFFF', 50), (100, 'FFFFFF', 70)], 52))
            if tint: s.sp(n + ' colour', x, y, w, h, g, grad([(0, tint, 16), (100, tint, 7)], 90))
            fine(s, n, x, y, w, h, r); s.sp(n + ' edge', x, y, w, h, squircle(r, m, .014), grad([(0, 'FFFFFF', 100), (45, 'FFFFFF', 78), (100, 'a2', 38)], 60))
        else:
            s.sp(n + ' sheet', x, y, w, h, g, grad([(0, 'FFFFFF', 90), (100, 'FFFFFF', 58)], 70), eff=shadow(c, 22, .18, .06)); tint and s.sp(n + ' colour', x, y, w, h, g, grad([(0, tint, 16), (100, tint, 7)], 90)); fine(s, n, x, y, w, h, r); s.sp(n + ' edge', x, y, w, h, squircle(r, m, .0095), grad([(0, 'FFFFFF', 100), (100, 'a2', 44)], 60))
        return
    s.sp(n + ' far shadow', x, y, w, h, g, bg=True, eff=shadow(c, 62 if D else 20, .52 * lift, .20 * lift)); s.sp(n + ' frost', x, y, w, h, g, bg=True, eff=shadow(c, 52 if D else 14, .10, .035))
    s.sp(n + ' tint', x, y, w, h, g, grad([(0, 'paper', 56), (100, 'paper', 72)], 90) if D else grad([(0, 'FFFFFF', 94), (100, 'FFFFFF', 84)], 90))
    if tint: s.sp(n + ' colour', x, y, w, h, g, grad([(0, tint, 22 if D else 16), (100, tint, 9 if D else 7)], 90))
    if ice and D: s.sp(n + ' glass', x, y, w, h, g, GLASS)
    s.sp(n + ' light', x, y, w, min(h, 1.5), squircle(r, min(w, min(h, 1.5))), grad([(0, 'FFFFFF', (22 if ice else 10) if D else 60), (100, 'FFFFFF', 0)], 90))
    s.sp(n + ' edge', x, y, w, h, squircle(r, m, .0095), grad([(0, 'FFFFFF', 82 if ice else 66), (22, 'FFFFFF', 34), (100, 'FFFFFF', 30 if ice else 15)], 90) if D else grad([(0, 'a2', 16), (100, 'a2', 46)], 90))
def tile(s, n, x, y, w, h, *a, **k):
    kind = k.get('kind', a[0] if a else 'task'); s._skin = skin(s, kind)
    s._clear = clear(s, kind)
    if s.T['dark'] or kind == 'ghost' or s._clear: return tile_(s, n, x, y, w, h, *a, **k)
    with ondark(): return tile_(s, n, x, y, w, h, *a, **k)
def tile_(s, n, x, y, w, h, kind='task', sub='', icon=None, sz=12, al=None, stack=False, r=.11, face=None, sub_sz=None, no=None, sizes=None):
    """A solid part of a drawing. kind: task, primary, hot (the one highlight), start, end, decision, ghost."""
    D = s.T['dark']; m = min(w, h); pill = kind in ('start', 'end'); g = prst('diamond') if kind == 'decision' else squircle(m * .5 if pill else min(r, m * .3), m, None, pill)
    f, A, tx = s._skin; e = (A, 95, 38)
    with s.group(n, x, y, w, h):
        if s._clear: i = glass(s, n, x, y, w, h, min(r, m * .3), RIM.get(kind, 'a1'), pill, kind == 'decision')
        elif not D and kind != 'ghost': i = body(s, n, x, y, w, h, min(r, m * .3), f, A, pill, kind == 'decision')
        else: s.sp(n + ' base', x, y, w, h, g, f, eff=cast(s) if kind != 'ghost' else ''); i = s.id
        if not D and kind != 'ghost': pass
        elif kind == 'decision': s.sp(n + ' edge', x, y, w, h, g, NOFILL, ln(e[0], 80, .9))
        else: s.sp(n + ' edge', x, y, w, h, squircle(m * .5 if pill else min(r, m * .3), m, .0085, pill), grad([(0, 'FFFFFF', 95), (30, 'FFFFFF', 58), (100, 'FFFFFF', 34)], 90) if D else grad([(0, e[0], e[1]), (100, e[0], e[2])], 90))
        if D and kind != 'decision' and h > .3: s.sp(n + ' shine', x + .015, y + .015, w - .03, h - .03, squircle(m * .5 if pill else min(r, m * .3), m, None, pill), grad([(0, 'FFFFFF', 11), (100, 'FFFFFF', 0)], 90))
        if kind != 'decision' and w > .9 and (D and kind == 'hot'): s.sp(n + ' accent', x + w / 2 - .17, y - .005, .34, .028, prst('roundRect', ('adj', 50000)), solid(A))
        if no: s.sp(n + ' step', *((x + w * .25 - .11, y + h * .25 - .11) if kind == 'decision' else (x - .09, y - .09)), .22, .22, prst('ellipse'), solid(HI if kind == 'hot' else 'FFFFFF' if D else 'a1'), eff=cast(s, .6), paras=[para(run(no, 9.5, 'paper', True), 'ctr')], anchor='ctr')
        q = min(.27 if sz > 11.6 or stack else .235, h * .42) if icon else 0; al = al or ('l' if icon and not stack else 'ctr'); ss = sub_sz or max(9.5, sz - 1.75)
        if icon and stack: s.icon(n + ' icon', x + w / 2 - q / 2, y + h * .15, q, icon, tx)
        elif icon and not D and kind != 'ghost': q = min(.50, h * .56); (lens(s, n, x + .15, y + h / 2 - q * .41, q * .82, icon, False, RIM.get(kind, 'a1')) if s._clear else lens(s, n, x + .12, y + h / 2 - q / 2, q, icon, True)); q += .02
        elif icon: s.icon(n + ' icon', x + .11, y + h / 2 - q / 2, q, icon, tx)
        room = w - ((.11 + q + .08) if icon and not stack else .10 if al == 'ctr' else .14) - (.10 if s._clear else .05); a_, b_, sub = (*sizes, sub) if sizes else settle(face or n, sub, sz, room, h - .05 - (h * .15 + q if stack and icon else 0), sz - ss); ps = [para(run(face or n, a_, tx, True), al, line=92)] + ([para(run(sub, b_, tx, a=92), al, line=94)] if sub else [])
        s.sp(n + ' text', x, y + (h * .15 + q if stack and icon else 0), w, h - (h * .15 + q if stack and icon else 0), prst('rect'), paras=ps, anchor='ctr', ins=((.11 + q + .08) if icon and not stack else .05 if al == 'ctr' else .14, .02, .13 if sizes else .05, .03), tx=True)
    return (i, x, y, w, h)
def wire(s, n, a, b, side=(3, 1), c='ink', al=80, w=1.15, dash=None, head=True, bend=50, label='', sub='', lc='ink', pos=None, port=False, lz=11):
    """A real connector glued to both parts. side: 0 top, 1 left, 2 bottom, 3 right. Straight, one bend or two bends."""
    if s.T['dark']: al, w = 100, w * 1.15
    pt = lambda n_, k: {0: (n_[1] + n_[3] / 2, n_[2]), 1: (n_[1], n_[2] + n_[4] / 2), 2: (n_[1] + n_[3] / 2, n_[2] + n_[4]), 3: (n_[1] + n_[3], n_[2] + n_[4] / 2)}[k]; (x1, y1), (x2, y2) = pt(a, side[0]), pt(b, side[1]); lip = 0 if s.T['dark'] or not port else .050; y1 += lip * (side[0] == 2); y2 += lip * (side[1] == 2); dx, dy = x2 - x1, y2 - y1; V = [k in (0, 2) for k in side]; at = ''
    if abs(dx) < .012 or abs(dy) < .012: geo = prst('line'); ox, oy, cx, cy = min(x1, x2), min(y1, y2), abs(dx), abs(dy); at = (' flipH="1"' if dx < -.001 else '') + (' flipV="1"' if dy < -.001 else '')
    else:
        geo = prst('bentConnector2') if V[0] != V[1] else prst('bentConnector3', ('adj1', bend * 1000)); ox, oy, cx, cy = min(x1, x2), min(y1, y2), abs(dx), abs(dy)
        if V[0]: mx, my = (x1 + x2) / 2, (y1 + y2) / 2; ox, oy, cx, cy = mx - abs(dy) / 2, my - abs(dx) / 2, abs(dy), abs(dx); at = f' rot="{5400000 if dy > 0 else 16200000}"' + (' flipV="1"' if (dx > 0) == (dy > 0) else '')
        else: at = (' flipH="1"' if dx < 0 else '') + (' flipV="1"' if dy < 0 else '')
    s.add((f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{s.nid()}" name="{X(n)}"/><p:cNvCxnSpPr><a:stCxn id="{a[0]}" idx="{side[0]}"/><a:endCxn id="{b[0]}" idx="{side[1]}"/></p:cNvCxnSpPr><p:nvPr/></p:nvCxnSpPr><p:spPr><a:xfrm{at}><a:off x="{E(ox)}" y="{E(oy)}"/><a:ext cx="{E(cx)}" cy="{E(cy)}"/></a:xfrm>{geo}<a:ln w="{int(w * 12700)}">{solid(c, al)}' + str(f"<a:prstDash val=\"{dash}\"/>" if dash else "") + f'<a:round/>' + str("<a:headEnd type=\"oval\" w=\"sm\" len=\"sm\"/>" if port else "") + str("<a:tailEnd type=\"triangle\" w=\"med\" len=\"med\"/>" if head else "") + f'</a:ln>{SOFT(s.T["shadow"]) if w > 1.2 else ""}</p:spPr></p:cxnSp>'))
    if label:
        lw = max(tw(label, lz, True), tw(sub, 10) if sub else 0) + .06; ps = [para(run(label, lz, lc, True), line=92)] + ([para(run(sub, 10, 'soft'), line=92)] if sub else []); hh = .20 * lz / 11 + (.17 if sub else 0)
        if pos: lx, ly = pos
        elif V[0] and V[1] and abs(dy) < .6: lx, ly = x1 + .09, (y1 + y2) / 2 - hh / 2 - .01
        elif V[0]: lx, ly = x1 + .08, (y1 + (.09 if dy > 0 else -.19 - hh))
        elif geo.count('line'): lx, ly = (x1 + x2) / 2 - lw / 2, y1 - .05 - hh
        else: lx, ly = x1 + .06, y1 - .05 - hh
        if not pos and geo.count('line') and not sub and (abs(dx) < lw + .02 if not V[0] else abs(dy) < hh + .02):
            cw = lw + .14; lx, ly = ((x1 + x2) / 2 - cw / 2, y1 - .07 - hh - .02) if not V[0] else (x1 + .07, (y1 + y2) / 2 - hh / 2 - .02); chip(s, n + ' label', lx, ly, cw, hh + .04, [para(run(label, lz, 'paper' if s.T.get('shade') and not s.T.get('night') else 'ink', True), 'ctr', line=92)]); return
        s.text(n + ' label', lx, ly, lw + .06, hh, ps, 'ctr', wrap=False)
def loop(s, n, a, b, side=(2, 4), drop=.3, c='ink', al=85, w=1.15, dash='dash'):
    """A return line that leaves and arrives from below. It is a real connector, so it follows both parts."""
    f = {2: .5, 4: .22, 5: .78}; x1, x2 = a[1] + a[3] * f[side[0]], b[1] + b[3] * f[side[1]]; y1, y2 = a[2] + a[4], b[2] + b[4]; low = max(y1, y2) + drop; dy = y2 - y1; h = max(abs(dy), 1 / 72); up = dy < 0; adj = (low - y1) / h if not up else (low - y1) / -h; mx, my = (x1 + x2) / 2, (y1 + y2) / 2; L = abs(x2 - x1); flip = (x2 > x1) == (not up)
    s.add((f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{s.nid()}" name="{X(n)}"/><p:cNvCxnSpPr><a:stCxn id="{a[0]}" idx="{side[0]}"/><a:endCxn id="{b[0]}" idx="{side[1]}"/></p:cNvCxnSpPr><p:nvPr/></p:nvCxnSpPr><p:spPr><a:xfrm rot="{16200000 if up else 5400000}"' + str(' flipV="1"' if flip else '') + f'><a:off x="{E(mx - h / 2)}" y="{E(my - L / 2)}"/><a:ext cx="{E(h)}" cy="{E(L)}"/></a:xfrm>' + str(prst('bentConnector3', ('adj1', adj * 100000))) + f'<a:ln w="{int(w * 12700)}">{solid(c, al)}<a:prstDash val="{dash}"/><a:round/><a:tailEnd type="triangle" w="med" len="med"/></a:ln></p:spPr></p:cxnSp>')); return low
def fit(t, sz, room, lo=10, b=False):
    """The largest size, from sz down to lo, at which one line fits."""
    while sz > lo and tw(t, sz, b) > room: sz -= .25
    return sz
def rows(t, sz, b, room):
    """How many lines the words take."""
    n, cur = 1, ''
    for q in str(t).split(): n, cur = (n + 1, q) if cur and tw(cur + ' ' + q, sz, b) > room else (n, (cur + ' ' + q).strip())
    return n
def most(t, sz, room, n=2, lo=10, b=True):
    """The largest size at which the words take at most n lines."""
    while sz > lo and rows(t, sz, b, room) > n: sz -= .25
    return sz
def settle(name, sub, sz, room, h, gap=1.9):
    """Sizes for a name and its detail: smaller first, then two lines, then no detail. Never outside the box."""
    a = fit(name, sz, room, max(9.5, sz - 3), True); two = tw(name, a, True) > room
    if two: a = min(fit(q, sz - 1, room, 8.5, True) for q in name.split())
    b = fit(sub, sz - gap, room, 9.5) if sub else 0; lines = rows(name, a, True, room - .02); n2 = rows(sub, b, False, room - .02) if sub else 0; tall = (lines * step(a) * 1.12 + n2 * (step(b) if b else 0) * 1.14) / 72
    while sub and tall > h and a > 10.5: a -= .5; b = max(9.5, b - .3); tall = (rows(name, a, True, room - .02) * step(a) * 1.12 + rows(sub, b, False, room - .02) * step(b) * 1.14) / 72
    return a, b, sub if tall <= h + .01 else ''
def under(s, at, mk):
    """Lines drawn after `mk` go below the parts drawn since `at`."""
    return  # lines stay above the parts: their ends sit exactly on the edges, and no shadow dulls an arrowhead
def rule(s, n, x1, y1, x2, y2, a=22, w=.6, dash=None, c='ink'): s.arrow(n, x1, y1, x2, y2, c, min(100, int(a * 1.4)), w, dash, head=False)
def dot(s, n, x, y, d=.12, c='a1', ring=True): s.sp(n, x - d / 2, y - d / 2, d, d, prst('ellipse'), solid(c), ln('FFFFFF' if s.T['dark'] else 'FFFFFF', 90, .75) if ring else NOLINE, cast(s, .6))
def disc(s, n, x, y, t, d=.21, hot=False, sz=9.5):
    d > .28 and s.sp(n + ' ring', x - d * .64, y - d * .64, d * 1.28, d * 1.28, prst('ellipse'), solid('FFFFFF', 55), ln(HI if hot else 'a1', 45, .4))
    s.sp(n, x - d / 2, y - d / 2, d, d, prst('ellipse'), solid(HI if hot else 'FFFFFF') if s.T['dark'] else grad([(0, (HI if hot else 'a1', ('lumMod', 88000), ('lumOff', 16000)), 100), (55, HI if hot else 'a1', 100), (100, (HI if hot else 'a1', ('lumMod', 72000)), 100)], 60), ln('a1' if s.T['dark'] else 'FFFFFF', 80, .6), cast(s, .7), [para(run(t, sz, HINK if hot else 'paper' if s.T['dark'] else 'FFFFFF', True), 'ctr')], 'ctr')
def note(s, n, px, py, x, y, w, a, b='', hot=False, al='l', up=None):
    """A sentence tied to the exact point it talks about."""
    h = .24 + (.2 if b else 0) + .04; below = y > py; lx = px
    rule(s, n + ' lead', px, py, px, y - .03 if below else y + h, 75, .75, c=HI if hot else 'ink'); s.text(n, x + (.10 if al == 'l' else 0), y, w - (.10 if al == 'l' else 0), h, [para(run(a, 13, 'hi' if hot else 'ink', True), al, line=92)] + ([para(run(b, 11, 'soft'), al, line=94)] if b else []))
def stat(s, n, x, y, w, v, t, sz=44, c='hi', al='l'):
    with lift(): stat_(s, n, x, y, w, v, t, sz, c, al)
def stat_(s, n, x, y, w, v, t, sz, c, al):
    s.text(n, x, y, w, sz / 72 * 1.12 + .62, [para(big(v, sz, c), al, line=88, after=2), para(run(t, 13, 'ink'), al, line=98)])


# ------------------------------------------------------------------ words
def rich2(*a, **k):
    with lift(): return rich2_(*a, **k)
def lead_(*a, **k):
    with lift(): return rich(*a, **k)
def ttl(t, sz, hot=False):
    """Words of a title. With the serif pairing they are Georgia, and what matters is bold."""
    cool = base.CUR.get('cool') and base.CUR['lift']        # on a cool dark ground white leads and the tint steps back; a warm tint leads by itself
    if base.CUR.get('serif'): return run(t, sz * .84, 'acc' if hot != bool(cool) else 'ink', hot, spc=-sz * .5, font='Georgia')
    return run(t, sz, 'ink' if cool else 'acc', True, spc=-sz * 1.6, font='+mn') if hot else big(t, sz, 'acc') if cool else big(t, sz)
def balance(t, sz, room):
    """A title that needs two lines breaks before the part that matters, so no word is left alone."""
    p = plain_(t)
    if '\n' in t or tw(p, sz, True) <= room or ' **' not in t: return t
    a, b = t.split(' **', 1); return a + '\n**' + b if max(tw(plain_(a), sz), tw(plain_(b), sz, True)) <= room else t
def rich2_(t, sz, al='l', line=94): return [para([ttl(p, sz, k % 2 == 1) for k, p in enumerate(l.split('**')) if p], al, line=line) for l in t.split('\n')]
plain_ = lambda t: str(t).replace('**', '')
PLATE = {'batch', 'versus', 'arch', 'phones'}
def inset(s): return (.94, 11.45) if s.T.get('night') else (.62, 12.09)
def plate(s, x=.62, y=1.60, w=12.09, h=5.22):
    """One sheet of frosted white glass under a page that has no panel of its own."""
    if s.T.get('night'):
        with s.group('Glass', x, y, w, h): pane(s, 'Glass', x, y, w, h, .26)
        s.tree = s.root
def head(s, d, k, w=12.1, sz=34, y=.40, lead_w=10.6):
    with lift(): head_(s, d, k, w, sz, y, lead_w)
    d.get('page') in PLATE and plate(s)
def head_(s, d, k, w, sz, y, lead_w):
    s.tree = s.root; s.sp('Title', .60, y, w, .66, prst('rect'), paras=rich2(d['title'], sz), anchor='t', ph='<p:ph type="title"/>')
    if d.get('lead'): s.text('Reading', .62, y + .70, lead_w + 1.4, .34, [rich(d['lead'], fit(plain_(d['lead']), 17, lead_w + 1.3, 14), 'soft')], 'ctr')
    foot(s, d, k)
def side(s, d, k, w=3.0, sz=33, lh=None):
    with lift(): return side_(s, d, k, w, sz, lh)
def side_(s, d, k, w, sz, lh):
    """Headline and lead in the left column."""
    foot(s, d, k); n = 1; cur = ''
    for q in d['title'].replace('**', '').split(): n, cur = (n + 1, q) if tw((cur + ' ' + q).strip(), sz * .97, True) > w else (n, (cur + ' ' + q).strip())
    h = n * sz / 72 * 1.16; s.sp('Title', .60, .52, w + .3, h + .1, prst('rect'), paras=rich2(d['title'], sz), anchor='t', ph='<p:ph type="title"/>'); y = .52 + h + .20; m = 1; cur = ''
    for q in d['lead'].split(): m, cur = (m + 1, q) if tw((cur + ' ' + q).strip(), 14.3) > w else (m, (cur + ' ' + q).strip())
    s.text('Reading', .62, y, w + .1, m * .245 + .1, [rich(d['lead'], 14, 'soft', line=106)]); return y + m * .245 + .1
def foot(s, d, k):
    with lift(): foot_(s, d, k)
def foot_(s, d, k):
    s.tree = s.root; n = len(s.d.spec['slides']); t = d.get('note', ''); B = s.T.get('brand') if d.get('page') != 'section' else None; x = .62
    if B: import struct; from base import logo; lf = os.path.join(B['dir'], B['logo_dark'] if s.T['shade'] and B.get('logo_dark') else B['logo']); a, b = struct.unpack('>II', open(lf, 'rb').read()[16:24]); h = .225 * B.get('scale', 1); (s.T['shade'] and not B.get('logo_dark')) or logo(s, .62 + (.08 if s.T['shade'] and not B.get('logo_dark') else 0), 7.20 - h / 2, .225); x = .62 + h * a / b + (.38 if s.T['shade'] and not B.get('logo_dark') else .20)
    ft = 'ink'; fs = 'soft'; yt = 7.08
    if B and s.T['shade'] and not B.get('logo_dark'): s.sp('Footer band', 0, 7.0, s.W, .5, prst('rect'), solid('F7F9FC')); logo(s, .62, 7.27 - h / 2, .225, bare=True); x = .62 + h * a / b + .20; ft = 'paper' if s.T['dark'] else s.T['scheme']['dk1']; fs = 'deep' if s.T['dark'] else s.T['scheme']['dk2']; yt = 7.15
    s.text('Document', x, yt, 4.6 - (x - .62), .24, [para([run(s.d.spec['title'], 10, ft, True)] + ([run('    ' + s.T['brand']['confidential'], 10, fs)] if (s.T.get('brand') or {}).get('confidential') else []))], 'ctr'); t and s.text('Basis', 3.9, yt, 6.6, .24, [para(run(t, 10, fs), 'ctr')], 'ctr')
    if 3 < n < 40: u = 1.5; x_ = s.W - 1.62 - .22 - u + .30; hair(s, 'Page scale', [[(x_ + u * i / (n - 1), yt + .16), (x_ + u * i / (n - 1), yt + .09)] for i in range(n)], ft, 45, .6); s.sp('Page now', x_ + u * (k - 1) / (n - 1) - .011, yt + .045, .022, .125, prst('rect'), solid(FT3 if (FT3 := s.T['scheme']['accent3']) else 'a3'))
    s.text('Page', s.W - 1.62, yt, 1, .24, [f'<a:p><a:pPr algn="r"/><a:fld id="{{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}}" type="slidenum"><a:rPr lang="en-GB" sz="1000" b="1" dirty="0">{solid(ft)}<a:latin typeface="+mn-lt"/></a:rPr><a:t>{k}</a:t></a:fld>{run(f" of {n}", 10, fs)}</a:p>'], 'ctr')


# ------------------------------------------------------------------ charts: native, edited by right-click
def X_(f): return parse_xml(re.sub(r'^<a:(\w+)', rf'<a:\1 xmlns:a="{AN}"', f, count=1))
def spPr(e, *xs):
    sp = e.get_or_add_spPr(); [sp.remove(c) for c in list(sp)]; [sp.append(X_(x)) for x in xs]; return sp
def stroke(c, w, a=100, dash=None): return (f'<a:ln w="{int(w * 12700)}" cap="rnd">{solid(c, a)}' + str(f"<a:prstDash val=\"{dash}\"/>" if dash else "") + f'<a:round/></a:ln>')
def chart(s, n, kind, x, y, w, h, cats, series, lines=(), focus=None, labels=False, fmt='#,##0', legend=False, sz=11, gap=48, lo=None, hi=None, axis=True, dim=False, unit=None):
    """series: [(name, values)]. Names listed in `lines` are drawn as lines over the bars or area, from the same worksheet."""
    T = dict(column=XT.COLUMN_CLUSTERED, stacked=XT.COLUMN_STACKED, full=XT.COLUMN_STACKED_100, bar=XT.BAR_CLUSTERED, line=XT.LINE, area=XT.AREA, stackarea=XT.AREA_STACKED, doughnut=XT.DOUGHNUT, radar=XT.RADAR_FILLED, scatter=XT.XY_SCATTER, bubble=XT.BUBBLE)[kind]; D = s.T['dark']
    if kind == 'scatter': cd = XyChartData(); [[q := cd.add_series(a), [q.add_data_point(*p) for p in v]] for a, v in series]
    elif kind == 'bubble': cd = BubbleChartData(); [[q := cd.add_series(a), [q.add_data_point(*p) for p in v]] for a, v in series]
    else: cd = CategoryChartData(); cd.categories = cats; [cd.add_series(a, v) for a, v in series]
    gf = s.sl.shapes.add_chart(T, E(x), E(y), E(w), E(h), cd); gf.name = f'{n} (right-click, Edit Data)'; c = gf.chart; cs = c._chartSpace; [e.set('val', str(abs(int(e.get('val'))))) for t in ('axId', 'crossAx') for e in cs.iter(f'{{{CN}}}{t}')]; o = cs.find(f'{{{CN}}}txPr'); o is not None and cs.remove(o)
    cs.find(f'{{{CN}}}chart').addnext(parse_xml(f'<c:txPr xmlns:c="{CN}" xmlns:a="{AN}"><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="{int(sz * 100)}">{solid("ink")}</a:defRPr></a:pPr><a:endParaRPr lang="en-GB"/></a:p></c:txPr>'))
    c.has_title = False; c.has_legend = legend
    if legend: c.legend.position = LP.TOP; c.legend.include_in_layout = False
    pl = c.plots[0]; bars = [q for q in series if q[0] not in lines]
    if kind in ('column', 'stacked', 'bar', 'full'): pl.gap_width = gap; pl.overlap = 100 if kind in ('stacked', 'full') else (-8 if len(bars) > 1 else 0)
    if kind == 'bubble': pl.bubble_scale = 60 if h > 2 else 130
    for j, sr in enumerate(list(pl.series)):
        col = SER[j % 5]; e = sr._element
        if lines and kind == 'column': col = dk('a2', 62) if D else ('a2', ('satMod', 44000), ('lumMod', 45000), ('lumOff', 55000))
        if kind == 'line': sr.smooth = False; spPr(e, stroke(col if j == (focus or 0) or focus is None else 'a2', 3 if j == (focus or 0) else 1.75, 100 if j == (focus or 0) or focus is None else 70)); sr.marker.style = MS.NONE
        elif kind in ('area', 'stackarea') and sr.name not in lines: spPr(e, grad([(0, col, 46 if D else 40), (55, col, 17), (100, col, 2)], 90) if kind == 'area' else solid(col, 78))
        elif kind == 'radar': spPr(e, solid(col, 34), stroke(col, 2.25))
        elif kind in ('scatter', 'bubble'):
            if kind == 'scatter': spPr(e, '<a:ln w="0"><a:noFill/></a:ln>'); sr.marker.style = MS.CIRCLE; sr.marker.size = 11; mp = sr.marker._element.find(f'{{{CN}}}marker') if hasattr(sr.marker._element, 'find') else None; spPr(sr.marker._element.get_or_add_marker(), solid(col, 88), stroke('FFFFFF', .75, 75))
            else: spPr(e, solid(col, 62), stroke('FFFFFF', 1, 78))
        elif kind != 'doughnut' and sr.name not in lines:
            base = col if len(bars) > 1 else ('a2' if focus is not None else 'a1'); f = lambda q, a0=100, a1=58: grad([(0, q, a0), (100, q, a1)], 90 if kind != 'bar' else 180)
            f = lambda q, *_: grad([(0, (q, ('lumMod', 90000), ('lumOff', 17000)), 100), (24, (q, ('lumMod', 100000), ('lumOff', 4000)), 100), (62, q, 100), (100, (q, ('lumMod', 74000)), 100)], 0 if kind != 'bar' else 90)
            spPr(e, f(base), ln('FFFFFF', 55, .5), '<a:effectLst>' + shadow(s.T['shadow'], 40, .07, .03) + '</a:effectLst>')
            if len(bars) == 1 and focus is not None:
                for i in (focus if isinstance(focus, (list, tuple)) else [focus]): spPr(e.get_or_add_dPt_for_point(i), f('a3', 100, 90))
        elif kind == 'doughnut':
            for i in range(len(cats)): q_ = SER[i % 5] if focus is None or i != focus else 'a3'; spPr(e.get_or_add_dPt_for_point(i), grad([(0, (q_, ('lumMod', 92000), ('lumOff', 16000)), 100), (55, q_, 100), (100, (q_, ('lumMod', 76000)), 100)], 60), stroke('deep' if D else 'FFFFFF', 1.75), '<a:effectLst>' + shadow(s.T['shadow'], 40, .10, .04) + '</a:effectLst>')
    pa = cs.find(f'{{{CN}}}chart/{{{CN}}}plotArea')
    if kind == 'radar':                                      # the web fills the place it has
        for e in pa.findall(f'{{{CN}}}layout'): pa.remove(e)
        pa.insert(0, parse_xml(f'<c:layout xmlns:c="{CN}"><c:manualLayout><c:layoutTarget val="inner"/><c:xMode val="edge"/><c:yMode val="edge"/><c:x val=".12"/><c:y val=".15"/><c:w val=".76"/><c:h val=".74"/></c:manualLayout></c:layout>'))
    if lines:
        host = pl._element; L = parse_xml(f'<c:lineChart xmlns:c="{CN}"><c:grouping val="standard"/><c:varyColors val="0"/></c:lineChart>'); k = 0
        for e in list(host.findall(f'{{{CN}}}ser')):
            nm = e.find(f'.//{{{CN}}}tx//{{{CN}}}v').text
            if nm in lines:
                host.remove(e); [e.remove(q) for t in ('invertIfNegative', 'dLbls') for q in e.findall(f'{{{CN}}}{t}')]; o = e.find(f'{{{CN}}}spPr'); o is not None and e.remove(o); st = lines[nm]
                sp = parse_xml(f'<c:spPr xmlns:c="{CN}" xmlns:a="{AN}">{stroke(*st)}</c:spPr>'); e.find(f'{{{CN}}}tx').addnext(sp); sp.addnext(parse_xml(f'<c:marker xmlns:c="{CN}"><c:symbol val="none"/></c:marker>')); e.append(parse_xml(f'<c:smooth xmlns:c="{CN}" val="0"/>')); L.append(e)
        L.append(parse_xml(f'<c:marker xmlns:c="{CN}" val="1"/>')); [L.append(parse_xml(f'<c:axId xmlns:c="{CN}" val="{a.get("val")}"/>')) for a in host.findall(f'{{{CN}}}axId')]; host.addnext(L)
    if labels and kind not in ('scatter', 'bubble'):
        pl.has_data_labels = True; q = pl.data_labels; q.number_format = fmt; q.number_format_is_linked = False; q.show_value = True; q.font.size = Pt(sz + .5); q.font.bold = True
        if kind == 'column': q.position = DP.OUTSIDE_END
    if kind not in ('doughnut', 'radar'):
        va, ca = c.value_axis, c.category_axis; ca.major_tick_mark = va.major_tick_mark = TM.NONE; ca.format.line.width = Emu(9525); u = ca.format.line._ln; [u.remove(e) for e in list(u)]; u.append(X_(solid('ink', 42))); va.format.line.fill.background(); va.tick_labels.number_format = fmt; va.tick_labels.number_format_is_linked = False
        if lo is not None: va.minimum_scale = lo
        if hi is not None: va.maximum_scale = hi
        if unit: va.major_unit = unit
        va.has_major_gridlines = axis and not (labels and kind in ('column', 'bar')); va.visible = va.has_major_gridlines; ca.visible = axis; ca.has_major_gridlines = False
        if kind == 'bar': ca.reverse_order = True
        if va.has_major_gridlines: va.major_gridlines.format.line.width = Emu(6350); u = va.major_gridlines.format.line._ln; [u.remove(e) for e in list(u)]; u.append(X_(solid('ink', 13))); u.append(X_('<a:prstDash val="sysDash"/>'))
    if kind == 'radar': va = c.value_axis; va.visible = False; va.major_gridlines.format.line.width = Emu(6350); u = va.major_gridlines.format.line._ln; [u.remove(e) for e in list(u)]; u.append(X_(solid('ink', 26)))
    return gf
def path(s, n, pts, fill=NOFILL, line=NOLINE, eff='', closed=True):
    """A free shape from page coordinates. Each point is (x, y) or a curve (x1, y1, x2, y2, x, y)."""
    xs = [q for p in pts for q in p[0::2]]; ys = [q for p in pts for q in p[1::2]]; x0, y0, w, h = min(xs), min(ys), max(max(xs) - min(xs), .001), max(max(ys) - min(ys), .001); f = lambda x, y: f'<a:pt x="{int((x - x0) * 10000)}" y="{int((y - y0) * 10000)}"/>'
    d = f'<a:moveTo>{f(*pts[0])}</a:moveTo>' + ''.join(f'<a:lnTo>{f(*p)}</a:lnTo>' if len(p) == 2 else '<a:cubicBezTo>' + f(*p[:2]) + f(*p[2:4]) + f(*p[4:]) + '</a:cubicBezTo>' for p in pts[1:]) + ('<a:close/>' if closed else '')
    s.sp(n, x0, y0, w, h, (f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{int(w * 10000)}" h="{int(h * 10000)}"' + str("" if closed else " fill=\"none\"") + f'>{d}</a:path></a:pathLst></a:custGeom>'), fill, line, eff)




def hair(s, n, segs, c='a2', a=40, w=.4):
    """Many hair lines as one shape. Each line is a list of points; a point may be a curve (x1, y1, x2, y2, x, y)."""
    xs = [q for g in segs for p in g for q in p[0::2]]; ys = [q for g in segs for p in g for q in p[1::2]]; x0, y0, W, H = min(xs), min(ys), max(max(xs) - min(xs), .001), max(max(ys) - min(ys), .001); f = lambda x, y: f'<a:pt x="{int((x - x0) * 10000)}" y="{int((y - y0) * 10000)}"/>'
    d = ''.join(f'<a:moveTo>{f(*g[0])}</a:moveTo>' + ''.join(f'<a:lnTo>{f(*p)}</a:lnTo>' if len(p) == 2 else '<a:cubicBezTo>' + f(*p[:2]) + f(*p[2:4]) + f(*p[4:]) + '</a:cubicBezTo>' for p in g[1:]) for g in segs)
    s.sp(n, x0, y0, W, H, f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{int(W * 10000)}" h="{int(H * 10000)}" fill="none">{d}</a:path></a:pathLst></a:custGeom>', NOFILL, f'<a:ln w="{int(w * 12700)}" cap="rnd">{solid(c, a)}<a:round/></a:ln>')
def lens(s, n, x, y, d, ic, on=False, c='a1'):
    """An icon behind a small lens: clear glass on navy, navy glass on white."""
    if on: s.sp(n + ' lens', x, y, d, d, prst('ellipse'), grad([(0, 'FFFFFF', 40), (50, 'FFFFFF', 14), (100, 'FFFFFF', 24)], 60), ln('FFFFFF', 88, .8), shadow('000000', 40, .07, .03)); s.sp(n + ' lens ring', x + d * .09, y + d * .09, d * .82, d * .82, prst('ellipse'), NOFILL, ln('FFFFFF', 38, .4))
    else:
        s.sp(n + ' lens halo', x - d * .13, y - d * .13, d * 1.26, d * 1.26, prst('ellipse'), solid('FFFFFF', 62), ln(c, 42, .5), shadow(s.T['shadow'], 26, .10, .04)); s.sp(n + ' lens', x, y, d, d, prst('ellipse'), grad([(0, (c, ('lumMod', 86000), ('lumOff', 20000)) if c == 'a1' else ('a2' if c == 'a1' else c, ('lumMod', 100000), ('lumOff', 9000)), 100), (52, c, 100), (100, (c, ('lumMod', 76000)), 100)], 62), ln('FFFFFF', 90, .7), shadow(s.T['shadow'], 48, .07, .03)); s.sp(n + ' lens light', x + d * .14, y + d * .07, d * .72, d * .44, prst('ellipse'), grad([(0, 'FFFFFF', 46), (100, 'FFFFFF', 0)], 90))
    z = d * .56; s.icon(n + ' icon', x + (d - z) / 2, y + (d - z) / 2, z, ic, 'FFFFFF')
def scale(x, y, w, n, lo=.03, hi=.06, each=5, up=True): """A fine ruler: n steps, every fifth one longer."""; k = -1 if up else 1; return [[(x + w * i / n, y), (x + w * i / n, y + k * (hi if i % each == 0 else lo))] for i in range(n + 1)]
def fine(s, n, x, y, w, h, r):
    """What the eye finds on a second look: an inner hair line, a slant of light, corner marks and a short ruler."""
    if w > 1.6 and h > 1.1:
        G = squircle(r, min(w, h)); s.sp(n + ' caught colour', x, y, w, h, G, radial([(0, 'a2', 22), (55, 'a2', 0), (100, 'a2', 0)], 92, 100)); s.sp(n + ' top light', x, y, w, h, G, radial([(0, 'FFFFFF', 80), (55, 'FFFFFF', 0), (100, 'FFFFFF', 0)], 16, 0))
        s.sp(n + ' lit foot', x + r, y + h - .022, w - 2 * r, .016, prst('rect'), grad([(0, 'FFFFFF', 0), (50, 'FFFFFF', 96), (100, 'FFFFFF', 0)], 0)); s.sp(n + ' lit top', x + r, y + .008, w * .62, .016, prst('rect'), grad([(0, 'FFFFFF', 0), (30, 'FFFFFF', 100), (100, 'FFFFFF', 0)], 0))
    if w > 1.6 and h > 1.1:
        rb = .075; s.sp(n + ' bent light', x + .006, y + .006, w - .012, h - .012, squircle(r, min(w, h), rb), grad([(0, 'FFFFFF', 92), (30, 'FFFFFF', 34), (62, 'a2', 9), (100, 'a2', 30)], 58))
    q = .078; g = squircle(max(.04, r - q), min(w, h) - 2 * q, .0045); s.sp(n + ' inner line', x + q, y + q, w - 2 * q, h - 2 * q, g, grad([(0, 'FFFFFF', 100), (100, 'a2', 38)], 58))
    if w < 2.2 or h < 1.6: return
    b = min(w * .30, h * .9); t = min(h * .72, 3.4); path(s, n + ' slant of light', [(x + w * .10, y + .02), (x + w * .10 + b, y + .02), (x + w * .10 + b - t * .42, y + t), (x + w * .10 - t * .16, y + t)] if x + w * .10 - t * .42 > x + .03 else [(x + r, y + .02), (x + r + b, y + .02), (x + r + b * .45, y + t), (x + .02, y + t), (x + .02, y + r)], grad([(0, 'FFFFFF', 46), (100, 'FFFFFF', 0)], 90))


def pale_(s):
    """How much colour a pale foot keeps: blues need more of it than greens to look clean."""
    r, g, b = (int(s.T['scheme']['accent2'][i:i + 2], 16) for i in (0, 2, 4)); return 125000 if b > g + 25 and b > r + 25 and g > r - 10 else 54000
def band(s, n, x, y, w, h, r, top=False, c=None):
    """A navy part of a glass sheet: its foot, or its heading when top is set. It fills the sheet from edge to edge, so it never looks like a button."""
    k = r * .55; f = skin(s, 'task')[0] if not c else grad([(0, ('a2', ('satMod', (sm := pale_(s))), ('lumMod', 18000), ('lumOff', 80000)), 90), (100, ('a2', ('satMod', sm), ('lumMod', 32000), ('lumOff', 65000)), 94)], 90) if c == 'pale' else grad([(0, (c, ('lumMod', 84000), ('lumOff', 3000)), 100), (50, (c, ('lumMod', 82000)), 100), (100, (c, ('lumMod', 60000)), 100)], 66); q = min(r, h * .8); e = .012; X1, X2 = x + e, x + w - e
    if top: Y0, Y1 = y + e, y + h; P = [(X1, Y1), (X1, Y0 + q), (X1, Y0 + q * .3, X1 + q * .3, Y0, X1 + q, Y0), (X2 - q, Y0), (X2 - q * .3, Y0, X2, Y0 + q * .3, X2, Y0 + q), (X2, Y1)]
    else: Y0, Y1 = y, y + h - e; P = [(X1, Y0), (X2, Y0), (X2, Y1 - q), (X2, Y1 - q * .3, X2 - q * .3, Y1, X2 - q, Y1), (X1 + q, Y1), (X1 + q * .3, Y1, X1, Y1 - q * .3, X1, Y1 - q)]
    path(s, n, P, f, NOLINE, shadow(s.T['shadow'], 34, .10, .03) if top else ''); path(s, n + ' light', P, grad([(0, 'FFFFFF', 13), (55, 'FFFFFF', 0), (100, 'FFFFFF', 5)], 90))
    hair(s, n + ' lit edge', [[(X1, Y0 if not top else Y1 - .004), (X2, Y0 if not top else Y1 - .004)]], 'FFFFFF', 70, .7); hair(s, n + ' inner line', [[(X1 + .10, (Y0 + .045) if not top else (Y1 - .05)), (X2 - .10, (Y0 + .045) if not top else (Y1 - .05))]], 'FFFFFF', 24, .4)


def place(nodes, edges, down=False):
    """Layers by longest path, then order inside each layer so lines cross as little as possible."""
    ids = [n['id'] for n in nodes]; out = {i: [] for i in ids}; [out[a].append(b) for a, b, *_ in edges]; state, back = {}, set()
    def dfs(i):
        state[i] = 1
        for j in out[i]:
            if state.get(j) == 1: back.add((i, j))
            elif j not in state: dfs(j)
        state[i] = 2
    [dfs(i) for i in ids if i not in state]; lay = {i: 0 for i in ids}
    for _ in ids:
        for a, b, *_ in edges:
            if (a, b) not in back and lay[b] < lay[a] + 1: lay[b] = lay[a] + 1
    for n in nodes:
        if 'layer' in n: lay[n['id']] = n['layer']
    L = [[i for i in ids if lay[i] == k] for k in range(max(lay.values()) + 1)]; nb = {i: [b if a == i else a for a, b, *_ in edges if i in (a, b)] for i in ids}
    for t in range(8):
        for k in (range(1, len(L)) if t % 2 == 0 else range(len(L) - 2, -1, -1)):
            r = L[k - 1] if t % 2 == 0 else L[k + 1]; pos = {q: (p + .5) / len(r) for p, q in enumerate(r)}; L[k].sort(key=lambda i: (lambda v: sum(v) / len(v) if v else .5)([pos[q] for q in nb[i] if q in pos]))
    return L, lay, back


# ------------------------------------------------------------------ cards: a step with its facts
GLASS = grad([(0, ('deep', ('lumMod', 78000), ('lumOff', 23000), ('satMod', 64000)), 100), (100, ('deep', ('lumMod', 92000), ('lumOff', 7000), ('satMod', 76000)), 100)], 90)
ACC = dict(task='a1', primary='a1', start='a1', hot='a3', end='mute', decision='a5', ghost='a4')
def skin(s, kind):
    """Fill, edge and accent for one kind of part. On white and on white glass the parts are navy glass; the one highlight is copper, a good end is green."""
    A = ACC[kind]
    if kind == 'ghost' and not s.T['dark']: return grad([(0, 'FFFFFF', 100), (100, ('a2', ('satMod', 44000), ('lumMod', 14000), ('lumOff', 84000)), 100)], 90), 'a2', 'ink'
    if s.T['dark']: return GLASS, {'hot': 'a3'}.get(kind, 'ink'), 'ink'
    if kind == 'hot': return grad([(0, ('a3', ('lumMod', 92000)), 100), (55, ('a3', ('lumMod', 90000)), 100), (100, ('a3', ('lumMod', 88000)), 100)], 78), 'a3', 'ink'
    if s.T.get('parts') != 'deep': return grad([(0, ('a1', ('lumMod', 86000), ('lumOff', 17000)), 100), (46, 'a1', 100), (100, ('a1', ('lumMod', 66000)), 100)], 66), 'a1', 'ink'
    return grad([(0, ('a2', ('lumMod', 88000)), 100), (42, ('a1', ('lumMod', 100000), ('lumOff', 3000)), 100), (100, ('a1', ('lumMod', 80000)), 100)], 68), 'a1', 'ink'
def clear(s, kind):
    """On white pages a part is clear white glass with a fine dark border. Only the main part is deep glass, and the one highlight is orange."""
    return not s.T['dark'] and kind not in ('primary', 'hot') + (('ghost',) if s.T.get('parts') == 'deep' else ()) and s.T.get('parts') != 'deep'
RIM = {'decision': 'a5', 'end': 'mute', 'ghost': 'a4'}
def glass(s, n, x, y, w, h, r, c='a1', pill=False, dia=False):
    """One clear piece of glass: deep soft shadow, the tinted light that falls through it, a visible thickness, a frosted face, light bending along the inside of the edge, a dark border and a bright line inside it."""
    m = min(w, h); S = s.T['shadow']; k = min(1, h / .9); z = min(.040, h * .05); g = prst('diamond') if dia else squircle(m * .5 if pill else r, m, None, pill); q = lambda d, ring=None: squircle(max(.02, (m * .5 if pill else r) - d), m - 2 * d, ring, pill)
    s.sp(n + ' far shadow', x + .05, y + .07, w - .10, h - .06, g, solid('FFFFFF', 60), eff=shadow(S, 58, .46 * k, .25 * k)); s.sp(n + ' light through', *((x + .05, y + z * 1.6, w - .10, h) if dia or pill else (x + .06, y + h * .45, w - .12, h * .55 + z)), g if dia or pill else squircle(min(r, h * .2), min(w - .12, h * .55 + z)), solid(('a2', ('satMod', 44000), ('lumMod', 60000), ('lumOff', 38000)), 60), eff=shadow(('a2', ('satMod', 60000)), 34, .16 * k, .07 * k))
    s.sp(n + ' thickness', x, y + z, w, h, g, grad([(0, ('a2', ('satMod', 44000), ('lumMod', 40000), ('lumOff', 56000)), 100), (100, (c, ('satMod', 52000), ('lumMod', 72000), ('lumOff', 22000)), 100)], 90), eff=shadow(S, 48, .07, .03))
    s.sp(n + ' base', x, y, w, h, g, grad([(0, 'FFFFFF', 100), (46, 'FBFCFF', 100), (100, ('a2', ('satMod', 44000), ('lumMod', 17000), ('lumOff', 81000)), 100)], 62)); i = s.id
    if dia: s.sp(n + ' border', x, y, w, h, g, NOFILL, ln(c, 88, 1.1)); return i
    X4 = lambda d: (x + d, y + d, w - 2 * d, h - 2 * d); s.sp(n + ' caught colour', *X4(.01), q(.01), radial([(0, ('a2', ('satMod', 72000)), 21), (52, ('a2', ('satMod', 72000)), 5), (100, 'a2', 0)], 96, 100)); s.sp(n + ' bent light', *X4(.013), q(.013, min(.052, m * .07)), grad([(0, 'FFFFFF', 100), (28, 'a2', 10), (66, ('a2', ('satMod', 72000)), 24), (100, ('a2', ('satMod', 72000)), 50)], 58))
    s.sp(n + ' inner line', *X4(min(.066, m * .085)), q(min(.066, m * .085), .0055), grad([(0, 'FFFFFF', 100), (60, 'FFFFFF', 92), (100, 'FFFFFF', 70)], 58)); s.sp(n + ' border', x, y, w, h, squircle(m * .5 if pill else r, m, .0115, pill), grad([(0, c, 62), (100, c, 96)], 70)); s.sp(n + ' lit top', x + r, y + .016, (w - 2 * r) * .8, .014, prst('rect'), grad([(0, 'FFFFFF', 0), (30, 'FFFFFF', 100), (100, 'FFFFFF', 0)], 0))
    return i
def body(s, n, x, y, w, h, r, f, c, pill=False, dia=False):
    """One solid piece of glass: a far and a near shadow, its own thickness, the face, light falling on it, a rim, an inner hair line and a lit foot."""
    m = min(w, h); g = prst('diamond') if dia else squircle(m * .5 if pill else r, m, None, pill); z = min(.045, h * .06); S = s.T['shadow']; k = min(1, h / .9)
    s.sp(n + ' far shadow', x + .05, y + .07, w - .10, h - .06, g, solid((c, ('lumMod', 60000)), 34), eff=shadow(S, 60, .42 * k, .24 * k)); s.sp(n + ' thickness', x, y + z, w, h, g, grad([(0, (c, ('lumMod', 62000)), 100), (100, (c, ('lumMod', 46000)), 100)], 90), eff=shadow(S, 46, .07, .028))
    s.sp(n + ' base', x, y, w, h, g, f); i = s.id
    if not dia:
        q = lambda d: squircle(max(.02, (m * .5 if pill else r) - d), m - 2 * d, None, pill); G = q(.012); X4 = (x + .012, y + .012, w - .024, h - .024); s.sp(n + ' glow', *X4, G, radial([(0, 'FFFFFF', 30 if c != 'a3' else 5), (60, 'FFFFFF', 0), (100, 'FFFFFF', 0)], 12, 0)); s.sp(n + ' return light', *X4, G, radial([(0, ('a2', ('lumMod', 100000), ('lumOff', 18000)) if c != 'a3' else ('a3', ('lumMod', 100000), ('lumOff', 4000)), 52 if c != 'a3' else 22), (62, 'a2' if c != 'a3' else 'a3', 0), (100, 'a2' if c != 'a3' else 'a3', 0)], 88, 100)); s.sp(n + ' bevel', *X4, squircle(max(.02, (m * .5 if pill else r) - .012), m - .024, .030, pill), grad([(0, 'FFFFFF', 46), (34, 'FFFFFF', 8), (70, '081030', 14), (100, '081030', 34)], 62))
        s.sp(n + ' rim', x, y, w, h, squircle(m * .5 if pill else r, m, .0095, pill), grad([(0, 'FFFFFF', 88), (28, 'FFFFFF', 34), (70, 'FFFFFF', 16), (100, 'FFFFFF', 46)], 66))
        if h > .42 and w > .7: s.sp(n + ' inner line', x + .034, y + .034, w - .068, h - .068, squircle(max(.02, (m * .5 if pill else r) - .034), m - .068, .0042, pill), solid('FFFFFF', 26))
    else: s.sp(n + ' light', x, y, w, h, g, grad([(0, 'FFFFFF', 24), (50, 'FFFFFF', 0)], 90), ln('FFFFFF', 60, .8))
    return i
def card(s, n, x, y, w, h, *a, **k):
    kind = k.get('kind', a[0] if a else 'task'); s._skin = skin(s, kind)
    s._clear = clear(s, kind)
    if s.T['dark'] or kind == 'ghost' or s._clear: return card_(s, n, x, y, w, h, *a, **k)
    with ondark(): return card_(s, n, x, y, w, h, *a, **k)
def card_(s, n, x, y, w, h, kind='task', sub='', icon=None, no=None, meta='', foot_=None, split=None, sz=13, r=.10, sizes=None):
    """A fine dark card: far and near shadow, tinted body, light from above, bright edge, short accent, then the facts in fixed rows."""
    D = s.T['dark']; f, A, tx = s._skin; m = min(w, h); g = squircle(r, m); c = '000000' if D else s.T['shadow']; small = h < .98 and not (foot_ or split); P_ = .13; sf = 'ink' if kind == 'hot' else 'soft'; hc = 'ink'
    with s.group(n, x, y, w, h):
        s.bare = bool(foot_ or split) and h < 1.28
        if s._clear: i = glass(s, n, x, y, w, h, min(r, m * .3), RIM.get(kind, 'a1')); s.bare = 0
        elif not D and kind != 'ghost': i = body(s, n, x, y, w, h, min(r, m * .3), f, A); s.bare = 0
        else:
            s.sp(n + ' far shadow', x + .03, y + .04, w - .06, h - .04, g, solid(c, 40 if D else 8), eff=shadow(c, 62 if D else 22, .30, .13)); s.sp(n + ' base', x, y, w, h, g, f, eff=shadow(c, 60 if D else 18, .07, .025)); i = s.id
            s.sp(n + ' light', x, y, w, h if D else h * .5, squircle(r, m if D else min(w, h * .5)), grad([(0, 'FFFFFF' if D else A, 11 if D else 10), (100, 'FFFFFF' if D else A, 0)], 90)); s.sp(n + ' edge', x, y, w, h, squircle(r, m, .0085), grad([(0, 'FFFFFF', 95), (30, 'FFFFFF', 58), (100, 'FFFFFF', 34)], 90) if D else grad([(0, A, 95), (45, A, 48), (100, A, 26)], 90)); (not D or kind == 'hot') and s.sp(n + ' accent', x + P_, y - .006, w - 2 * P_ if D else .34, .032, prst('roundRect', ('adj', 50000)), solid(A))
        if small:
            no and s.text(n + ' step', x + P_ + (.30 if icon else 0), y + .075 + .05 * bool(icon), .4, .18, [para(run(f'{no:02d}' if isinstance(no, int) else no, 9.8, sf))], 'ctr', wrap=False); meta and s.text(n + ' time', x + w - 1.1 - P_, y + .075 + .05 * bool(icon), 1.1, .18, [para(run(meta, 9.8, tx, True), 'r')], 'ctr', wrap=False); ty = y + .25; th = h - .30
            if icon and (s._clear or kind in ('hot', 'primary')) and not D: lens(s, n, x + .10, y + .085, .24 if s._clear else .27, icon, not s._clear, RIM.get(kind, 'a1')); ty, th = y + .37, h - .45
        else:
            q = .20; cor = bool(foot_ or split) and h < 1.28 and (w >= 1.72 or h < 1.08 and not getattr(s, 'stacked', False)); on = not D and (kind != 'ghost' or s._clear); z = .36 if cor else .32; tl = 0
            if icon and on: tl = z + .10 if cor else 0; (lens(s, n, x + P_ + .035, (y + .115 if cor else y + .10) + .035, z * .82, icon, False, RIM.get(kind, 'a1')) if s._clear else lens(s, n, x + P_ - .01, y + .115 if cor else y + .10, z, icon, True))
            elif icon: s.icon(n + ' icon', x + w - P_ - q if cor else x + P_, y + h - .285 if cor else y + .125, q, icon, 'ink' if not D and kind != 'ghost' else A)
            no and s.text(n + ' step', x + w - .5 - P_, y + .125, .5, .20, [para(run(f'{no:02d}' if isinstance(no, int) else no, 10, sf), 'r')], 'ctr', wrap=False); meta and s.text(n + ' time', x + w - 1.2 - P_, y + .125, 1.2, .20, [para(run(meta, 10.3, tx, True), 'r')], 'ctr', wrap=False); ty = y + (.09 if cor else .44 if icon and on else .38); th = h - (.09 if cor else .44 if icon and on else .38) - (.36 if foot_ or split else .12)
        tl = 0 if small else tl; nr = .30 if no and not small and cor else 0; a_, b_, sub = (*sizes, sub) if sizes else settle(n, sub, sz, w - P_ - (.14 if s._clear else .10) - tl - nr, th, 2.3); s.text(n + ' text', x + P_ + tl, ty, w - P_ - .08 - tl - nr, th, [para(run(n, a_, tx, True), line=92, after=1)] + ([para(run(sub, b_, sf), line=94)] if sub else []), 'ctr' if small else 't' if foot_ or split else 'b')
        if foot_ or split:
            fy = y + h - .335; rule(s, n + ' line', x + P_, fy, x + w - P_, fy, 26, c=tx)
            if split:
                hw = (w - 2 * P_) / 2; rule(s, n + ' divide', x + w / 2, fy + .06, x + w / 2, y + h - .06, 26, c=tx)
                for j, (a, b) in enumerate(split): s.text(f'{n} {a}', x + P_ + j * (hw + .06), fy, hw - .06, .29, [para([run(a + ' ', 10, sf), run(b, 11.7, tx, True)])], 'ctr', wrap=False)
            else: s.text(n + ' figure', x + P_, fy, w - 2 * P_, .29, [para([run(foot_[1] + '  ' if foot_[1] else '', 11.5, sf), run(foot_[0], 12.5, tx, True)])], 'ctr', wrap=False)
    return (i, x, y, w, h)
def slab(s, n, x, y, w, h, c='a1', r=.05, k=1.0, al=100):
    """One glass bar for a chart, a plan or a scale: thickness, a lit face, light along the top or the left side, a dark foot and a rim."""
    m = min(w, h); S = s.T['shadow']; wide = w >= h; up = lambda q, a, b: (q, ('lumMod', a), ('lumOff', b)); face = grad([(0, up(c, 92000, 15000), al), (46, c, al), (100, up(c, 76000, 0), al)], 90 if wide else 62)
    if m < .055: s.sp(n, x, y, w, h, squircle(min(.012, m * .3), m), face, eff=shadow(S, 34 * k, .05, .022)); return s.id
    r = min(r, m * .26); own = s.tree is s.root; own and s.group(n, x, y, w, h); g = squircle(r, m); z = min(.034, m * .11)
    if m > .15: s.sp(n + ' far shadow', x + .03, y + .05, max(.03, w - .06), h, g, solid(up(c, 60000, 0), 30), eff=shadow(S, 46 * k, min(.24, m * .7), min(.12, m * .34))); s.sp(n + ' thickness', x, y + z, w, h, g, solid(up(c, 52000, 0)), eff=shadow(S, 42 * k, .06, .025))
    s.sp(n, x, y, w, h, g, face, eff='' if m > .15 else shadow(S, 38 * k, .07, .03)); i = s.id
    if m > .10:
        d = min(.012, m * .05)
        if wide: s.sp(n + ' light', x + d, y + d, w - 2 * d, h - 2 * d, squircle(max(.01, r - d), m - 2 * d), grad([(0, 'FFFFFF', 42), (16, 'FFFFFF', 22), (50, 'FFFFFF', 4), (68, 'FFFFFF', 0), (100, '081030', 16)], 90))
        else: s.sp(n + ' light', x + d, y + d, w - 2 * d, h - 2 * d, squircle(max(.01, r - d), m - 2 * d), grad([(0, 'FFFFFF', 34), (22, 'FFFFFF', 10), (55, 'FFFFFF', 0), (100, '081030', 22)], 0))
        s.sp(n + ' rim', x, y, w, h, squircle(r, m, min(.010, m * .05)), grad([(0, 'FFFFFF', 86), (30, 'FFFFFF', 30), (72, 'FFFFFF', 12), (100, 'FFFFFF', 44)], 66))
    if own: s.tree = s.root
    return i
def groove(s, n, x, y, w, h, r=.05):
    """The empty track a bar runs in: cut into the glass, dark at the top and lit at the foot."""
    m = min(w, h); g = squircle(min(r, m * .3), m); s.sp(n, x, y, w, h, g, grad([(0, 'ink', 20), (30, 'ink', 9), (100, 'ink', 5)], 90), ln('FFFFFF', 80, .75))
def chip(s, n, x, y, w, h, ps):
    """A small white glass label that sits on top of the parts, for words where the gap is narrower than they are."""
    s.sp(n, x, y, w, h, squircle(h * .5, h, None, True), grad([(0, 'FFFFFF', 100), (100, 'EAF1FC', 98)], 90), ln('FFFFFF', 100, .75), shadow(s.T['shadow'], 46, .09, .035), ps, 'ctr', wrap=False)
def strip(s, n, x, y, w, title, parts, total=None, unit=''):
    """One thin bar, to scale, with its words under each part."""
    T = total or sum(p[1] for p in parts); s.text(n + ' title', x, y, w, .24, [para(run(title, 12, 'ink', True))], 'ctr'); q = x; yb = y + .33
    for j in range(41): rule(s, f'{n} tick {j}', x + w * j / 40, yb - (.055 if j % 10 else .085), x + w * j / 40, yb - .02, 40)
    for a, v, c, note_ in parts:
        ww = w * v / T; slab(s, f'{a} part', q + .012, yb, ww - .024, .15, c); s.text(f'{a} words', q + .012, yb + .17, max(ww, 1.2) + .3, .42, [para([run(f'{v:,}{unit}', 14, 'hi' if c == 'a3' else 'ink', True), run('  ' + a, 12, 'ink')], line=94), para(run(note_, 10, 'soft'))], 't', wrap=False); q += ww
