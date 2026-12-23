"""Drawings for an upright page. A Word file stays upright, so a drawing made for a wide slide is laid out again:
flows run down the page, side by side becomes one above the other, and the words keep their printed size.

Each function draws page data `d` on a sheet W wide, in inches at real size. Sides of a part: 0 top, 1 left, 2 bottom, 3 right."""
import math, os, re
import deck, combo
from kit import *
from content import dec, plain, show
from extra import FILL, route, tone_
from journey import phone, tall as line_

X, Y, W, TALL = .62, 1.60, 6.67, 7.60        # left edge, top, width of the drawing and the most height one page gives
R = X + W
TURN = {0: 1, 1: 0, 2: 3, 3: 2}              # a side after the drawing is turned: right becomes bottom, bottom becomes right


# ------------------------------------------------------------------ small helpers
def sheet(s, n, x, y, w, h, **k):
    with s.group(n, x, y, w, h): pane(s, n, x, y, w, h, **k)
    s.tree = s.root
def high(t, z, w, b=False, line=1.0): return rows(plain(str(t)), z, b, w) * step(z) * .0172 * line
def say(s, n, x, y, w, h, *lines, al='l', at='ctr', wrap=True):
    """Lines of words: (text, size, colour, bold)."""
    s.text(n, x, y, w, h, [para(run(q[0], q[1], q[2] if len(q) > 2 else 'ink', len(q) > 3 and q[3]), al, line=94) for q in lines if q[0] not in ('', None)], at, wrap=wrap)
def swing(s, n, a, b, out, c='ink', al=85, w=1.15, dash='dash'):
    """A return line that leaves and arrives on the right. A real connector, so it follows both parts."""
    x1, y1, x2, y2 = a[1] + a[3], a[2] + a[4] / 2, b[1] + b[3], b[2] + b[4] / 2; cx = max(abs(x2 - x1), 1 / 72); left = x2 < x1; adj = (out - x1) / cx * (-1 if left else 1)
    s.add(f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{s.nid()}" name="{X_ml(n)}"/><p:cNvCxnSpPr><a:stCxn id="{a[0]}" idx="3"/><a:endCxn id="{b[0]}" idx="3"/></p:cNvCxnSpPr><p:nvPr/></p:nvCxnSpPr><p:spPr><a:xfrm{" flipH=" + chr(34) + "1" + chr(34) if left else ""}{" flipV=" + chr(34) + "1" + chr(34) if y2 < y1 else ""}><a:off x="{E(min(x1, x2))}" y="{E(min(y1, y2))}"/><a:ext cx="{E(cx)}" cy="{E(abs(y2 - y1))}"/></a:xfrm>{prst("bentConnector3", ("adj1", adj * 100000))}<a:ln w="{int(w * 12700)}">{solid(c, al)}<a:prstDash val="{dash}"/><a:round/><a:tailEnd type="triangle" w="med" len="med"/></a:ln></p:spPr></p:cxnSp>')
X_ml = lambda t: str(t).replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')
def pale(s, n, x, y, w, h):
    """The bar for what was before: the same colour, clearly lighter."""
    s.sp(n, x, y, w, h, squircle(min(.05, h * .26, w * .26), min(w, h)), grad([(0, ('a2', ('lumMod', 30000), ('lumOff', 70000)), 100), (100, ('a2', ('lumMod', 48000), ('lumOff', 50000)), 100)], 90), ln('a2', 75, .75), shadow(s.T['shadow'], 26, .06, .025)); return s.id
def five(s, n, x, y, v, hot, d=.12, g=.17):
    """How it feels, as five dots."""
    for q in range(5): dot(s, f'{n} {q + 1}', x + d / 2 + q * g, y, d, (HI if hot else 'mute' if v >= 4 else 'a1') if q < v else ('ink', ('lumMod', 20000), ('lumOff', 72000)), False)
def way(a, b, side, bend=50):
    """The corners a line takes between two parts."""
    at = lambda q, k: {0: (q[1] + q[3] / 2, q[2]), 1: (q[1], q[2] + q[4] / 2), 2: (q[1] + q[3] / 2, q[2] + q[4]), 3: (q[1] + q[3], q[2] + q[4] / 2)}[k]; (x1, y1), (x2, y2) = at(a, side[0]), at(b, side[1]); u, v = side[0] in (0, 2), side[1] in (0, 2)
    return [(x1, y1), (x1, y2) if u else (x2, y1), (x2, y2)] if u != v else [(x1, y1), (x1, y1 + (y2 - y1) * bend / 100), (x2, y1 + (y2 - y1) * bend / 100), (x2, y2)] if u else [(x1, y1), (x1 + (x2 - x1) * bend / 100, y1), (x1 + (x2 - x1) * bend / 100, y2), (x2, y2)]
def meets(P, box, e=.03):
    """Does the way run through the box (x, y, w, h)?"""
    x, y, w, h = box; return any(min(a[0], b[0]) < x + w - e and max(a[0], b[0]) > x + e and min(a[1], b[1]) < y + h - e and max(a[1], b[1]) > y + e for a, b in zip(P, P[1:]))
def over(s, n, a, b, t):
    """A label above the gap between two parts that stand side by side, where the gap is too narrow for it."""
    lo, hi = sorted((a, b), key=lambda v: v[1]); w = tw(t, 9.5, True) + .20; m = min((lo[1] + lo[3] + hi[1]) / 2, R - w / 2 - .03); near = w < hi[1] - lo[1] - lo[3] - .06 and abs(a[2] + a[4] / 2 - b[2] - b[4] / 2) < .05; chip(s, n, max(X + .03, m - w / 2), a[2] + a[4] / 2 - .27 if near else min(a[2], b[2]) - .255, w, .21, [para(run(t, 9.5, 'ink', True), 'ctr', line=92)])
def cross(l, box, e=.02):
    """Does the straight line l touch the box?"""
    (a, b), (c, d) = l; x, y, w, h = box; return any(x - e < a + (c - a) * i / 40 < x + w + e and y - e < b + (d - b) * i / 40 < y + h + e for i in range(41))
def hold(sub, meta, room):
    """A detail and its figure. When both take two lines, the last word stays with the figure, so no line ends on a bare comma at the edge."""
    if not (sub and meta): return sub or meta
    a, _, b = sub.rpartition(' '); t = f'{sub}, {meta}'; end = f'{b}, {meta}'; return t if tw(t, 9.5) < room or tw(sub + ',', 9.5) < room + .04 or not a or tw(end, 9.5) > room else a + ' ' + end.replace(' ', '\u00a0')
def clear_(v, z, w, h, bold=False):
    """Words on one line end well before the rim of a small box, or they take two lines."""
    m = w - .21 - min(.50, h * .56) - tw(v, z, bold); return m >= (.085 if bold else .11) or m < -.03
def row_size(T):
    """One size for the names and one for the details of all the small boxes of a drawing: the largest at which every word stays, with clear room on all four sides."""
    def ok(n, m, w, h, a, b): r = w - .36 - min(.50, h * .56); k = rows(n, a, True, r); return all(max(tw(q, z, bo) for q in v.split(' ')) < r for v, z, bo in ((n, a, True), (m, b, False)) if v) and k <= 2 and k * a * 1.13 / 72 + (rows(m, b, False, r) * b * 1.15 / 72 if m else 0) <= h - .115
    return next(((a, b) for a, b in ((12, 9.8), (12, 9.5), (11.4, 9.5), (11, 9.5), (10.6, 9.5), (11, 9.2), (10.6, 9.2), (10.6, 9), (10.2, 9), (9.8, 9), (9.5, 9)) if all(ok(*q, a, b) for q in T)), None)
def same_size(Q, w, h):
    """One size for the names and one for the details of the boxes that stand in a row: the largest at which every word stays."""
    T = [(q['text'], q.get('sub', '')) for q in Q]; hi = lambda t, z, b: rows(t, z, b, w - .02) * step(z) * (1.12 if b else 1.14) / 72 if t else 0
    return next(((a, b) for a, b in ((11.2, 9.5), (10.6, 9.5), (10.2, 9.5), (10.2, 9.2), (9.8, 9.2), (9.5, 9)) if all(max(tw(v, a, True) for v in n.split()) < w and hi(n, a, True) + hi(m, b, False) <= h + .01 for n, m in T)), None)
def key_bar(s, n, y, title, parts, unit=''):
    """One bar to scale, with its words in two columns under it."""
    say(s, n + ' title', X + .24, y, W - .5, .24, (title, 11.5, 'ink', True)); T = sum(p[1] for p in parts); q = X + .24; w = W - .48
    for a, v, c, _ in parts: ww = w * v / T; slab(s, f'{a} part', q + .01, y + .29, max(.03, ww - .02), .15, c); q += ww
    for i, (a, v, c, t) in enumerate(parts):
        x, yy = X + .24 + (i % 2) * (w / 2 + .05), y + .56 + (i // 2) * .44; s.sp(f'{a} key', x, yy + .05, .055, .30, prst('rect'), solid(c))
        s.text(f'{a} words', x + .14, yy, w / 2 - .2, .40, [para([run(f'{v:,}{unit}', 12.5, 'hi' if c == 'a3' else 'ink', True), run('  ' + a, 11, 'ink')], line=92)] + ([para(run(t, 9.5, 'soft'), line=92)] if t else []), 'ctr')
    return .62 + .44 * math.ceil(len(parts) / 2)


# ------------------------------------------------------------------ cards, two options, one batch
def cards(s, d):
    """One sheet for each item, across the page: the state and the words on the left, the facts on the right."""
    it = d['items']; st = any(q.get('state') for q in it); y = Y; g = .20; wf = [tw(str(a), 11) + tw(str(b), 12.5, True) + .35 for q in it for a, b in q.get('facts', [])]; wf = min(2.7, max(1.7, max(wf))) if wf else 0
    for j, q in enumerate(it):
        F = q.get('facts', []); fw = wf; tx = X + .92; w = W - .92 - .26 - (fw + .22 if fw else 0); c = q.get('tone', 'info'); col = FILL[c]; nm = q['name']; big_ = q.get('state') or nm; z = fit(big_, 25, w, 16)
        th = high(q['text'], 12.5, w - .04) * 1.06; rt = q.get('route'); h = max(1.30, .22 + z * .0185 + (.30 if st else 0) + .06 + th + (.88 if rt else 0) + .22, .36 * len(F) + .40)
        with s.group(nm, X, y, W, h):
            pane(s, nm, X, y, W, h, .18, lift=.85); lens(s, nm, X + .26, y + .26, .44, q.get('icon') or (dict(good='check-circle', watch='hourglass', info='medal', none='info')[c] if st else guess(nm + ' ' + q['text'], 'info')), c=col if st else 'a1')
            yy = y + .20; s.text(nm + ' state', tx, yy, w, z * .0185, [para(big(big_, z, tone_(s, c) if st else 'ink'))], 'ctr', wrap=False); yy += z * .0185
            if st: say(s, nm + ' name', tx, yy, w, .28, (nm, fit(nm, 14, w, 11, True), 'ink', True), wrap=False); yy += .30
            s.text(nm + ' text', tx, yy + .04, w, th + .06, [rich(q['text'], 12.5, 'soft', line=104)])
            if rt: route(s, nm, rt, tx, y + h - 1.00, min(w - .30, 3.4), col, c == 'watch', q.get('joined', True))
            if F:
                fx = R - .26 - fw; rule(s, nm + ' divider', fx - .16, y + .22, fx - .16, y + h - .22, 26); fh = min(.42, (h - .32) / len(F)); y0 = y + (h - fh * len(F)) / 2
                for i, (a, b) in enumerate(F): yy = y0 + i * fh; i and rule(s, f'{nm} {a} rule', fx, yy, fx + fw, yy, 24); aw = min(1.15, tw(a, 11) + .12); say(s, f'{nm} {a}', fx, yy, aw, fh, (a, 11, 'soft'), wrap=False); say(s, f'{nm} {a} value', fx + aw, yy, fw - aw, fh, (b, fit(b, 12.5, fw - aw - .04, 9.5, True), 'ink', True), al='r', wrap=False)
        y += h + g


def versus(s, d):
    A, B = d['sides']; Q = d['rows']; c0 = 1.62; cw = (W - c0) / 2; Xc = [X + c0, X + c0 + cw]; st = any(q.get('state') for q in (A, B)); hd = 1.36 if st else 1.14; zn = min(fit(q['name'], 21, cw - .44, 13) for q in (A, B)); zt = min(fit(q.get('note', ''), 11, cw - .44, 9) for q in (A, B)); rh = min(.62, (TALL - hd - .2) / len(Q)); H = hd + rh * len(Q) + .10; plain_ = __import__('contextlib').nullcontext; con = lambda j: ondark() if j else plain_()
    with s.group(B['name'] + ' panel', Xc[1], Y, cw, H): pane(s, B['name'] + ' panel', Xc[1], Y, cw, H, .20, lift=.9, ice=True)
    for j, q in enumerate((A, B)):
        with con(j):
            x = Xc[j] + .24; lens(s, q['name'], Xc[j] + cw - .60, Y + .08, .35, q.get('icon') or guess(q['name'] + ' ' + q.get('note', ''), 'info'), bool(j)); s.sp(q['name'] + ' line', x, Y + .235, .52, .04, prst('rect'), solid(FILL[q.get('tone', 'info')]))
            s.text(q['name'], x, Y + .47, cw - .36, .38, [para(big(q['name'], zn))], 'ctr', wrap=False); q.get('note') and say(s, q['name'] + ' note', x, Y + .83, cw - .36, .22, (q['note'], zt, 'soft'), wrap=False); q.get('state') and say(s, q['name'] + ' state', x, Y + 1.05, cw - .36, .22, (q['state'], 11, 'hi', True), wrap=False)
    for i, r in enumerate(Q):
        y = Y + hd + i * rh; rule(s, f'{r[0]} rule', X, y, Xc[1], y, 30); ic = (d.get('icons') or [None] * len(Q))[i] or guess(r[0], 'info'); lens(s, r[0], X + .05, y + rh / 2 - .14, .28, ic); z = most(r[0], 12, c0 - .52, 2, 10, False); say(s, f'{r[0]} label', X + .46, y, c0 - .50, rh, (r[0], z, 'soft'))
        with ondark(): rule(s, f'{r[0]} rule 2', Xc[1] + .24, y, Xc[1] + cw - .24, y, 34)
        for j in (0, 1):
            with con(j): v = str(r[1 + j]); num = len(v) < 9 and any(q.isdigit() for q in v); hot = j == 1 and i in d.get('hot', []); s.text(f'{r[0]}, {(A, B)[j]["name"]}', Xc[j] + .24, y, cw - .40, rh, [para(big(v, 23, 'hi' if hot else 'ink') if num else run(v, most(v, 12.5, cw - .46, 2, 10), 'ink', True), line=92)], 'ctr')


def batch(s, d):
    """The batch goes in at the top, the middle sorts it, and each group leaves below. Ribbon widths are to scale."""
    G = d['groups']; T = sum(q['n'] for q in G); t = d['through']; do = t.get('does', []); nm = t['name']; n = len(G)
    z = 58; ww = tw(str(d['count']), z) * .92 + .1; tot = ww + .2 + max(tw(d['name'], 15, True), tw(d.get('note_in', ''), 11.5)); x0 = X + (W - tot) / 2; s.text('Total', x0, Y, ww, .86, [para(big(str(d['count']), z, 'acc'), line=86)], 'ctr', wrap=False); say(s, 'Total words', x0 + ww + .16, Y + .10, 3.4, .70, (d['name'], 15, 'ink', True), (d.get('note_in', ''), 11.5, 'soft'), wrap=False)
    sc = min(4.4, W) / T; xa = X + (W - T * sc) / 2; y0, y1, h1 = Y + .98, Y + 1.40, .98; yb = y1 + h1 + 1.05; cw = (W - .18 * (n - 1)) / n; at = xa; tone = [FILL[q.get('tone', 'info')] for q in G]
    for i, q in enumerate(G):
        a0, a1 = at, at + q['n'] * sc; at = a1; cx = X + i * (cw + .18) + cw / 2; w = min((a1 - a0) * .9, cw - .3) if not q.get('merge', str(q['out']).startswith('1 ')) else .20; b0, b1 = cx - max(w, .10) / 2, cx + max(w, .10) / 2; c = tone[i]; m1, m2 = y1 + h1, (y1 + h1 + yb) / 2
        path(s, f'{q["name"]} ribbon', [(a0 + .012, y0), (a0 + .012, m1), (a0 + .012, m2, b0, m2, b0, yb), (b1, yb), (b1, m2, a1 - .012, m2, a1 - .012, m1), (a1 - .012, y0)], grad([(0, ('a2' if c == 'a1' else c, ('lumMod', 58000), ('lumOff', 40000)), 100), (45, ('a2' if c == 'a1' else c, ('lumMod', 92000), ('lumOff', 6000)), 100), (100, (c, ('lumMod', 92000)), 100)], 90), shadow(s.T['shadow'], 30, .10, .04))
    pw = min(W, max(5.0, T * sc + .5)); px = X + (W - pw) / 2
    with s.group(nm, px, y1, pw, h1):
        pane(s, nm, px, y1, pw, h1, .20, lift=1.0, ice=True); lens(s, nm, px + .24, y1 + h1 / 2 - .24, .48, t.get('icon') or guess(nm, 'share-network'), True)
        with ondark():
            nw = min(1.9, tw(nm, 22) + .1); s.text(nm + ' name', px + .90, y1, nw, h1, [para(big(nm, fit(nm, 22, 1.8, 14)))], 'ctr', wrap=False); ix = px + .90 + nw + .15; rh = (h1 - .16) / max(1, len(do))
            for k, q in enumerate(do): yy = y1 + .08 + k * rh; s.icon(f'{q} icon', ix, yy + rh / 2 - .08, .16, guess(q, 'check'), 'FFFFFF'); say(s, q, ix + .24, yy, px + pw - ix - .34, rh, (q, fit(q, 12, px + pw - ix - .38, 9.5), 'ink'), wrap=False)
    bh = 1.46
    for i, q in enumerate(G):
        x = X + i * (cw + .18); c = q.get('tone', 'info')
        with s.group(q['name'], x, yb, cw, bh):
            pane(s, q['name'], x, yb, cw, bh, .16, lift=.8); lens(s, q['name'], x + .18, yb + .18, .34, q.get('icon') or guess(q['name'], 'users'), c='a3' if c == 'watch' else 'a1'); say(s, f'{q["name"]} words', x + .62, yb + .14, cw - .70, .44, (q['name'], fit(q['name'], 13.5, cw - .74, 10, True), 'ink', True), (f'{q["n"]} {d["unit"]}', 10.5, 'soft'), wrap=False)
            v = q['out']; how = q.get('how', ''); zz = most(v, 18, cw - .38, 2, 12, False); s.text(f'{q["name"]} way out', x + .18, yb + .66, cw - .32, bh - .76, [para(big(v, zz, tone_(s, c)), line=90, after=2), para(run(how, 10.5, 'soft'), line=96)], 't')


# ------------------------------------------------------------------ who, what, in what order
def sequence(s, d):
    A, M, P, u, T = d['actors'], d['messages'], d['phases'], d['unit'], d['total']; n = len(A); hot = set(d['focus']); named = any(p[0] for p in P); tc = 1.12 if T else 0; pd = .16; iw = W - tc - 2 * pd; bw = min(1.55, iw / n - .08); xs = [X + pd + bw / 2 + j * (iw - bw) / (n - 1) for j in range(n)]
    ph = .34 if named else .08; hh = .74; mh = min(.64, (TALL - hh - .60 - ph * len(P)) / len(M)); H = hh + .16 + ph * len(P) + mh * len(M) + (.58 if T else .22); sheet(s, 'Diagram', X, Y, W, H, r=.18); y = Y + hh + .16; ay = []; heads = []
    for nm, a, b in P:
        heads.append((nm, a, b, y)); y += ph
        for _ in range(a, b + 1): y += mh; ay.append(y - (.20 if mh > .5 and any(m[3] for m in M) else .10))
    end = y + .10; first = Y + hh; cut = {j: [(q[3], q[3] + ph) for q in heads if q[0]] for j in range(n)}; amount = lambda v: f'{v:,g} {u}'; lead_a = max(range(n), key=lambda j: sum((m[0] == j) + (m[1] == j) for m in M)) if n > 2 else -1
    for nm, a, b, yy in heads:
        if not nm: continue
        t = sum(m[4] for m in M[a:b + 1]); s.sp(f'{nm} band', X + .10, yy + .03, W - .20, ph - .07, squircle(.05, ph - .07), grad([(0, 'a2', 26), (60, 'a2', 12), (100, 'a2', 6)], 0)); s.sp(f'{nm} edge', X + .10, yy + .03, .045, ph - .07, prst('rect'), solid('a1'))
        s.text(f'{nm} phase', X + .24, yy + .02, 4.2, ph - .05, [para([run(nm, 11.5, 'ink', True), run(f'    Step {a + 1}' if a == b else f'    Steps {a + 1} to {b + 1}', 9.5, 'soft')])], 'ctr', wrap=False); T and say(s, f'{nm} time', R - 1.62, yy + .02, 1.44, ph - .05, (amount(t), 10.5, 'ink', True), al='r', wrap=False)
    lines = []; work = {}
    for j in range(n):
        got = [i for i, m in enumerate(M) if m[1] == j and m[0] != j]; out = [i for i, m in enumerate(M) if m[0] == j]
        if got: a_, b_ = got[0], max([i for i in out if i > got[0]] or [got[0]]); work[j] = (ay[a_] - .02, ay[b_] + .02) if b_ > a_ else (ay[a_] - .09, ay[a_] + .07)
    hits = lambda x, y, w, h: any(x - .02 < xs[j] < x + w + .02 and y < q and y + h > p for j, (p, q) in work.items())
    for i, (a, b, t, sub, v, kind) in enumerate(M):
        yy = ay[i]; x1, x2 = xs[a], xs[b]; me = a == b; lo, hi = min(x1, x2), max(x1, x2) if not me else x1 + .5; right = X + pd + iw; far = min([xs[j] for j in work if xs[j] > lo + .05 and work[j][0] < yy - .05 and work[j][1] > yy - .2] + [right]); room = far - lo - .14; mono = bool(re.search(r'[/_{]|^[A-Z0-9]+$', sub)) if sub else False; zs = 9; ws = tw(sub, zs) * (1.18 if mono else 1) + .05 if sub else 0; nz = tw(str(i + 1), 9.5, True) + .07; back = me and room < 1.1 and a > 0; room = lo - xs[a - 1] - .26 if back else room
        z = fit(t, 11, room - nz, 9.5, True); wl = tw(t, z, True) + .03; two = nz + wl > room and mh > .5 and len(t.split()) > 1; wl = min(wl, room - nz) if two else wl; one = sub and not two and nz + wl + .08 + ws <= room; full = nz + wl + (.08 + ws if one else 0); hh_ = .36 if two else .20; lx = lo - .10 - full if back else lo + .09; ty = yy + (.10 if back else 0) - .025 - hh_; free = lambda x, w, h, y: [cut[j].append((y, y + h)) for j in range(n) if x - .04 < xs[j] < x + w + .10 and abs(xs[j] - x) > .02]
        s.text(f'Message {i + 1}', lx, ty, full + (.06 if two else .12), hh_, [para([run(f'{i + 1}', 9.5, 'acc', True), run('  ' + t, z, 'ink', True)] + ([run('   ' + sub, zs, 'soft', font='Consolas' if mono else None)] if one else []), line=88 if two else 100)], 'ctr', wrap=two); free(lx, full, hh_, ty)
        if sub and not one and mh > .42 and not hits(lx, yy + .03, ws, .15): s.text(f'Message {i + 1} detail', lx, yy + .03, ws + .1, .15, [para(run(sub, zs, 'soft', font='Consolas' if mono else None))], 'ctr', wrap=False); free(lx, ws, .16, yy + .02)
        lines.append((i, x1, x2, yy, kind == 'reply', me))
        if T:
            h_ = a in hot and kind == 'reply'; bx = R - tc + .04; slab(s, f'Step {i + 1} time', bx, yy - .07, max(.05, .46 * v / max(m[4] for m in M)), .13, HI if h_ else 'a1'); say(s, f'Step {i + 1} amount', R - .64, yy - .13, .48, .25, (f'{v:,g}', 11 if h_ else 10, 'hi' if h_ else 'ink', h_), al='r', wrap=False)
    for j, a in enumerate(A):
        yy = first
        for p, q in sorted(cut[j]) + [(end, end)]:
            if p > yy: rule(s, f'{a["name"]} lifeline', xs[j], yy, xs[j], p, 42, .6)
            yy = max(yy, q)
        if j in work: s.sp(f'{a["name"]} at work', xs[j] - .035, work[j][0], .07, work[j][1] - work[j][0], prst('roundRect', ('adj', 50000)), solid(HI if j in hot else 'a1'))
        nz = min(min(fit(w, 11.5, bw - .12, 8.5, True) for q in A for w in q['name'].split()), 11.5); tile(s, a['name'], xs[j] - bw / 2, Y + .14, bw, hh - .18, 'primary' if a.get('main') or (j == lead_a and not any(q.get('main') for q in A)) else 'task', a.get('role', '') if tw(a.get('role', ''), 9.5) < bw - .1 else '', None, nz, al='ctr')
    for i, x1, x2, yy, rp, me in lines:
        if me: s.arrow(f'Message {i + 1} out', x1 + .04, yy - .02, x1 + .34, yy - .02, 'ink', 100, 1.25, head=False); s.arrow(f'Message {i + 1} back', x1 + .34, yy + .08, x1 + .05, yy + .08, 'ink', 100, 1.25); rule(s, f'Message {i + 1} turn', x1 + .34, yy - .02, x1 + .34, yy + .08, 80, 1.25)
        else: q = .04 if x2 > x1 else -.04; s.arrow(f'Message {i + 1} line', x1 + q, yy, x2 - q, yy, 'ink', 78 if rp else 100, 1.0 if rp else 1.5, 'dash' if rp else None)
    if T: rule(s, 'Total rule', X + .16, end + .04, R - .16, end + .04, 45); bt = sum(m[4] for m in M if m[0] in hot and m[5] == 'reply'); s.text('Total', X + .2, end + .10, W - .48, .28, [para(([run(d['focus_name'] + '  ', 10.5, 'soft'), run(amount(bt) + '        ', 11.5, 'hi', True)] if bt else []) + [run('Total  ' + amount(T), 11.5, 'ink', True)], 'r')], 'ctr')


def lanes(s, d):
    """Lanes stand side by side and the work runs down them."""
    L, N, K, C = d['lanes'], d['nodes'], d['links'], d['cols']; P = d['phases']; pw = 1.02 if P else .16; cw = (W - pw - .10) / len(L); hd = .74; rh = min(1.34, (TALL - hd - .16) / C); H = hd + C * rh + .14; sheet(s, 'Process', X, Y, W, H, r=.18); x0 = X + pw; pos = {}
    for j, l in enumerate(L):
        x = x0 + j * cw; rule(s, f'Lane rule {j}', x, Y + .14, x, Y + H - .12, 26); lens(s, l['name'], x + .13, Y + .22, .28, l['icon']); say(s, l['name'] + ' lane', x + .50, Y + .10, cw - .54, .54, (l['name'], most(l['name'], 12, cw - .58, 2, 9.5), 'ink', True), (l['note'] if rows(l['note'], 9, False, cw - .58) < 3 else '', 9, 'soft'))
    rule(s, 'Lane head rule', X + .14, Y + hd - .02, R - .14, Y + hd - .02, 40)
    for i, (nm, sub, a, b) in enumerate(P):
        ya, yb = Y + hd + a * rh + .06, Y + hd + (b + 1) * rh - .06; s.sp(f'{nm} span', X + .14, ya, .045, yb - ya, prst('roundRect', ('adj', 50000)), solid('a1' if i % 2 == 0 else 'a2')); say(s, nm, X + .25, ya, pw - .30, min(1.15, yb - ya), (nm, most(nm, 12, pw - .34, 2, 9.5), 'ink', True), (sub, 9.2, 'soft'), at='t')
    for i, q in enumerate(N): w, h = min(1.56, cw - .18), min(1.02, rh - .28); pos[q['id']] = card(s, q['text'], x0 + q['lane'] * cw + (cw - w) / 2, Y + hd + q['col'] * rh + (rh - h) / 2, w, h, q.get('kind', 'task'), q.get('sub', ''), q.get('icon') or guess(q['text'] + ' ' + q.get('sub', ''), 'flag'), i + 1, q.get('meta', ''), sz=10.6)
    for j, q in enumerate(K): f = q.get('flow'); A, B = pos[q['a']], pos[q['b']]; txt = q.get('text', ''); level = abs(A[2] - B[2]) < .05 and txt; wire(s, f'Step {j + 1}', A, B, tuple(TURN[z] for z in q.get('side', (3, 1))), HI if f == 'hot' else 'a1' if f == 'main' else 'ink', 100, 1.75 if f else 1, label='' if level else txt, lz=9.5); level and over(s, f'Step {j + 1} label', A, B, txt)


def stack(s, d):
    n = len(d['tiers']); C = max(q['col'] for t in d['tiers'] for q in t['items']) + 1; A = d['across']; g = .26; ah = .92 if A else 0; th = min(1.42, (TALL - ah - (n - 1) * g - .2) / n); nw = 1.18; cw = (W - nw - .22) / C; pos = {}; y = Y
    for t in d['tiers']:
        sheet(s, t['name'], X, y, W, th, r=.16, lift=.8); say(s, t['name'] + ' name', X + .20, y + .12, nw - .22, .46, (t['name'], fit(t['name'], 13, nw - .24, 10, True), 'ink', True), (t['note'], 9.5, 'soft'), at='t'); t['load'] and s.text(t['name'] + ' load', X + .20, y + th - .58, nw - .22, .48, [para(big(t['load'], 16), line=90), para(run(t['unit'], 9.5, 'soft'), line=92)], 'b')
        for q in t['items']: w = min(cw - .12, 1.62); pos[q['id']] = card(s, q['text'], X + nw + q['col'] * cw + (cw - w) / 2 + .02, y + .14, w, th - .28, q.get('kind', 'task'), q.get('sub', ''), q['icon'], None, q.get('meta', ''), sz=11.2)
        y += th + g
    for j, q in enumerate(d['links']): sp = len(q) > 3; wire(s, f'Link {j + 1}', pos[q[0]], pos[q[1]], tuple(q[2]), 'a1' if sp else 'soft', 100, 1.75 if sp else 1)
    if A:
        sheet(s, 'Across all layers', X, y, W, ah, r=.16, lift=.8); say(s, 'Across title', X + .20, y, nw - .2, ah, ('Across every layer', 11, 'ink', True)); w = (W - nw - .14) / len(A)
        for j, (ic, a, b) in enumerate(A): x = X + nw + .04 + j * w; rule(s, f'{a} rule', x, y + .16, x, y + ah - .16, 24); s.icon(a + ' icon', x + .10, y + .16, .19, ic, 'a1'); say(s, a, x + .35, y + .11, w - .38, .28, (a, fit(a, 11, w - .4, 9, True), 'ink', True), wrap=False); say(s, a + ' note', x + .10, y + .42, w - .16, .42, (b, 9.5, 'soft'), at='t')


# ------------------------------------------------------------------ systems
def walk_(t): return [t] if 'nodes' in t else [z for k in t['kids'] for z in walk_(k)]
def arch(s, d):
    """Zones that stood side by side stand one above the other. Every link keeps its two ends."""
    key = d.get('key') or {}; pos = {}; leaf = []; notes = []; ways = []; edge = {}
    cols = lambda t: max(1, t.get('rows', 1)) if 'nodes' in t else (max if t['dir'] == 'row' else sum)(map(cols, t['kids'])); lev = lambda t: max(1, t.get('cols', 1)) if 'nodes' in t else (sum if t['dir'] == 'row' else max)(map(lev, t['kids'])); heads = lambda t: bool(t.get('name')) if 'nodes' in t else (sum if t['dir'] == 'row' else max)(map(heads, t['kids'])); seams = lambda t: 0 if 'nodes' in t else (len(t['kids']) - 1 if t['dir'] == 'row' else 0) + (sum if t['dir'] == 'row' else max)(map(seams, t['kids']))
    facts = bool(key); kw = sum(.74 + tw(t, 10) for t, _ in key.get('lines', [])) + sum(tw(str(v), 13) + tw(t, 10) + .38 for v, t in key.get('facts', [])); room = TALL - (.40 + .24 * (kw > W + .2) if facts else 0); gv, hd = .38, .36; gz = .46 if any(q.get('text') and TURN[tuple(q.get('side', (3, 1)))[0]] in (0, 2) for q in d['links']) else .34; n = lev(d['tree']); feet = any(q.get('foot') for z in walk_(d['tree']) for q in z['nodes'])
    high_ = lambda z: max(1, z.get('rows', 1)) > 2 and max(1, z.get('cols', 1)) == 1 and any(rows(q['text'], 10.2, True, 1.16) + rows(q.get('sub', ''), 9.5, False, 1.16) > 3 for q in z['nodes']); up_ = .24; tall_ = lambda t: high_(t) if 'nodes' in t else (sum if t['dir'] == 'row' else max)(map(tall_, t['kids']))      # a row of full boxes stands taller than the rest
    size_ = lambda e: max(.62, min(1.32 if feet else 1.16, (room + .15 * bool(e) - heads(d['tree']) * (hd + .02) - seams(d['tree']) * gz - e) / n - gv)); extra = up_ * tall_(d['tree']); nh = size_(extra); extra, nh = (extra, nh) if nh >= .86 else (0, size_(0)); more = lambda z: up_ if extra and high_(z) else 0; room += .15 * bool(extra); gv -= max(0, min(.12, (heads(d['tree']) * (hd + .02) + seams(d['tree']) * gz + extra + n * (nh + gv) - room) / n))      # the gaps give way before the drawing gets too tall
    need = lambda t: (hd if t.get('name') else 0) + max(1, t.get('cols', 1)) * (nh + gv) + more(t) - (0 if t.get('name') else gv * .4) if 'nodes' in t else sum(map(need, t['kids'])) + gz * (len(t['kids']) - 1) if t['dir'] == 'row' else max(map(need, t['kids']))
    def lay(t, x, y, w, h):
        if 'kids' in t:
            K = t['kids']
            if t['dir'] == 'row': H = [need(q) for q in K]; ex = (h - sum(H) - gz * (len(K) - 1)) / len(K); at = y; [(lay(q, x, at + sum(H[:i]) + i * (gz + ex), w, H[i] + ex)) for i, q in enumerate(K)]
            else: g = .24; Q = [cols(q) for q in K]; T = w - g * (len(K) - 1); at = x; [lay(q, at + T * sum(Q[:i]) / sum(Q) + i * g, y, T * c / sum(Q), h) for i, (q, c) in enumerate(zip(K, Q))]
            return
        n = t.get('name')
        if n:
            with s.group(n, x, y, w, h):
                if t.get('kind') == 'outside': s.sp(n + ' boundary', x, y, w, h, squircle(.16, min(w, h)), solid('a2', 5), f'<a:ln w="12700">{solid("a2", 60)}<a:prstDash val="dash"/><a:round/></a:ln>')
                else: pane(s, n, x, y, w, h, .16, lift=.7, tint='a5' if t.get('kind') == 'safe' else None)
                t.get('icon') and s.icon(n + ' icon', x + .14, y + .10, .18, t['icon'], 'a1'); i = .38 if t.get('icon') else .14; q = [run(n, fit(n, 12, w - i - .1, 9.5, True), 'ink', True)] ; two = tw(n, 9.5, True) > w - i - .20; s.text(n + ' name', x + i, y + (.07 if two else .06), w - i - .14, .32 if two else .26, [para(q, line=86 if two else 100)], 'ctr'); t.get('note') and notes.append((n, x + i + tw(n, 12, True) + .14, x + w - .14 - tw(t['note'], 9.5) - .04, y + .06, tw(t['note'], 9.5) + .04, t['note'], x + w, x + .14, two)); rl = y + hd - (-.06 if two else .02); rule(s, n + ' rule', x + .14, rl, x + w - .14, rl, 24)
            y += hd; h -= hd
        leaf.append((t, x, y, w, h)); edge[len(leaf) - 1] = (y - (hd if n else 0), y + h)
    H = min(need(d['tree']), room) if need(d['tree']) <= room + .6 else need(d['tree']); lay(d['tree'], X, Y, W, H)
    home = {q['id']: k for k, z in enumerate(leaf) for q in z[0]['nodes']}; gap = {}; NR = {q['id']: (q.get('r', 0), q.get('c', 0)) for z in leaf for q in z[0]['nodes']}
    for q in d['links']:
        if q.get('text') and home[q['a']] == home[q['b']] and NR[q['a']][1] == NR[q['b']][1] and TURN[tuple(q.get('side', (3, 1)))[0]] in (1, 3): gap[home[q['a']]] = max(gap.get(home[q['a']], 0), tw(q['text'], 9.5, True) + .18)
    tiles = []
    for li, (t, x, y, w, h) in enumerate(leaf):
        C, L = max(1, t.get('rows', 1)), max(1, t.get('cols', 1)); cw, rh = w / C, h / L; nh_ = nh + more(t)
        for q in t['nodes']:
            nw = min(cw - (.10 if C > 2 else .16), 1.86 if C > 1 else 2.6 if w > 3 else cw - .16); nw = max(1.18, min(nw, cw - gap.get(li, 0))); cx = x + (q.get('r', 0) + .5) * cw; cy = y + (q.get('c', 0) + .5) * rh; o = pos.get(q.get('under')); cy = o[2] + o[4] / 2 if o and y < o[2] + o[4] / 2 < y + h else cy; o = pos.get(q.get('level')); cx = o[1] + o[3] / 2 if o and x + nw / 2 < o[1] + o[3] / 2 < x + w - nw / 2 else cx
            sub, meta, ft = q.get('sub', ''), q.get('meta', ''), q.get('foot'); a = (s, q['text'], cx - nw / 2, cy - nh_ / 2, nw, nh_, q.get('kind', 'task')); ft = ft if ft and nh_ > .84 and tw(' '.join(map(str, ft)), 12, True) < nw - .22 else None
            if nh_ >= .80 and (nw < 1.9 or ft): eq = None if any(k.get('foot') for k in t['nodes']) else same_size(t['nodes'], nw - .23, nh_ - .60) or same_size([q], nw - .23, nh_ - .60); pos[q['id']] = card(*a, sub, q.get('icon'), q.get('no'), meta, ft, sz=next((z for z in (11.2, 10.6, 10.0, 9.6) if not sub or settle(q['text'], sub, z, nw - .27, nh_ - .56, 2.3)[2]), 11.2 if nw >= 1.4 else 10.6) if not ft else 10.6 if nw < 1.4 else 11.2, sizes=eq); continue
            ic = min(.50, nh_ * .56) + .02 if q.get('icon') else 0; room_ = nw - (.29 + ic if ic else .24); got = next(((v, z, y_) for v in dict.fromkeys((hold(sub, meta, room_ - .06), sub)) for ok in (1, 0) for z, y_ in ((11.2, 9.5), (11.2, 9), (10.4, 9.5), (10.4, 9)) if v and (not ok or clear_(v, y_, nw, nh_)) and tw(max(v.split(' '), key=len), y_) < room_ and settle(q['text'], v, z, room_ - (.04 if v != sub else 0), nh_ - .05, z - y_)[2]), None)      # the largest words that keep the detail
            v, z, y_ = got or (sub, 11.2, 9); v = re.sub(r'(\d) (?=[a-z%]{1,3}\b)', '\\1\u00a0', v); tiles.append((q, a, v, z, y_, ic, nw, nh_)); pos[q['id']] = (0, *a[2:6])
            if meta and meta.replace(' ', '') not in v.replace('\u00a0', '').replace(' ', '') and not any(q['id'] in (k['a'], k['b']) and TURN[tuple(k.get('side', (3, 1)))[k['b'] == q['id']]] == 2 for k in d['links']): say(s, q['text'] + ' figure', cx - nw / 2, cy + nh_ / 2 + .05, nw, .18, (meta, 9, 'soft'), al='ctr', wrap=False)      # its figure stands under the box
    eq = tiles and all(k[5] for k in tiles) and row_size([(k[0]['text'], k[2], k[6], k[7]) for k in tiles])
    for q, a, v, z, y_, ic, w_, h_ in tiles: pos[q['id']] = tile(*a, v, q.get('icon'), sz=z, sub_sz=y_, sizes=eq or (row_size([(q['text'], v, w_, h_)]) if ic else None))
    F = {'main': ('a1', 2.0, None), 'side': ('a1', 1.1, None), 'hot': (HI, 2.0, None), 'event': ('soft', 1.15, 'dash')}; big1 = {(q['b'], tuple(q.get('side', (3, 1)))[1]) for q in d['links'] if q.get('flow') in ('main', 'hot')}; chips = []
    for j, q in sorted(enumerate(d['links']), key=lambda q: q[1].get('flow') in ('main', 'hot')):
        c, w, ds = F.get(q.get('flow'), ('soft', 1.1, None)); sd = tuple(TURN[z] for z in q.get('side', (3, 1))); a, b = pos[q['a']], pos[q['b']]; txt = q.get('text', ''); za_, zb_ = home[q['a']], home[q['b']]; tl = tw(txt, 9.5, True) + .06; pos_ = None; hz = sd[0] in (1, 3) and sd[1] in (1, 3); lo, hi = sorted((a, b), key=lambda v: v[1]); bend2 = sd[0] in (0, 2) and sd[1] in (0, 2) and abs(a[1] + a[3] / 2 - b[1] - b[3] / 2) > .05
        if txt and hz and (za_ != zb_ or hi[1] - lo[1] - lo[3] < tl + .06): chips.append((f'Link {j + 1} label', a, b, txt)); txt = ''
        elif txt and bend2 and sum(v['a'] == q['a'] and bool(v.get('text')) for v in d['links']) > 1: pos_ = (b[1] + b[3] / 2 + .07, b[2] - .20)
        bend = 26 if pos_ else 50; za, zb = home[q['a']], home[q['b']]
        if sd[0] in (0, 2) and sd[1] in (0, 2) and za != zb:                 # between two zones: the label stands in the clear gap, the turn is made under it
            up_, lo_ = sorted((edge[za], edge[zb])); ya, yb = (a[2] + a[4], b[2]) if b[2] > a[2] else (a[2], b[2] + b[4])
            if lo_[0] - up_[1] > .28:
                if txt: pos_ = ((b if pos_ else a)[1] + a[3] / 2 * (not pos_) + b[3] / 2 * bool(pos_) + .07, up_[1] + .05)
                if bend2: turn = (lo_[0] + up_[1]) / 2 if not any(k.get('text') for k in d['links'] if k['a'] == q['a'] or k['b'] == q['b']) else lo_[0] - .09 if b[2] > a[2] else up_[1] + .09; bend = 100 * (turn - ya) / (yb - ya)
        ways.append(way(a, b, sd, bend));
        if pos_ and q.get('sub') and pos_[0] + tw(txt, 9.5, True) + tw('  ' + q['sub'], 9) < R - .1 and not any(k is not q and k.get('text') and k['a'] == q['a'] and TURN[tuple(k.get('side', (3, 1)))[0]] == sd[0] for k in d['links']) and all(v[1] + v[3] / 2 > pos_[0] + tw(txt + '  ' + q['sub'], 9.5) + .1 or v[1] + v[3] / 2 <= pos_[0] for v in (pos[k['a']] for k in d['links'] if home[k['a']] == za)): s.text(f'Link {j + 1} label', *pos_, tw(txt, 9.5, True) + tw('  ' + q['sub'], 9) + .1, .18, [para([run(txt, 9.5, 'ink', True), run('  ' + q['sub'], 9, 'soft')])], 'ctr', wrap=False); txt = ''
        elif pos_ and q.get('sub') and not bend2 and za != zb and edge[za] != edge[zb]: s.text(f'Link {j + 1} label', pos_[0], pos_[1] - .03, max(tw(txt, 9.5, True), tw(q['sub'], 9)) + .1, .34, [para(run(txt, 9.5, 'ink', True), line=90), para(run(q['sub'], 9, 'soft'), line=90)], 'ctr', wrap=False); txt = ''
        wire(s, f'Link {j + 1}', a, b, sd, c, 100, w, ds, bend=bend, head=q.get('flow') in ('main', 'hot') or (q['b'], tuple(q.get('side', (3, 1)))[1]) not in big1, label=txt, pos=pos_, port=True, lz=9.5)
    for q in chips: over(s, *q); m = (min(q[1][1] + q[1][3], q[2][1] + q[2][3]) + max(q[1][1], q[2][1])) / 2; ways.append([(m - .6, min(q[1][2], q[2][2]) - .15), (m + .6, min(q[1][2], q[2][2]) - .15)])
    far_ = any(meets(q, (x1, y, w, .26), -.05) for _, x1, _, y, w, *_ in notes for q in ways)
    for n, x1, x2, y, w, txt, end, x0, two in notes:                  # beside the zone's name, or at the far end when a line comes in there
        x = next((v for v in ((x2, x1) if far_ else (x1, x2)) if v >= x1 - .01 and v + w < end - .08 and not any(meets(q, (v, y, w, .26), -.05) for q in ways)), None); x is not None and say(s, n + ' note', x, y, w + .06, .26, (txt, 9.5, 'soft'), wrap=False)
        if x is None:                                        # no room beside the name: under it, when nothing stands there
            wz = end - .14 - x0; hz = .17 * rows(txt, 9.5, False, wz - .04) + .04; yz = y + (.40 if two else .30); free_ = not any(q[1] < x0 + wz and q[1] + q[3] > x0 and q[2] < yz + hz + .06 and q[2] + q[4] > yz for q in pos.values()) and not any(meets(q, (x0, yz, wz, hz)) for q in ways); free_ and say(s, n + ' note', x0, yz, wz, hz, (txt, 9.5, 'soft'), at='t')
    if facts:
        y = Y + H + .14; x = X; K_ = key.get('lines', []); gp = next((v for v in (.22, .14, .08) if sum(.52 + tw(t, 10) + v for t, _ in K_) - v <= W + .01), .08)
        for t, fl in key.get('lines', []):
            w_ = tw(t, 10) + .1
            if x + .42 + w_ > R + .02: x = X; y += .24
            c, w, ds = F.get(fl, ('soft', 1.1, None)); s.arrow(f'Key {t}', x, y + .13, x + .34, y + .13, c, 100, w, ds); say(s, f'Key {t} text', x + .42, y, w_, .26, (t, 10, 'soft'), wrap=False); x += .42 + w_ + gp
        for v, t in key.get('facts', []):                    # facts stand after the lines, on a second row when the first is full
            w_ = tw(str(v), 13) + tw('  ' + str(t), 10) + .08
            if x + w_ > R + .02: x = X; y += .26
            s.text(f'{v} {t} fact', x, y - .033, w_, .30, [para([run(str(v), 13, 'ink'), run('  ' + str(t), 10, 'soft')])], 'ctr', wrap=False); x += w_ + max(gp, .22)


def graph(s, d):
    """The longest route runs down the middle. What leaves it stands beside it."""
    lay, row, back = deck.lay_spine(d['nodes'], d['edges']); N = {n['id']: n for n in d['nodes']}; n = max(lay.values()) + 1; r0, r1 = min(row.values()), max(row.values()); st = d.get('strip'); sh = .78 + .44 * math.ceil(len(st['parts']) / 2) if st else 0; out = .44 if back else 0
    N_ = {(q['id'], str(k)): v for q in d['nodes'] for k, v in q.get('split') or []}; slim = lambda: nh < .84; name_ = lambda e: f'{e[2]} {N_[e[0], e[2]]}' if len(e) > 2 and (e[0], e[2]) in N_ and slim() else e[2] if len(e) > 2 else ''      # the count of each way stands on its line
    cw = (W - .36 - out) / (r1 - r0 + 1); side_ = max([tw(e[2], 10, True) + .06 for e in d['edges'] if len(e) > 2 and e[2] and lay[e[0]] == lay[e[1]]] or [0]); nw = min(2.1, cw - max(.34, side_)); full = any(q.get('foot') or q.get('split') for q in N.values()); lab = any(len(e) > 2 and e[2] for e in d['edges']); gv = (.34 if full else .38) if lab else .30; nh = min(1.18 if full else 1.0, (TALL - sh - .30) / n - gv); H = n * (nh + gv) - gv + .40 + sh; sheet(s, 'Diagram', X, Y, W, H, r=.18); pos = {}; small = {}
    for i, q in N.items():
        a = (s, q['text'], X + .18 + (row[i] - r0 + .5) * cw - nw / 2, Y + .20 + lay[i] * (nh + gv), nw, nh, q.get('kind', 'task')); f_ = q.get('foot'); f_ = ' '.join(str(v) for v in reversed(f_)) if isinstance(f_, (list, tuple)) else str(f_ or '')
        if q.get('kind') == 'decision' and nh < .84:         # the question fills the diamond; its number stands on the corner
            v = min(nw * 1.18, cw - .30); a = (s, q['text'], a[2] + nw / 2 - v / 2, a[3] - .05, v, nh + .10, 'decision'); z = min(fit(q['text'], 12, v * .56, 9.5, True), 12); pos[i] = tile(*a, '', None, sz=z); q.get('no') and disc(s, q['text'] + ' step', a[2] + v * .30, a[3] + (nh + .1) * .12, q['no'], .22, False, 9.5)
            if q.get('sub'): wr = any(k[0] == i and lay[k[1]] >= lay[i] and row[k[1]] > row[i] for k in d['edges']); say(s, q['text'] + ' detail', a[2] + v + (.06 if wr else .10), a[3] + (nh + .1) / 2 + (.03 if wr else -.12), tw(q['sub'], 9.5) + .1, .24, (q['sub'], 9.5, 'soft'), wrap=False)
            continue
        if nh >= .84: pos[i] = card(*a, q.get('sub', ''), q.get('icon'), q.get('no'), q.get('top', ''), q.get('foot') if nh > .82 else None, q.get('split') if nh > .82 else None, 11.8); continue
        said = any(k[1] == i and str((q.get('foot') or [0, 0])[-1]) in name_(k).split() for k in d['edges']); f_ = '' if said else f_; sub = q.get('sub', ''); room_ = nw - .29 - min(.50, nh * .56) - .07 - (.08 if q.get('kind') in ('start', 'end') else 0)      # a box without a detail shows its figure there
        v, z, y_ = next(((v, z, y_) for v in (', '.join(k for k in (sub, f_) if k), sub, f_) if v for ok in (1, 0) for z, y_ in ((12, 9.8), (12, 9.5), (12, 9), (11.2, 9.5), (10.6, 9.2), (10, 9), (9.6, 9)) if (not ok or clear_(v, y_, nw, nh)) and rows(v, y_, False, room_) < 3 and tw(max(v.split(' '), key=len), y_) < room_ and all(settle(q['text'], v, z, m, nh - .05, z - y_)[2] for m in (room_, nw - .31 - min(.50, nh * .56)))), (sub, 12, None))
        small.setdefault(lay[i], []).append((i, a, v, z, y_)); pos[i] = (0, *a[2:6]);
        if f_ and f_ not in v and not any(k[0] == i and lay[k[1]] > lay[i] for k in d['edges']): say(s, q['text'] + ' figure', a[2], a[3] + nh + .06, nw, .18, (f_, 9.5, 'soft'), al='ctr', wrap=False)      # its figure stands under the box
    Z = [k for v in small.values() for k in v]; eq = Z and all(N[k[0]].get('icon') for k in Z) and row_size([(k[1][1], k[2], nw - .08 * (N[k[0]].get('kind') in ('start', 'end')), nh) for k in Z])
    for i, a, v, z, y_ in Z: pos[i] = tile(*a, v, N[i].get('icon'), sz=z, sub_sz=y_, sizes=eq or None); N[i].get('no') and disc(s, a[1] + ' step', a[2] + .02, a[3] + .02, N[i]['no'], .22, N[i].get('kind') == 'hot', 9.5)
    for k, e in sorted(enumerate(d['edges']), key=lambda q: len(q[1]) > 3 and q[1][3] == 'main'):
        a, b = pos[e[0]], pos[e[1]]; t = name_(e); hot = len(e) > 3 and e[3]; c, w = ('a1', 1.75) if hot == 'main' else (HI, 1.75) if hot == 'hot' else ('soft', 1)
        if (e[0], e[1]) in back or lay[e[0]] > lay[e[1]]:
            xo = R - out + .10; busy = any(z is not e and z[0] == e[1] and row[z[1]] > row[e[1]] for z in d['edges'])
            if busy:                                         # something already leaves there on the right: come in a little higher
                yb = b[2] + b[4] * .10; xb = b[1] + b[3] * (.61 if N[e[1]].get('kind') == 'decision' else 1); ya = a[2] + a[4] / 2; rule(s, f'Return {k + 1} out', a[1] + a[3], ya, xo, ya, 100, 1.15, dash='dash', c='ink'); rule(s, f'Return {k + 1} up', xo, ya, xo, yb, 100, 1.15, dash='dash', c='ink'); s.arrow(f'Return {k + 1}', xo, yb, xb + .02, yb, 'ink', 100, 1.15, 'dash')
            else: swing(s, f'Return {k + 1}', a, b, xo)
            t and s.text(f'Return {k + 1} label', a[1] + a[3] + .10, a[2] + a[4] / 2 + .05, max(.9, xo - a[1] - a[3] - .14), .46, [para(run(t, 10.5, 'ink', True), line=92)] + ([para(run(e[4], 9.2, 'soft'), line=92)] if len(e) > 4 and xo - a[1] - a[3] > 1.3 else [])); continue
        ra, rb = row[e[0]], row[e[1]]; sd = (2, 0) if ra == rb else ((3, 1) if rb > ra else (1, 3)) if lay[e[0]] == lay[e[1]] else ((3, 0) if rb > ra else (1, 0)) if ra == 0 else (2, 0); wire(s, f'Link {k + 1}', a, b, sd, c, 100, w, label=t, lz=10, pos=(a[1] - tw(t, 10, True) - .12, a[2] + a[4] / 2 - .24) if t and sd[0] == 1 and lay[e[0]] != lay[e[1]] else (b[1] + b[3] + .05, a[2] + a[4] / 2 - .29) if t and sd == (1, 3) and N[e[0]].get('kind') == 'decision' and slim() else None)
    if st: y = Y + H - sh + .06; rule(s, 'Strip rule', X + .24, y - .04, R - .24, y - .04, 26); key_bar(s, 'Strip', y + .02, st['title'], st['parts'], st.get('unit', ''))


def model(s, d):
    """Tables keep their columns; the columns move closer."""
    T = d['tables']; xs = sorted({round(t['x'], 1) for t in T}); n = len(xs); g = .40 if n < 4 else .28; w = min(2.6, (W - g * (n - 1)) / n); y0 = min(t['y'] for t in T); hh, fh = .38, .262; z = 9.6 if w > 1.85 else 8.6; pos = {}; left = X + (W - n * w - g * (n - 1)) / 2
    for t in T:
        t = dict(t); x = left + xs.index(round(t['x'], 1)) * (w + g); y = Y + (t['y'] - y0) * .92; h = hh + fh * len(t['fields']) + .08; hot = t.get('hot'); tc = HINK if hot else 'FFFFFF'
        with s.group(t['name'], x, y, w, h):
            pane(s, t['name'], x, y, w, h, .12, lift=.75); band(s, t['name'] + ' head', x, y, w, hh, .12, True, c='a3' if hot else None); s.icon(t['name'] + ' icon', x + .12, y + .10, .18, t['icon'], tc); say(s, t['name'] + ' name', x + .37, y, w - .4, hh, (t['name'], fit(t['name'], 11.5, w - .42, 9, True), tc, True), wrap=False)
            for j, f in enumerate(t['fields']):
                a, b = f[:2]; k = len(f) > 2 and f[2]; yy = y + hh + .04 + j * fh; j and rule(s, f'{t["name"]} rule {j}', x + .10, yy, x + w - .10, yy, 14); s.sp(f'{t["name"]}.{a} row', x, yy, w, fh, prst('rect'), solid('a1', 7) if k else NOFILL); pos[f'{t["name"]}.{a}'] = (s.id, x, yy, w, fh); k and say(s, f'{t["name"]}.{a} key', x + .10, yy, .28, fh, (k, 8.6, 'acc', True), wrap=False)
                s.text(f'{t["name"]}.{a}', x + .37, yy, w * .62, fh, [para(run(a, z, 'ink', bool(k), font='Consolas'))], 'ctr', wrap=False); tw(a, z) * 1.15 + tw(b, z - .4) + .56 < w and say(s, f'{t["name"]}.{a} type', x + w * .5, yy, w * .5 - .11, fh, (b, z - .4, 'soft'), al='r', wrap=False)
    done = set()
    for a, b, bend, ta, tb, hot in sorted(d['links'], key=lambda q: bool(q[5])):
        A, B = pos[a], pos[b]; wire(s, f'{a} to {b}', A, B, (3, 1), HI if hot else 'ink', 100 if hot else 85, 2 if hot else 1.15, head=False, bend=bend)
        for q, sd, t in ((A, 3, ta), (B, 1, tb)):
            if (q[0], sd, t) not in done: done.add((q[0], sd, t)); s.text(f'{a} {b} {t}', q[1] + (q[3] + .03 if sd == 3 else -.21), q[2] + q[4] / 2 - .19, .18, .17, [para(run(t, 10, 'hi' if hot else 'ink', True), 'ctr')], 'ctr')


# ------------------------------------------------------------------ figures
def moment(s, d):
    """The number, then each stage before and after, one row for each."""
    A, B = d['rows']; sa, sb = (sum(v for _, v in r['parts']) for r in (A, B)); ms = d['per'] == 'ms'; sec = lambda v: f'{v / 1000:.1f} s' if ms else f'{v:,g} {d["per"]}'; z = 88; ww = tw(d['value'], z) + .05
    s.text('The value', X, Y - .10, ww + .1, 1.30, [para(big(d['value'], z, 'hi'), line=84)], 'ctr', wrap=False); say(s, 'The unit', X + ww + .08, Y + .44, 1.6, .5, (d['unit'], 20), wrap=False)
    x0, full = X + 4.05, 1.92
    for j, (r, t) in enumerate(((A, sa), (B, sb))): yy = Y + .10 + j * .54; say(s, r['name'], x0 - .62, yy, 2.0, .46, (r['name'], 12, 'ink', True), (r['when'], 9.5, 'soft'), wrap=False); s.text(r['name'] + ' total', R - 1.0, yy, 1.0, .46, [para(big(sec(t), 20, 'hi' if j else 'ink'), 'r')], 'ctr', wrap=False)
    y = Y + 1.44; n = len(A['parts']); rh = min(1.05, (TALL - 2.6) / n); H = .52 + n * rh + .14; sheet(s, 'Scale', X, y, W, H, r=.18); mx = max(v for r in (A, B) for _, v in r['parts']); bx, bw = X + 1.42, W - 3.05; dc = dec([b - a for (_, a), (_, b) in zip(A['parts'], B['parts'])])
    for i, (r, c) in enumerate(((A, 'a2'), (B, 'a1'))): x = bx + i * 1.7; (slab if i else pale)(s, r['name'] + ' key', x, y + .19, .24, .13); say(s, r['name'] + ' key text', x + .28, y + .13, 1.4, .26, (r['name'], 10.5, 'soft'), wrap=False)
    say(s, 'Saved title', R - 1.06, y + .13, .86, .26, ('Change', 10.5, 'soft'), al='r', wrap=False)
    for j, ((nm, a), (_, b)) in enumerate(zip(A['parts'], B['parts'])):
        yy = y + .50 + j * rh; hot = nm in d.get('focus', []); rule(s, f'{nm} rule', X + .20, yy, R - .20, yy, 26); say(s, nm, X + .22, yy, 1.16, rh, (nm, fit(nm, 13, 1.12, 10, True), 'ink', True))
        for q, v, c in ((0, a, 'a2'), (1, b, 'a1')): by = yy + rh / 2 - .27 + q * .28; ww = max(.04, (bw - .66) * v / mx); (slab if q else pale)(s, f'{nm}, {(A, B)[q]["name"]}', bx, by, ww, .22); say(s, f'{nm}, {(A, B)[q]["name"]} value', bx + ww + .08, by - .03, 1.0, .27, (f'{v:,g} {d["per"]}', 10.5, 'ink' if q else 'soft', bool(q)), wrap=False)
        say(s, f'{nm} change', R - 1.10, yy, .90, rh, (show(b - a, dc), 15 if hot else 13, 'ink', True), al='r', wrap=False)
    d['saved'] and say(s, 'Saving', X, y + H + .08, W, .30, (d['saved'], 13, 'hi', True), al='r', wrap=False)


def board(s, d):
    F = d['figures']; n = len(F); g = .18; nc = 2 if n in (2, 4) else n if n == 1 else 3; cw = (W - g * (nc - 1)) / nc; h1 = 1.12; y = Y
    for j, f in enumerate(F):
        x, yy = X + (j % nc) * (cw + g), Y + (j // nc) * (h1 + g); hot = f.get('hot'); up = not f['delta'].startswith(('-', '\u2212')); tone = 'ink' if not f['better'] else 'mute' if up == (f['better'] == 'up') else 'hi'; sheet(s, f['label'], x, yy, cw, h1, r=.16, lift=.8); say(s, f['label'] + ' name', x + .20, yy + .09, cw - .36, .25, (f['label'], fit(f['label'], 12, cw - .4, 9.5, True), 'ink', True), wrap=False)
        s.text(f['label'] + ' value', x + .19, yy + .32, 1.5, .48, [para(big(f['value'], fit(f['value'], 27, 1.4, 16), 'hi' if hot else 'ink'))], 'ctr', wrap=False); f['delta'] and s.text(f['label'] + ' change', x + .20, yy + .81, cw - .36, .23, [para([run(f['delta'].replace('-', '\u2212'), 10.5, tone, True), run('  on ' + d['compare'] if d['compare'] and cw > 2.4 else '', 10, 'soft')])], 'ctr', wrap=False); v = f['spark']
        if len(v) > 1 and cw > 2.6: lo, hi = min(v), max(v); hi += hi == lo; sx, sw = x + 1.72, cw - 1.96; pt = [(sx + sw * i / (len(v) - 1), yy + .34 + .40 * (1 - (q - lo) / (hi - lo))) for i, q in enumerate(v)]; path(s, f['label'] + ' trend', pt, line=ln(HI if hot else 'a1', 100, 1.75), closed=False); rule(s, f['label'] + ' base', sx, yy + .80, sx + sw, yy + .80, 40); dot(s, f['label'] + ' now', *pt[-1], .10, HI if hot else 'a1')
    y = Y + math.ceil(n / nc) * (h1 + g); m = d['main']; H = 2.72; sheet(s, m['title'], X, y, W, H, r=.18); say(s, m['title'] + ' title', X + .24, y + .10, W - .5, .28, (m['title'], 13, 'ink', True), wrap=False); px, pw = X + .66, W - 1.24; c = len(m['cats']); fx = lambda i: px + (i + .5) * pw / c; i0 = m['mark']; ya, ha, yb, hb = y + .76, .92, y + 2.02, .40
    if i0 is not None: xm = fx(i0) - pw / c / 2; s.sp('After the change', xm, ya - .06, px + pw - xm, yb + hb - ya + .06, prst('rect'), grad([(0, 'a1', 8), (100, 'a1', 3)], 90)); long_ = X + .24 + tw(m['b'][0], 10.2, True) + tw('  ' + m['b'][1], 9.5) + .12 > xm; [rule(s, f'Change line {i + 1}', xm, p, xm, q, 90, 1) for i, (p, q) in enumerate(((ya - .24, yb - .25), (yb - .03, yb + hb)) if long_ else ((ya - .24, yb + hb),))]; say(s, 'Change text', xm + .07, ya - .27, 2.6, .20, (m['mark_text'], 10, 'ink', True), wrap=False)
    for (nm, un, v), yy, h, hi, stp, kind in ((m['a'][:3], ya, ha, m['ahi'], m['astep'], 'column'), (m['b'][:3], yb, hb, m['bhi'], m['bstep'], 'line')):
        t = 0
        while t <= hi + 1e-6: q = yy + h * (1 - t / hi); t < hi and rule(s, f'{nm} grid {t:g}', px, q, px + pw, q, 40 if t == 0 else 13); (kind == 'column' or t in (0, hi)) and say(s, f'{nm} grid {t:g} label', px - .48, q - .1, .42, .2, (f'{t:,g}', 9.2, 'soft'), al='r', wrap=False); t += stp
        gf = chart(s, nm, kind, px, yy, pw, h, m['cats'], [(nm, v)], axis=False, lo=0, hi=hi, gap=38); deck.pin(gf); s.text(f'{nm} name', X + .24, yy - .28 if kind == 'column' else yy - .24, 3, .20, [para([run(nm, 10.2, 'ink', True), run('  ' + un, 9.5, 'soft')])], 'ctr', wrap=False)
        if kind == 'line': spPr(gf.chart.plots[0].series[0]._element, stroke(HI, 2.25)); dot(s, f'{nm} now', fx(c - 1), yy + h * (1 - v[-1] / hi), .10, HI)
        say(s, f'{nm} now text', (fx(c - 1) + .09) if kind == 'line' else fx(c - 1) - .4, yy + h * (1 - v[-1] / hi) - (.12 if kind == 'line' else .22), .5 if kind == 'line' else .8, .22, (show(v[-1], dec(v)), 10.8, 'hi' if kind == 'line' else 'ink', True), al='l' if kind == 'line' else 'ctr', wrap=False)
    for i, q in enumerate(m['cats']): say(s, f'Period {q}', fx(i) - .3, yb + hb + .03, .6, .2, (q, 9.5, 'ink', i in (i0, c - 1)), al='ctr', wrap=False)
    y += H + g; q = d['bars']; r = d['ring']; w1 = 3.62; w2 = W - g - w1; H = max(1.86, .66 + .30 * len(q['cats'])); sheet(s, q['title'], X, y, w1, H, r=.16); mx = max(q['values']); say(s, q['title'] + ' title', X + .22, y + .10, w1 - .4, .42, (q['title'], fit(q['title'], 12.5, w1 - .44, 10, True), 'ink', True), (q['note'], 9.5, 'soft'), wrap=False); rh = (H - .68) / len(q['cats']); lw = min(1.75, max(tw(t, 10.5, i == 0) for i, t in enumerate(q['cats'])) + .12)
    for i, (t, v) in enumerate(zip(q['cats'], q['values'])): yy = y + .58 + i * rh; full = w1 - lw - .92; say(s, t, X + .22, yy, lw + .04, rh, (t, fit(t, 10.5, lw - .02, 8.5, i == 0), 'ink', i == 0), wrap=False); groove(s, f'{t} track', X + .26 + lw, yy + rh / 2 - .07, full, .14); slab(s, f'{t} bar', X + .26 + lw, yy + rh / 2 - .07, full * v / mx, .14, 'a1' if i == 0 else 'a2'); say(s, f'{t} value', X + w1 - .64, yy, .46, rh, (f'{v}%', 10.8, 'ink', i == 0), al='r', wrap=False)
    x = X + w1 + g; sheet(s, r['title'], x, y, w2, H, r=.16); say(s, r['title'] + ' title', x + .20, y + .10, w2 - .36, .42, (r['title'], fit(r['title'], 12.5, w2 - .4, 10, True), 'ink', True), (r['note'], 9.5, 'soft'), wrap=False); dd = min(1.16, H - .72); dy = y + .60; chart(s, r['title'], 'doughnut', x + .14, dy, dd, dd, r['cats'], [('Share', r['values'])]); s.text('Ring value', x + .14, dy + dd / 2 - .16, dd, .32, [para(big(f'{r["values"][0]}%', 15), 'ctr')], 'ctr'); rh = min(.32, (H - .68) / len(r['cats'])); y0 = dy + dd / 2 - rh * len(r['cats']) / 2
    for i, (t, v) in enumerate(zip(r['cats'], r['values'])): lx = x + .14 + dd + .12; yy = y0 + i * rh; s.sp(f'{t} key', lx, yy + rh / 2 - .09, .055, .18, prst('rect'), solid(SER[i])); lw = x + w2 - lx - .20; s.text(f'{t} share', lx + .11, yy, lw, rh, [para([run(f'{v}%', 10.5, 'ink', True), run('  ' + t, fit(t, 9.8, lw - .42, 8), 'soft')])], 'ctr', wrap=False)


def bridge(s, d):
    """The same steps as bars that run across, one row each."""
    it = d['steps']; n = len(it); good = {'down': -1, 'up': 1}.get(d['better'], 0); part = lambda v: abs(v) if v * good > 0 or not good else 0; gain = sum(part(v) for _, v, k, _ in it if k == 'step') or 1; dc = dec([q[1] for q in it]); hi = d['hi']; rh = min(.94, (TALL - .84) / n); H = .78 + rh * n + .10; sheet(s, 'Bridge', X, Y, W, H, r=.18); lw = 1.84; px, pw = X + lw + .12, W - lw - 1.02; fx = lambda v: px + pw * v / hi; say(s, 'Axis title', X + .22, Y + .10, 4.4, .26, (d['unit'], 11, 'ink', True), wrap=False); say(s, 'Share name', R - 1.0, Y + .10, .82, .26, ('Share of gain' if good else 'Share', 9.5, 'soft'), al='r', wrap=False); t = 0; skip = 1 + (hi / d['step'] > 8)
    k = 0
    while t <= hi + 1e-6: rule(s, f'Grid {t:g}', fx(t), Y + .62, fx(t), Y + H - .12, 45 if t == 0 else 13); k % skip == 0 and say(s, f'Grid {t:g} label', fx(t) - .25, Y + .40, .5, .2, (show(t, dec([d['step']])), 9.5, 'soft'), al='ctr', wrap=False); t = round(t + d['step'], 3); k += 1
    at = 0
    for i, (nm, v, kind, sub) in enumerate(it):
        y = Y + .70 + i * rh; a, b = (0, v) if kind == 'total' else (at + v, at) if v < 0 else (at, at + v); at = v if kind == 'total' else round(at + v, 4); hot = nm == d['focus']; bh = rh * .50; i and rule(s, f'{nm} rule', X + .22, y, R - .22, y, 14); say(s, nm, X + .22, y, lw - .14, rh, (nm, fit(nm, 12, lw - .18, 10, True), 'ink', True), (sub, fit(sub, 9.8, lw - .18, 9), 'soft')); by = y + (rh - bh) / 2; slab(s, nm + ' bar', fx(a), by, max(.035, fx(b) - fx(a)), bh, HI if hot else 'a1' if kind == 'total' else 'a2', .06)
        if i < n - 1: rule(s, f'{nm} carry', fx(at), by + bh, fx(at), by + rh, 80, .75)
        t = show(v, dc) if kind == 'total' else show(v, dc, True); z = 17 if hot or kind == 'total' else 13.5; w = tw(t, z) + .1; right = fx(b) + .07 + w < R - .74; s.text(nm + ' value', fx(b) + .07 if right else fx(a) - w - .05, by, w, bh, [para(big(t, z, 'hi' if hot else 'ink'), 'l' if right else 'r')], 'ctr', wrap=False)
        if kind == 'step' and part(v): say(s, nm + ' share', R - .72, y, .54, rh, (f'{100 * part(v) / gain:.0f}%', 12 if hot else 11, 'hi' if hot else 'ink', True), al='r', wrap=False)


def flowmap(s, d):
    C = d['cols']; tot = max(sum(q[1] for q in c['nodes']) for c in C); m = len(C); nw, g = .13, .24; hot = d.get('hot'); say_ = hot and d.get('hot_text'); H = 5.6; bh = H - .92; sheet(s, 'Flow', X, Y, W, H + (.44 if say_ else 0), r=.18); lw = min(1.22, max(tw(q[0], 11) for q in C[0]['nodes']) + .08); rw = min(1.36, max(tw(q[0], 11) for q in C[-1]['nodes']) + .08); x0, x1 = X + .24 + lw + .08, R - .24 - rw - .10 - nw; sc = (bh - g * (max(len(c['nodes']) for c in C) - 1)) / tot; pos = {}
    for j, c in enumerate(C):
        x = x0 + j * (x1 - x0) / (m - 1); hh = sum(q[1] for q in c['nodes']) * sc + g * (len(c['nodes']) - 1); y = Y + .62 + (bh - hh) / 2; al = 'l' if j == 0 else 'r' if j == m - 1 else 'ctr'; say(s, c['name'], X + .24 if j == 0 else R - 1.74 if j == m - 1 else x - .75 + nw / 2, Y + .14, 1.5, .28, (c['name'], 12, 'ink', True), al=al, wrap=False)
        for q in c['nodes']: pos[q[0]] = dict(x=x, y=y, h=q[1] * sc, out=y, inn=y, v=q[1], j=j, c=q[2]); y += q[1] * sc + g
    F = []
    for a, b, v in d['flows']: A, B = pos[a], pos[b]; h = v * sc; F.append((a, b, v, h, A['x'] + nw, B['x'], A['out'], B['inn'])); A['out'] += h; B['inn'] += h
    for a, b, v, h, xa, xb, ya, yb in sorted(F, key=lambda f: [f[0], f[1]] == hot): q = (xa + xb) / 2; ho = [a, b] == hot; c = pos[a]['c']; path(s, f'{a} to {b}: {v}', [(xa, ya), (q, ya, q, yb, xb, yb), (xb, yb + h), (q, yb + h, q, ya + h, xa, ya + h)], solid(HI, 34) if ho else grad([(0, c, 50 if c != 'a4' else 30), (50, c, 32 if c != 'a4' else 20), (100, c, 46 if c != 'a4' else 28)], 0), ln(HI, 100, 1) if ho else ln('a2', 30, .4))
    for a, b, v, h, xa, xb, ya, yb in F: h > .19 and say(s, f'{a} to {b} amount', xa + .07, ya + h / 2 - .1, .4, .2, (f'{v}', 10, 'hi' if [a, b] == hot else 'ink', True), wrap=False)
    for nm, q in pos.items():
        ho = hot and nm == hot[1]; slab(s, nm + ' bar', q['x'], q['y'], nw, q['h'], HI if ho else q['c'], .04); y = q['y'] + q['h'] / 2 - .27
        if q['j'] in (0, m - 1): L = q['j'] == 0; z = most(nm, 11, lw if L else rw, 2, 9.5, False); s.text(nm, X + .22 if L else q['x'] + nw + .10, y, lw + .04 if L else rw + .04, .54, [para(big(f'{q["v"]:g}', 21 if ho else 16, 'hi' if ho else 'ink'), 'r' if L else 'l', line=88), para(run(nm, z, 'ink', ho), 'r' if L else 'l', line=90)], 'ctr')
        else: w = tw(f'{q["v"]:g}  {nm}', 11, True) + .14; chip(s, nm + ' label', q['x'] + nw / 2 - w / 2, q['y'] - .23, w, .21, [para([run(f'{q["v"]:g}', 10.5, 'ink', True), run('  ' + nm, 10.5, 'ink')], 'ctr')])
    if say_: s.text('Finding', X + .24, Y + H - .06, W - .48, .36, [para([run(d['hot_text'][0], 13, 'hi', True), run('   ' + d['hot_text'][1], 11, 'soft')], 'ctr')], 'ctr', wrap=False)


def heat(s, d):
    """Many columns turn into rows, so every cell stays large enough to read."""
    V, rn, cn = d['values'], d['rows'], [str(c) for c in d['cols']]; pk = {tuple(p) for p in d['peaks']}; turn = len(cn) > 9; band_ = d['band']; k = d.get('scale', 1)
    if turn: V = [list(q) for q in zip(*V)]; rn, cn = cn, rn; pk = {(b, a) for a, b in pk}
    nR, nC = len(rn), len(cn); lw = max(tw(str(r), 11, True) for r in rn) + .18; bandw = 1.10 if band_ and turn else 0; tw_ = .98; hd = .46; x0 = X + .22 + bandw + lw; cw = (R - .22 - tw_ - x0) / nC; rh = min(.62, (TALL - hd - 1.05) / nR); y0 = Y + hd + .06; H = hd + rh * nR + .98; sheet(s, 'Heat', X, Y, W, H, r=.18); mx = max(map(max, V)); tot = sum(map(sum, V)); mr = max(map(sum, V)); ST = (12, 30, 52, 76, 100); cl = lambda v: ST[min(4, int(v / mx * 4.999))]
    for c, t in enumerate(cn): say(s, f'{t} head', x0 + c * cw - .1, Y + .12, cw + .2, hd - .14, (t, fit(t, 11.5, cw, 8.5, True), 'ink', True), al='ctr', wrap=False); q = 100 * sum(r[c] for r in V) / tot; say(s, f'{t} share', x0 + c * cw - .1, y0 + rh * nR + .06, cw + .2, .24, (f'{q:.0f}%', 10.5, 'ink', any(p[1] == c for p in pk)), al='ctr', wrap=False)
    say(s, 'Share title', X + .22, y0 + rh * nR + .06, bandw + lw - .06, .24, ('Share', 10, 'soft'), al='r' if bandw else 'l', wrap=False); say(s, 'All title', R - .22 - tw_ + .12, Y + .12, tw_ - .12, hd - .14, (d['all'], 10, 'soft'), wrap=False)
    for i, r in enumerate(rn):
        y = y0 + i * rh; ev = turn and band_ and band_[0] <= i <= band_[1]; say(s, f'{r} name', x0 - lw, y, lw - .08, rh, (r, min(11, rh * 46), 'ink', bool(ev) or any(p[0] == i for p in pk)), al='r', wrap=False); slab(s, f'{r} total', R - .22 - tw_ + .12, y + rh * .16, max(.03, (tw_ - .12) * sum(V[i]) / mr), rh * .68, 'a1' if ev or not turn else 'a2', .04)
        with s.group(f'{r} cells', x0, y, nC * cw, rh):
            for c in range(nC): p = (i, c) in pk; s.sp(f'{r} {cn[c]}, {V[i][c]}', x0 + c * cw + .012, y + .012, cw - .024, rh - .024, squircle(.035, min(cw, rh) - .024), solid(HI) if p else solid('a1', cl(V[i][c])), ln('FFFFFF', 80, .5), shadow(s.T['shadow'], 40, .08, .03) if p else '', paras=[para(run(f'{round(V[i][c] * k):,}', min(11, rh * 42), HINK, True), 'ctr')] if p else None, anchor='ctr')
    if bandw: ya, yb = y0 + band_[0] * rh, y0 + (band_[1] + 1) * rh; bx = X + .22 + bandw - .06; [rule(s, f'Band line {i}', *q, 100, 1.25, c='a1') for i, q in enumerate(((bx, ya + .02, bx, yb - .02), (bx, ya + .02, bx + .08, ya + .02), (bx, yb - .02, bx + .08, yb - .02)))]; say(s, 'Band text', X + .22, (ya + yb) / 2 - .5, bandw - .16, 1.0, (d['band_text'][0], 12, 'ink', True), (d['band_text'][1], 9.8, 'soft'), al='r')
    y = Y + H - .42; lx = X + .22; a, b = d['ends']; say(s, 'Key title', lx, y, tw(a, 10) + .1, .24, (a, 10, 'soft'), wrap=False); lx += tw(a, 10) + .14; [s.sp(f'Key {i + 1}', lx + i * .27, y + .06, .25, .12, prst('rect'), solid('a1', q)) for i, q in enumerate(ST)]; lx += 1.42; say(s, 'Key end', lx, y, tw(b, 10) + .1, .24, (b, 10, 'soft'), wrap=False); lx += tw(b, 10) + .34; s.sp('Peak key', lx, y + .06, .25, .12, prst('rect'), solid(HI)); say(s, 'Peak key text', lx + .32, y, R - lx - .4, .24, (d['peak_text'], fit(d['peak_text'], 10, R - lx - .5, 8.5), 'ink'), wrap=False)


def funnel(s, d):
    it = d['steps']; n = len(it); mx = it[0][1]; rh = min(1.28, (TALL - .60) / n); H = .52 + rh * n + .08; sheet(s, 'Steps', X, Y, W, H, r=.18); lw = 1.50; x0, full = X + lw + .12, W - lw - 1.02; say(s, 'Head 1', X + .22, Y + .12, 1.4, .26, ('Step', 10.5, 'soft'), wrap=False); say(s, 'Head 2', x0, Y + .12, 3, .26, (f'{d["who"]} who reach it', 10.5, 'soft'), wrap=False); say(s, 'Head 3', R - 1.0, Y + .12, .80, .26, ('Go on', 10.5, 'soft'), al='r', wrap=False)
    for i, (nm, v, sub) in enumerate(it):
        y = Y + .46 + i * rh; nxt = it[i + 1][1] if i < n - 1 else v; lost = v - nxt; w = full * v / mx; q = full * lost / mx; hot = i == d['focus']; bh = rh * .42; by = y + .14; ty = by + bh + .05; rule(s, f'{nm} rule', X + .22, y, R - .22, y, 28); say(s, nm, X + .22, y + .04, lw - .12, rh - .08, (nm, most(nm, 12.5, lw - .16, 2, 10), 'ink', True), (sub, 9.8, 'soft')); groove(s, f'{nm} start', x0, by, full, bh, .06); slab(s, f'{nm} go on', x0, by, w - q, bh, 'a1', .06); s.text(f'{nm} people', x0 + .13, by, 1.5, bh, [para(big(f'{v:,}', 18, 'FFFFFF'))], 'ctr', wrap=False)
        if lost: slab(s, f'{nm} leave', x0 + w - q + .01, by, max(.02, q - .01), bh, HI if hot else 'a4', .04, 1 if hot else .5, 100 if hot else 70); i and say(s, f'{nm} of start', x0, ty, 2.2, .22, (f'{100 * v / mx:.0f}% of the start', 9.8, 'soft'), wrap=False); say(s, f'{nm} leave text', x0 + full - 2.0, ty, 2.0, .22, (f'{lost:,} leave here', 11 if hot else 10, 'hi' if hot else 'ink', hot), al='r', wrap=False); say(s, f'{nm} rate', R - .90, by, .70, bh, (f'{100 * nxt / v:.0f}%', 12.5, 'hi' if hot else 'ink', True), al='r', wrap=False)
        else: say(s, f'{nm} end', x0, ty, full, .22, (f'{100 * v / mx:.0f} of every 100 finish', 10.2, 'ink'), wrap=False)


def matrix(s, d):
    C, Q = d['cols'], d['rows']; n = len(C); lw = 1.84 if n > 3 else 2.1; cw = (W - lw - .12) / n; hh = .72; rh = min(1.30, (TALL - hh - .1) / len(Q)); H = hh + rh * len(Q) + .10; sheet(s, 'Options', X, Y, W, H, r=.18)
    for j, (a, b) in enumerate(C): say(s, a + ' column', X + lw + j * cw, Y + .08, cw - .10, hh - .10, (a, most(a, 11.2, cw - .12, 2, 9), 'ink', True), (b if rows(b, 9, False, cw - .12) * .13 + rows(a, 11, True, cw - .12) * .17 < hh - .08 else '', 9, 'soft'))
    for i, r in enumerate(Q):
        y = Y + hh + i * rh; p = r.get('pick')
        if p: s.sp('Best row', X + .08, y + .05, W - .16, rh - .10, squircle(.10, rh - .1), solid(lt('a2', 16)), eff=cast(s, 1.2)); s.sp('Best row edge', X + .08, y + .05, W - .16, rh - .10, squircle(.10, rh - .1, .012), solid(HI))
        elif not (i and Q[i - 1].get('pick')): rule(s, f'Row rule {i}', X + .20, y, R - .20, y, 26)
        lens(s, r['name'], X + .20, y + rh / 2 - .15, .30, r['icon'], c='a3' if p else 'a1'); s.text(r['name'], X + .62, y, lw - .68, rh, [para(run(r['name'], most(r['name'], 12.5, lw - .72, 2, 10), 'ink', True), line=92)] + ([para(run('Best choice', 10, 'hi', True), line=94)] if p else []) + [para(run(r['how'], 9.5, 'soft'), line=94)], 'ctr')
        for j, v in enumerate(r['cells']):
            x = X + lw + j * cw; b = cw - .24
            if isinstance(v, list): say(s, f'{r["name"]}, {C[j][0]}', x, y + rh / 2 - .28, cw - .08, .28, (v[0], fit(str(v[0]), 11.5, cw - .12, 9), 'ink', bool(p)), wrap=False); groove(s, f'{r["name"]}, {C[j][0]} scale', x, y + rh / 2 + .05, b, .10); slab(s, f'{r["name"]}, {C[j][0]} bar', x, y + rh / 2 + .05, max(.03, b * v[1]), .10, HI if p else 'a1')
            else: say(s, f'{r["name"]}, {C[j][0]}', x, y, cw - .12, rh, (v, 10.8, 'ink', bool(p)))


def plan(s, d):
    """The row names stand above their bars, so the months get the whole width."""
    P, Q = d['periods'], d['rows']; n = len(P); x0, pw = X + .20, (W - .40) / n; hh = .50; rh = min(1.30, (TALL - hh - .1) / len(Q)); H = hh + rh * len(Q) + .12; sheet(s, 'Plan', X, Y, W, H, r=.18); flags = []; px = lambda v: x0 + v * pw; pos = {}; M = deck.MONTHS; ok = all(p in M for p in P); ML = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    def day(v, e=0): return '' if not ok else f'{ML[M.index(P[int(v) - 1])]} {P[int(v) - 1][:3]}' if e and abs(v - round(v)) < 1e-6 else f'{max(1, round((v - int(v)) * ML[M.index(P[min(n - 1, int(v))])]) + (0 if e else 1))} {P[min(n - 1, int(v))][:3]}'
    for j, p in enumerate(P): say(s, p, px(j) + .06, Y + .08, pw - .08, .32, (p, fit(p, 11.5, pw - .10, 9, True) if tw(p, 9, True) < pw - .08 else 9, 'ink', True), wrap=False); rule(s, f'{p} line', px(j), Y + .14, px(j), Y + H - .12, 24); [rule(s, f'{p} week {q}', px(j + q / 4), Y + hh - .08, px(j + q / 4), Y + hh, 40) for q in range(4)]
    v = d.get('today')
    if v is not None: rule(s, 'Today', px(v), Y + .40, px(v), Y + H - .12, 100, 1.25); s.sp('Today flag', px(v) - .26, Y + .33, .52, .19, squircle(.05, .19), solid('ink'), paras=[para(run('Today', 9.2, 'paper', True), 'ctr')], anchor='ctr')
    for i, r in enumerate(Q):
        y = Y + hh + i * rh; rule(s, f'Row rule {i + 1}', x0, y, R - .20, y, 34); s.icon(r['name'] + ' icon', x0 + .02, y + .09, .18, r['icon'], 'a1'); w = tw(r['name'], 11.5, True) + tw(r['owner'], 10) + .5; s.sp(r['name'] + ' plate', x0 + .24, y + .05, w - .06, .25, prst('rect'), solid('paper', 82)); s.text(r['name'] + ' row', x0 + .28, y + .04, w, .27, [para([run(r['name'], 11.5, 'ink', True), run('   ' + r['owner'], 10, 'soft')])], 'ctr', wrap=False); by = y + .36; bh = min(.46, rh - .46)
        for a, b, t, st in r['bars']:
            x, w = px(a), (b - a) * pw; pos[t] = deck.bar(s, f'{r["name"]}: {t}', x, by, w, bh, t, st in ('crit', 'done'), f'{day(a)} to {day(b, 1)}' if ok and bh > .38 else '')
            if st == 'done': s.icon(f'{t} done', x + w - .23, by + .10, .15, 'check', 'FFFFFF')
        for g, t in r['gates']: ho = t == d.get('focus'); q = .28 if ho else .22; x, yy = px(g), by + bh / 2; s.sp(f'Gate: {t}', x - q / 2, yy - q / 2, q, q, prst('diamond'), solid(HI if ho else 'a1'), ln('FFFFFF', 80, .75), shadow(s.T['shadow'], 50, .10, .04)); pos[t] = (s.id, x - q / 2, yy - q / 2, q, q); z = 11.5 if ho else 11; w = tw(t, z, True) + tw('  ' + day(g), 9.2) + .14; far = x + q / 2 + .06 + w > R - .14; goes = any(a == t for a, _ in d['needs']); cx, cy = (min(x - w / 2, R - .30 - w), yy + bh / 2 + .05) if far else (x + q / 2 + .06, yy - .36 if goes else yy - .12); flags.append((f'{t} label', cx, cy, w, .24, [para([run(t, z, 'hi' if ho else 'ink', True), run('  ' + day(g), 9.2, 'soft')], 'ctr')]))
    for a, b in sorted(d['needs'], key=lambda q: list(q) in d['critical']): A, B = pos[a], pos[b]; cr = [a, b] in d['critical']; gap = B[1] - A[1] - A[3]; same = abs(A[2] + A[4] / 2 - B[2] - B[4] / 2) < .02; other = [v[1:] for k, v in pos.items() if k not in (a, b)] + [f[1:5] for f in flags]; can = ([((3, 1), z) for z in (50, 25, 75)] if same or gap > .14 else []) + ([((3, 0), 50)] if B[1] + B[3] / 2 > A[1] + A[3] + .05 else []) + ([((2, 1), 50)] if B[1] > A[1] + A[3] / 2 + .1 else []) + [((2, 0), z) for z in (50, 35, 20, 12, 70, 85)]; sd, bend = next((q for q in can if not any(meets(way(A, B, *q), v, -.04) for v in other)), can[0]); wire(s, f'{b} needs {a}', A, B, sd, 'a1' if cr else 'ink', 100 if cr else 75, 1.75 if cr else 1, bend=bend)

    for f in flags: chip(s, *f)


def risk(s, d):
    Q = d['risks']; n = 5; H = 3.90; lh = min(.96, (TALL - H - .2) / len(Q)); sheet(s, 'Map', X, Y, W, H, r=.18); gx, gy = X + .98, Y + .22; cw, ch = (W - 1.20) / n, (H - .82) / n; Lk = ['Rare', 'Unlikely', 'Possible', 'Likely', 'Certain']; Im = ['Severe', 'High', 'Medium', 'Low', 'Slight']; xy = lambda a, b: (gx + (a + .5) * cw, gy + (4 - b + .5) * ch); ways = [(xy(r['p'], r['i']), xy(*r['to'])) for r in Q]
    for i in range(n):
        for j in range(n): v = (j + 1) * (n - i); q = 7 if v < 5 else 17 if v < 10 else 30 if v < 15 else 42; s.sp(f'{Im[i]}, {Lk[j]}', gx + j * cw + .012, gy + i * ch + .012, cw - .024, ch - .024, squircle(.05, ch - .024), solid('a1', q), ln('FFFFFF', 85, .75)); x_, y_ = gx + j * cw, gy + i * ch; al, yy = next(((c, d) for c, d in (('r', ch - .22), ('l', .04), ('r', .04), ('l', ch - .22)) if not any(cross(w_, (x_ + (cw - .36 if c == 'r' else .04), y_ + d, .32, .18)) for w_ in ways)), ('r', ch - .22)); say(s, f'{Im[i]}, {Lk[j]} score', x_ + .09, y_ + yy, cw - .18, .18, (v, 9, 'ink'), al=al, wrap=False)
        say(s, f'{Im[i]} label', X + .16, gy + i * ch, .74, ch, (Im[i], 10.5, 'ink'), al='r', wrap=False); say(s, f'{Lk[i]} label', gx + i * cw, gy + n * ch + .04, cw, .22, (Lk[i], 10.5, 'ink'), al='ctr', wrap=False)
    say(s, 'Axis', gx, gy + n * ch + .26, n * cw, .22, ('How likely', 10.5, 'ink', True), al='ctr', wrap=False); say(s, 'Harm axis', X + .16, gy - .16, .74, .18, ('How bad', 9.5, 'ink', True), al='r', wrap=False); ed = [next((i for i in range(n) if (j + 1) * (n - i) < 15), n) for j in range(n)]; P = [q for j, i in enumerate(ed) if i for q in ((gx + j * cw, gy + i * ch), (gx + (j + 1) * cw, gy + i * ch))]; P and path(s, 'The line', [(P[0][0], gy)] + P, line=ln('ink', 100, 1.75), closed=False); d['line_text'] and say(s, 'The line text', gx + .06, gy + .02, 2.0, .22, (d['line_text'], 10, 'ink', True), wrap=False)
    for q, (a, b) in enumerate(ways): a != b and s.arrow(f'{Q[q]["name"]} plan', *a, *b, HI if q == 0 else 'ink', 100, 1.5 if q == 0 else 1.1, 'sysDash')
    for q, (a, b) in enumerate(ways): disc(s, Q[q]['name'] + ' now', *a, q + 1, .32 if q == 0 else .27, q == 0, 11.5)
    y0 = Y + H + .20; sheet(s, 'List', X, y0, W, lh * len(Q), r=.18)
    for q, r in enumerate(Q): y = y0 + q * lh; q and rule(s, f'List rule {q}', X + .22, y, R - .22, y, 28); disc(s, r['name'] + ' number', X + .40, y + lh / 2, q + 1, .28, q == 0, 11.5); w = W - 2.36; say(s, r['name'], X + .72, y, w, lh, (r['name'], fit(r['name'], 12.5, w, 10.5, True), 'hi' if q == 0 else 'ink', True), (r['do'], most(r['do'], 10.8, w - .02, 2, 9.5, False), 'ink')); say(s, r['name'] + ' owner', R - 1.52, y, 1.32, lh, (r['owner'], 10.8, 'ink', True), (r['when'], 10, 'soft'), al='r')


# ------------------------------------------------------------------ people
def phones(s, d):
    P = d['phones']; n = len(P); hot = d['focus']; two = n <= 4; nc = min(n, 2 if two else 3); nr = math.ceil(n / nc); w = 1.60; h = min(w / .485, (TALL - (0 if two else .62) * nr - .28 * (nr - 1)) / nr); w = h * .485; cw = W / nc; pitch = h + .28 + (0 if two else .62); B = []
    for i, p in enumerate(P): c, r = i % nc, i // nc; x = X + c * cw + (.10 if two else (cw - w) / 2); B.append(phone(s, p['name'], x, Y + r * pitch, w, h, p['screen'], p.get('tap'), seed=len(d['title']) * 31 + i))
    for i, p in enumerate(P):
        body = B[i][0]; ho = i == hot; feel = p.get('feel'); L = [para(run(p['name'], most(p['name'], 14, cw - w - .42 if two else cw - .6, 2, 11), 'hi' if ho else 'ink', True), line=92, after=2)] + ([para(run(p['sub'], 11, 'soft'), line=98, after=2)] if p.get('sub') else []) + ([para(run(p['time'], 11.5, 'ink', True), after=2)] if p.get('time') else [])
        if two:
            x = body[1] + w + .22; tw0 = cw - w - .36; disc(s, f'Step {i + 1} number', x + .15, body[2] + .34, i + 1, .28, ho, 11.5); s.text(f'Step {i + 1} words', x, body[2] + .62, tw0, 1.25, L)
            if feel is not None and 'feel' in p: ty = B[i][1][2] + B[i][1][4] / 2 - body[2]; yy = body[2] + (1.72 if ty > 2.55 or i >= n - 1 or ho and ty > 2.4 else h - .98); say(s, f'Step {i + 1} feeling', x, yy, tw0, .20, ('How it feels', 9.5, 'soft'), wrap=False); five(s, f'Step {i + 1} feeling', x + .01, yy + .32, feel, ho); p.get('says') and say(s, f'Step {i + 1} says', x, yy + .43, tw0, .42, (p['says'], 10.5, 'hi' if ho else 'ink', ho), at='t')
        else: cx = body[1] + w / 2; disc(s, f'Step {i + 1} number', cx - cw / 2 + .30, body[2] + h + .22, i + 1, .25, ho, 10.5); s.text(f'Step {i + 1} words', cx - cw / 2 + .52, body[2] + h + .08, cw - .6, .56, L[:2])
    for i in range(n - 1):
        a, b = B[i][1], B[i + 1][0]; ho = i == hot; c = HI if ho else 'a1'; t = P[i].get('does', '')
        if i // nc == (i + 1) // nc: x1 = a[1] + a[3]; y1 = a[2] + a[4] / 2; x2 = b[1]; s.arrow(f'Tap {i + 1}', max(x1, B[i][0][1] + w + .03), y1, x2 - .03, y1, c, 100, 1.75); t and two and say(s, f'Tap {i + 1} words', B[i][0][1] + w + .10, y1 - .26, x2 - B[i][0][1] - w - .2, .22, (t, fit(t, 10.5, x2 - B[i][0][1] - w - .22, 9, True), 'hi' if ho else 'ink', True), wrap=False)
        else: xa = B[i][0][1] + w / 2; ya = B[i][0][2] + h + (0 if two else .62); xb = b[1] + w / 2; ym = ya + .13; [rule(s, f'Tap {i + 1} way {q}', *z, 100, 1.75, c=c) for q, z in enumerate(((xa, ya + .02, xa, ym), (xa, ym, xb, ym)))]; s.arrow(f'Tap {i + 1}', xb, ym, xb, b[2] - .01, c, 100, 1.75); t and chip(s, f'Tap {i + 1} words', (xa + xb) / 2 - tw(t, 10.5, True) / 2 - .1, ym - .115, tw(t, 10.5, True) + .2, .23, [para(run(t, 10.5, 'hi' if ho else 'ink', True), 'ctr')])


def journey(s, d):
    """Stages run down the page. What happens stands beside each one."""
    S, Q = d['stages'], d['rows']; n = len(S); p = d.get('person') or {}; hot = d['focus']; pd = .62 if p else 0
    if p: lens(s, 'Person', X + .06, Y + .06, .38, p.get('icon', 'user-circle')); s.text('Person name', X + .60, Y, W - .7, .50, [para([run(p.get('name', ''), 13, 'ink', True), run('    ' + p.get('goal', ''), 11, 'soft')])], 'ctr')
    y0 = Y + pd; hd = .74; lw = 1.22; w = [1.0 for r in Q]; tot = W - lw - .30; w = [tot * q / sum(w) for q in w]; xs = [X + lw + .20 + sum(w[:j]) for j in range(len(Q))]; z = 10.5 if len(Q) < 5 else 9.8
    need = max([rows(c[1] if isinstance(c, list) else c, z, False, w[j] - .16) * .168 + (.26 if r['kind'] == 'touch' else 0) for j, r in enumerate(Q) for c in r.get('cells', []) if c] or [.5]) + .22; rh = max(.80, min(need, (TALL - pd - hd - .16) / n)); rh = max(rh, min(1.12, (TALL - pd - hd - .16) / n)); H = hd + rh * n + .12; sheet(s, 'Map', X, y0, W, H, r=.18)
    if hot is not None: s.sp('Focus row', X + .08, y0 + hd + hot * rh + .03, W - .16, rh - .06, squircle(.10, rh), solid(HI, 9), ln(HI, 70, 1))
    for j, r in enumerate(Q): s.icon(r['name'] + ' icon', xs[j], y0 + .12, .19, r['icon'], 'a1'); say(s, r['name'] + ' column', xs[j], y0 + .33, w[j] - .04, .38, (r['name'], most(r['name'], 11, w[j] - .06, 2, 9), 'ink', True), at='t')
    T = []
    for i, g in enumerate(S):
        y = y0 + hd + i * rh; rule(s, f'{g["name"]} rule', X + .18, y, R - .18, y, 26); h = min(.70, rh - .22); T.append(card(s, g['name'], X + .16, y + (rh - h) / 2, lw - .06, h, 'hot' if i == hot else 'task', '', None, i + 1, g.get('time', ''), sz=11.5))
        for j, r in enumerate(Q):
            if r['kind'] == 'feel': continue
            c = r['cells'][i]
            if not c: continue
            c = c if isinstance(c, list) else ['', c]; ic = c[0] if r['kind'] == 'touch' else ''; ho = i == hot; yy = y + .05
            if ic: b = rows(c[1], z, False, w[j] - .14) * .165; top = y + (rh - b - .26) / 2; s.icon(f'{r["name"]} {i + 1} icon', xs[j], top, .19, ic, HI if ho else 'a1'); say(s, f'{r["name"]} {i + 1}', xs[j], top + .23, w[j] - .12, b + .06, (c[1], z), at='t')
            else: say(s, f'{r["name"]} {i + 1}', xs[j], yy, w[j] - .12, rh - .10, (c[1], z, 'ink', ho and r['kind'] == 'fix'))
    for i in range(n - 1): wire(s, f'Stage {i + 1} to {i + 2}', T[i], T[i + 1], (2, 0), 'a1', 100, 1.25)
    for j, r in enumerate(Q):
        if r['kind'] != 'feel': continue
        for i, (v, q) in enumerate(zip(r['values'], r.get('says', [''] * n))):
            ho = i == hot; zz = most(q, 10, w[j] - .06, 2, 8.8, ho); th = .165 * rows(q, zz, ho, w[j] - .06) if q else 0; top = y0 + hd + (i + .5) * rh - (.22 + th) / 2; five(s, f'Feeling {i + 1}', xs[j], top + .07, v, ho, .11, .155); q and s.text(f'Feeling {i + 1} words', xs[j], top + .19, w[j] - .02, th + .06, [para(run(q, zz, 'hi' if ho else 'ink', ho), line=90)])


# ------------------------------------------------------------------ the free page
LEAST = dict(scene=4.2, mesh=2.6, svg=3.2, chart=2.9, code=3.8, items=2.4, steps=2.4, bars=2.4, words=1.9, number=1.9, box=1.40, phone=1.55, image=1.7, sketch=1.9, shape=1.4)
SEE = ('scene', 'mesh', 'svg', 'image', 'shape')
def cut(P, ax):
    """Split parts where a clear line runs between them."""
    P = sorted(P, key=lambda q: q['at'][ax]); G, end = [], None
    for q in P:
        a, b = q['at'][ax], q['at'][ax] + q['at'][ax + 2]
        if end is None or a >= end - .12: G.append([q]); end = b
        else: G[-1].append(q); end = max(end, b)
    return G
def sig(t): return t['kind'] if isinstance(t, dict) else (t[0], *(map(sig, t[1])))
def flat(t):
    """Rows of the same cells are one list of cells, so they can wrap to a new number of columns."""
    if isinstance(t, dict) or t[0] == 'pile': return t
    K = [flat(k) for k in t[1]]
    if t[0] == 1 and len(K) > 1 and all(not isinstance(k, dict) and k[0] == 0 for k in K) and len({sig(q) for k in K for q in k[1]}) == 1: return (0, [q for k in K for q in k[1]])
    return (t[0], K)
def tree(P, ax=1):
    if len(P) == 1: return P[0]
    for a in (ax, 1 - ax):
        G = cut(P, a)
        if len(G) > 1:
            K, i = [], 0
            while i < len(G):                                # a row of pictures and the row of captions under it are cells
                A, B = G[i], G[i + 1] if i + 1 < len(G) else []; by = lambda z: sorted(z, key=lambda q: q['at'][0])
                if a == 1 and len(A) > 1 and len(A) == len(B) and all(q['kind'] in SEE for q in A) and all(q['kind'] == 'words' for q in B): K.append((0, [(1, [u, v]) for u, v in zip(by(A), by(B))])); i += 2
                else: K.append(tree(A, 1 - a)); i += 1
            return (a, K)
    see = [q for q in P if q['kind'] in SEE and q['kind'] != 'shape']; rest = [q for q in P if q['kind'] not in SEE + ('words', 'phone')]
    if see and rest: m = max(see, key=lambda q: q['at'][2] * q['at'][3]); return (1, [m, tree([q for q in P if q is not m], 0)])      # a picture with panels over it: the picture first, the panels under it
    return ('pile', P)
def parts(t): return [t] if isinstance(t, dict) else t[1] if t[0] == 'pile' else [q for k in t[1] for q in parts(k)]
def box_(t): P = parts(t); a, b = min(q['at'][0] for q in P), min(q['at'][1] for q in P); return a, b, max(q['at'][0] + q['at'][2] for q in P) - a, max(q['at'][1] + q['at'][3] for q in P) - b
def combo_(s, d):
    nc, nr = d['grid']; ux, uy = 12.25 / nc, 5.38 / nr; T = flat(tree(d['parts'])); g = .18; GROW = [1.0]; SQ = [1.0]; pos = {}; name = {id(q): combo.name_of(q, i) for i, q in enumerate(d['parts'], 1)}
    def one(q):
        k = q['kind']; m = 2.6 if k == 'scene' and q.get('name') else LEAST[k]
        if k in SEE and k not in ('image', 'shape'): m = min(m, max(2.0, q['at'][2] * ux * .8))        # what was small on the slide may stay small
        if k == 'items': m = max(m, min(3.4, max(tw(str(z[0]), 12) + (tw(str(z[1]), 13, True) if len(z) > 1 and z[1] else 0) for z in ([z] if isinstance(z, str) else z for z in q['items'])) + 1.0))
        if k == 'steps' and len(q['items']) > 5: m = max(m, min(3.2, max(tw(z[0], 13.5, True) + (tw(z[1], 12) + .1 if len(z) > 1 else 0) for z in q['items'] if not isinstance(z, str)) + 1.0)) / min(GROW[0], 1.3)
        if k == 'box': m = max(m, min(2.9, max(tw(q.get('sub', ''), 10.5) + .30, tw(' '.join(map(str, q['foot'])), 12, True) + .34 if q.get('foot') else 0)))
        return m * (GROW[0] if k in ('image', 'scene', 'mesh', 'svg', 'chart', 'sketch') else min(GROW[0], 1.3) if k in ('items', 'steps', 'bars') else 1)
    def ratio(q):
        from PIL import Image; a, b = Image.open(q['path']).size; return a / b
    def pic(k): return k if isinstance(k, dict) and k['kind'] == 'image' else pic(k[1][0]) if not isinstance(k, dict) and k[0] == 1 and len(k[1]) == 2 and isinstance(k[1][1], dict) and k[1][1]['kind'] == 'words' else None
    def alike(K): return len(K) > 2 and len({sig(k) for k in K}) == 1
    def least(t): return one(t) if isinstance(t, dict) else box_(t)[2] * ux * .62 * min(GROW[0], 1.5) if t[0] == 'pile' else max(map(least, t[1])) if t[0] == 1 else max(map(least, t[1])) * 2 + g if len(t[1]) > 3 and alike(t[1]) else sum(map(least, t[1])) + g * (len(t[1]) - 1)
    def sets(K, w):
        """Columns that fit stay side by side. The rest wrap to the next row."""
        L = [min(least(k), w) for k in K]
        if sum(L) + g * (len(K) - 1) <= w: return [K]
        same = len({sig(k) for k in K}) == 1 and len(K) > 2; can = [c for c in range(1, len(K) + 1) if max(L) * c + g * (c - 1) <= w] if same else [1]; even = [c for c in can if len(K) % c == 0]; best = max(even) if max(even) > 1 else max(can)
        if same: return [K[i:i + best] for i in range(0, len(K), best)]
        U = []                                               # neighbours of one kind stay together
        for k in K: U[-1].append(k) if U and sig(U[-1][0]) == sig(k) else U.append([k])
        wide = lambda z: sum(min(least(q), w) for q in z) + g * (len(z) - 1); U = [v for u in U for v in ([u] if wide(u) <= w else [[k] for k in u])]; out, cur = [], []
        for u in U:
            if cur and wide(cur + u) > w: out.append(cur); cur = []
            cur = cur + u
        return out + [cur]
    def share(K, w):
        L = [least(k) for k in K]; O = [box_(k)[2] for k in K]
        if all(pic(k) for k in K): O = [ratio(pic(k)) for k in K]; L = [0] * len(K)      # pictures in a row share one height
        free = w - g * (len(K) - 1); W_ = [free * o / sum(O) for o in O]
        if any(a < l for a, l in zip(W_, L)): ex = free - sum(L); W_ = [l + ex * o / sum(O) for l, o in zip(L, O)]
        return W_
    def across(q, w): R = [r if isinstance(r, (list, tuple)) else [r] for r in q['items']]; c = (w - .44) / len(R) - .16; return w > 5 and len(R) < 6 and q.get('across') is not False and all(tw(r[0], 14, True) < c and (len(r) < 2 or rows(r[1], 12, False, c) < 3) for r in R)
    def tall(t, w):
        if not isinstance(t, dict):
            if t[0] == 'pile': a = box_(t); f = w / (a[2] * ux); return a[3] * uy * (max(f, .8) if any(q['kind'] not in SEE for q in t[1]) else f)
            if t[0] == 1: return sum(tall(k, w) for k in t[1]) + g * (len(t[1]) - 1)
            return sum(max(tall(k, q) for k, q in zip(K, share(K, w))) for K in sets(t[1], w)) + g * (len(sets(t[1], w)) - 1)
        q, k = t, t['kind']; wo, ho = q['at'][2] * ux - .16, q['at'][3] * uy - .16; top = (.46 if q.get('name') else .16) + (.20 if q.get('sub') else 0) + .16; n = len(q.get('items', [])) or 1
        if k == 'image': return min(w / ratio(q), 4.6)
        if k == 'svg' and (vb := re.search(r'viewBox=["\']\s*([-\d.]+)[\s,]+([-\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)', q.get('code') or open(q['path'], encoding='utf-8').read(4000))): return SQ[0] * min(w * float(vb[4]) / float(vb[3]) + (top if q.get('name') and q.get('frame') else 0), 3.9)
        if k in ('scene', 'mesh', 'svg'): f = 1.45 if q.get('lay') == 'row' else 1; return SQ[0] * (ho * f * w / wo if w < wo else min(ho * w / wo, ho * 1.1, 3.9 if SQ[0] <= 1 else 3.2))
        if k == 'phone': u = min(w, 1.9); return max(u / .485, sum(line_(z, u - .34) for z in q['screen']) + .56)
        if k == 'box': return min(1.25, max(1.02 if q.get('foot') or q.get('meta') else .66, ho * min(1, SQ[0])))
        if k == 'words': z = q.get('text_size', 15); return max(.3, (q.get('size', 28) * .0195 * rows(q['name'], q.get('size', 28), False, w) if q.get('name') else 0) + sum(rows(l.replace('**', ''), z, False, w) for l in str(q.get('text', '')).split('\n') if l) * z * .0195 + .08)
        if k == 'number': return .62 + max(.88 * min(1, max(SQ[0], .8)), .60 * (rows(q['sub'], 12.5, False, w - .46) if q.get('sub') else 1))
        if k == 'items': return top + n * .46
        if k == 'bars': return top + n * .52 * min(1, max(SQ[0], .94))
        if k == 'steps': return top + ((1.16 if any(isinstance(r, (list, tuple)) and len(r) > 1 and rows(r[1], 12, False, (w - .44) / len(q['items']) - .18) > 1 for r in q['items']) else .98) if across(q, w) else n * (.44 if w > 4.2 or n > 5 else max(.45 + .185 * rows(r[1], 12, False, w - .94) if isinstance(r, list) and len(r) > 1 else .44 for r in q['items'])))
        if k == 'code': L = q['text'].rstrip('\n').split('\n'); z = min(q.get('size', 12), 12, (w - .44) * 72 / (max(map(len, L)) * .612)); return len(L) * z * 1.24 / 72 + .30 + (.38 if q.get('title') else 0)
        if k == 'shape': return max(.6, min(ho * max(1, min(1.5, wo / w)), 2.4))
        return min(ho, max(2.0, w * .56)) * min(1, SQ[0])
    def put(t, x, y, w, h):
        if isinstance(t, dict):
            s.tree = s.root; s.plated = False; q = dict(t); (q['kind'] == 'words') and q.update(size=min(q.get('size', 28), 24), text_size=min(q.get('text_size', 15), 13)); q['kind'] == 'steps' and q.update(across=across(q, w)); q['kind'] == 'box' and q.update(size=min(q.get('size', 14), 12.5)); q['kind'] == 'shape' and q.get('text') and w < 2.2 and q.get('draw') in ('drop', 'heart', 'star', 'shield') and q.update(size=min(q.get('size', 18), 11.5)); q['kind'] == 'code' and q.update(size=min(q.get('size', 12), 12));
            i0 = len(s.root); got = combo.PARTS[q['kind']](s, q, x, y, w, h, name[id(t)]); s.tree = s.root
            if q['kind'] == 'scene' and not q.get('name') and q.get('lay') != 'row':      # a scene is fitted by its outer box; measure what is really there and draw it as large as the place allows
                bb = [(int(o.get('x')), int(o.get('y')), int(o.get('x')) + int(e.get('cx')), int(o.get('y')) + int(e.get('cy'))) for g_ in s.root[i0:] for f in g_.iter('{*}sp') if 'shadow' not in f.find('.//{*}cNvPr').get('name') for u in f.iterfind('{*}spPr/{*}xfrm') for o, e in [(u.find('{*}off'), u.find('{*}ext'))]]; a_, b_, c_, d_ = [v / 914400 for v in (min(q[0] for q in bb), min(q[1] for q in bb), max(q[2] for q in bb), max(q[3] for q in bb))]; f = min(w / (c_ - a_), h / (d_ - b_)) * .97
                if f > 1.08: [s.root.remove(e) for e in list(s.root[i0:])]; mx, my = (a_ + c_) / 2, (b_ + d_) / 2; got = combo.PARTS['scene'](s, q, x + w / 2 - (mx - x) * f, y + h / 2 - (my - y) * f, w * f, h * f, name[id(t)])
            s.tree = s.root; got or s.sp(name[id(t)] + ' anchor', x, y, w, h, prst('rect')); pos[t['id']] = got or (s.id, x, y, w, h); return
        if t[0] == 'pile':
            a = box_(t); fx, fy = w / a[2], h / a[3]
            for q in t[1]: c = q['at']; put(q, x + (c[0] - a[0]) * fx, y + (c[1] - a[1]) * fy, c[2] * fx - .02, c[3] * fy - .02)
        elif t[0] == 1:
            H = [tall(k, w) for k in t[1]]; ex = max(0, h - sum(H) - g * (len(H) - 1)) / len(H)
            free_ = [i for i, k in enumerate(t[1]) if not (pic(k) and isinstance(k, dict))] or range(len(H)); EX = [ex * len(H) / len(free_) if i in free_ else 0 for i in range(len(H))]
            for i, (k, q) in enumerate(zip(t[1], H)):
                ex = EX[i]
                over_ = t[1][i - 1] if i and isinstance(t[1][i - 1], dict) else {}; lone = isinstance(k, dict) and k['kind'] == 'words' and not k.get('name') and over_.get('kind') in ('scene', 'mesh', 'svg') and not over_.get('name'); tl = tw(str(k.get('text', '')).replace('**', ''), min(13, k.get('text_size', 15))) + .1 if lone else 0
                put(k, x + (w - tl) / 2 if lone and tl < w else x, y, w if not lone or tl >= w else tl, q + ex); y += q + ex + g
        else:
            S = sets(t[1], w); H = [max(tall(k, q) for k, q in zip(K, share(K, w))) for K in S]; ex = max(0, h - sum(H) - g * (len(H) - 1)) / len(H)
            for K, hh in zip(S, H):
                at = x
                for k, q in zip(K, share(K, w)): put(k, at, y, q, hh + ex); at += q + g
                y += hh + ex + g
    w = W
    plain_ = all(q['kind'] in ('image', 'words') for q in d['parts']); room = TALL - (.42 if any(tuple(q['side']) == (2, 2) for q in d['links']) else 0)
    for SQ[0], GROW[0] in [(a, f) for a in ((1.4, 1.3, 1.2, 1.12, 1.06) if any(q['kind'] == 'scene' and not q.get('name') and q.get('lay') != 'row' for q in d['parts']) else ()) + (1.0, .92, .84, .76, .70) for f in (2.1, 1.8, 1.55, 1.3, 1.0)]:      # as large as one page allows, pictures first
        if tall(T, w) <= room * (1.12 if plain_ else 1): break
    while tall(T, w) * W / w > room + .02 and w < 9.0: w += .2
    s.wide = w; put(T, X, Y, w, tall(T, w)); old = {q['id']: q['at'] for q in d['parts']}
    for j, q in enumerate(d['links']):
        A, B = pos[q['a']], pos[q['b']]; c, lw, ds = dict(main=('a1', 2.0, None), hot=('a3', 2.0, None), event=('soft', 1.15, 'dash')).get(q.get('flow'), ('ink', 1.25, None)); sd = tuple(q['side']); below, above = B[2] >= A[2] + A[4] - .02, A[2] >= B[2] + B[4] - .02; right, left = B[1] >= A[1] + A[3] - .02, A[1] >= B[1] + B[3] - .02
        fine_ = {(3, 1): right, (1, 3): left, (2, 0): below, (0, 2): above}.get(sd, not (below or above) or sd == (2, 2)); sd = sd if fine_ else (2, 0) if below else (0, 2) if above else (3, 1) if right else (1, 3)
        with lift():
            if sd == (2, 2):                                 # back under both parts, in straight pieces, so every program shows it in the same place
                s.drop = .20; xa, xb = A[1] + A[3] / 2, B[1] + B[3] / 2; ya, yb = A[2] + A[4] + .05, B[2] + B[4] + .05; low = max(ya, yb) + .17; z = max(lw, 1.25); rule(s, f'Link {j + 1} down', xa, ya, xa, low, 100, z, dash=ds, c=c); rule(s, f'Link {j + 1} across', min(xa, xb), low, max(xa, xb), low, 100, z, dash=ds, c=c); s.arrow(f'Link {j + 1}', xb, low, xb, yb, c, 100, z, ds); t_ = q.get('text', ''); t_ and s.text(f'Link {j + 1} label', (xa + xb) / 2 - 1.5, low + .02, 3, .20, [para(run(t_, 10, 'ink', True), 'ctr')], 'ctr', wrap=False); s.drop = .06 if t_ else s.drop
            else: wire(s, f'Link {j + 1}', A, B, sd, c, 100, lw, ds, label=q.get('text', ''), port=True, lz=10)


def kinds(s, d):
    it = d['items']; keep = deck.L_, deck.W_, deck.TOP, deck.BOT; nc = 2 if len(it) <= 8 else 3; nr = math.ceil(len(it) / nc)
    try: deck.L_, deck.W_, deck.TOP, deck.BOT = X, W, Y, Y + min(TALL, 2.45 * nr); body_ = deck.head; deck.head = lambda *a, **k: None; deck.P_kinds(s, dict(d, across=nc), 1)
    finally: deck.L_, deck.W_, deck.TOP, deck.BOT = keep; deck.head = body_


DRAW = dict(cards=cards, versus=versus, batch=batch, sequence=sequence, lanes=lanes, stack=stack, arch=arch, graph=graph, model=model, moment=moment, board=board, bridge=bridge, flowmap=flowmap, heat=heat, funnel=funnel, matrix=matrix, plan=plan, risk=risk, phones=phones, journey=journey, combo=combo_, kinds=kinds)
