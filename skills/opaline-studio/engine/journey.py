"""Phones and journeys: what a person sees, does and feels, step by step. Every screen is made of native parts."""
import random
from kit import *
from content import plain, show
L_, R_, W_ = .62, 12.71, 12.09; TOP, BOT = 1.60, 6.82


def code(seed, n=21):
    """A pattern that looks like a scan code. It holds nothing and cannot be scanned."""
    r = random.Random(seed); g = [[r.random() < .47 for _ in range(n)] for _ in range(n)]
    for a, b in ((0, 0), (0, n - 7), (n - 7, 0)):
        for i in range(-1, 8):
            for j in range(-1, 8):
                if 0 <= a + i < n and 0 <= b + j < n: g[a + i][b + j] = 0 <= i < 7 and 0 <= j < 7 and (i in (0, 6) or j in (0, 6) or 2 <= i <= 4 and 2 <= j <= 4)
    return g
def cells(s, n, x, y, d, grid, fill):
    """The whole pattern as one shape, so it stays light."""
    k = len(grid); U = 1000; p = ''
    for i, row in enumerate(grid):
        j = 0
        while j < k:
            if row[j]:
                e = j
                while e < k and row[e]: e += 1
                a, b, c, f = j * U, i * U, e * U, (i + 1) * U; p += f'<a:moveTo><a:pt x="{a}" y="{b}"/></a:moveTo>' + ''.join(f'<a:lnTo><a:pt x="{u}" y="{v}"/></a:lnTo>' for u, v in ((c, b), (c, f), (a, f))) + '<a:close/>'; j = e
            else: j += 1
    s.sp(n, x, y, d, d, f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{k * U}" h="{k * U}">{p}</a:path></a:pathLst></a:custGeom>', fill)


def tall(q, w):
    """Height of one thing on a screen."""
    k = q[0]; t = str(q[1]) if len(q) > 1 else ''
    if k == 'title': return .20 * rows(t, 11.5, True, w) + .06
    if k in ('text', 'note'): return .158 * rows(t, 9.5, False, w - (.20 if k == 'note' else 0)) + (.20 if k == 'note' else .05)
    if k == 'list': return .30 * len(q[1]) + .04
    return dict(big=.44, field=.50, row=.25, qr=min(1.06, w * .74) + .10, pin=.34, ok=.66, button=.37, bar=.30, space=.12)[k]
def phone(s, n, x, y, w, h, screen, tap=None, seed=0):
    """One phone. Returns the part to join lines to: the body, and the thing that is tapped."""
    D = s.T['dark']; m = min(w, h); r = .235 * w / 1.6; b = .052; hit = None
    with s.group(f'Phone: {n}', x, y, w, h):
        g = squircle(r, m); s.sp(n + ' far shadow', x + .04, y + .06, w - .08, h - .06, g, solid('000000' if D else s.T['shadow'], 45 if D else 12), eff=shadow('000000' if D else s.T['shadow'], 70 if D else 34, .42, .20)); [s.sp(f'{n} key {i}', x + (w - .006 if i == 1 else -.016), y + h * a, .022, h * c, prst('roundRect', ('adj', 50000)), solid('3A4150')) for i, (a, c) in enumerate(((.17, .05), (.24, .11), (.25, .08)))]
        s.sp(n + ' base', x, y, w, h, g, grad([(0, '3B4252', 100), (18, '171B24', 100), (82, '0D1017', 100), (100, '2C323F', 100)], 60), eff=shadow('000000' if D else s.T['shadow'], 50 if D else 24, .07, .03)); body = (s.id, x, y, w, h); s.sp(n + ' rim', x, y, w, h, squircle(r, m, .010), grad([(0, 'C9D2E2', 95), (30, '6B7486', 60), (70, '3A4252', 60), (100, 'AEB8CA', 85)], 60))
        X, Y, W, H = x + b, y + b, w - 2 * b, h - 2 * b; s.sp(n + ' screen', X, Y, W, H, squircle(r - b, W), grad([(0, ('a2', ('lumMod', 40000), ('satMod', 80000)), 100), (55, 'deep', 100), (100, 'deep', 100)], 90) if D else grad([(0, ('a2', ('lumMod', 16000), ('lumOff', 84000)), 100), (30, 'FFFFFF', 100), (100, 'FFFFFF', 100)], 90)); s.sp(n + ' island', x + w / 2 - .17, Y + .065, .34, .092, prst('roundRect', ('adj', 50000)), solid('05070B'))
        for i, z in enumerate((.035, .052, .07)): s.sp(f'{n} signal {i + 1}', X + W - .43 + i * .032, Y + .15 - z, .020, z, prst('rect'), solid('ink', 80))
        s.sp(n + ' battery', X + W - .30, Y + .082, .15, .066, prst('roundRect', ('adj', 28000)), solid('ink', 80)); s.sp(n + ' home', x + w / 2 - .24, y + h - b - .075, .48, .026, prst('roundRect', ('adj', 50000)), solid('ink', 55))
        px, pw = X + .115, W - .23; top, low = Y + .30, y + h - b - .15; high = sum(tall(q, pw) for q in screen); free = max(0, low - top - high); gaps = [i for i, q in enumerate(screen) if q[0] == 'space']; first = next((i for i, q in enumerate(screen) if q[0] == 'button'), None); yy = top
        if high > low - top + .02: s.left.append(f'{n}: the screen holds more than fits')
        for i, q in enumerate(screen):
            k = q[0]; e = tall(q, pw); nm = f'{n}: {q[1] if len(q) > 1 and isinstance(q[1], str) else k}'
            if gaps and i in gaps: yy += e + free / len(gaps); continue
            if not gaps and i == first: yy += free
            cap = i == tap
            if k == 'title': s.text(nm, px, yy, pw, e, [para(run(q[1], 11.5, 'ink', True), line=92)])
            elif k == 'text': s.text(nm, px, yy, pw, e, [para(run(q[1], 9.5, 'soft'), line=94)])
            elif k == 'big': s.text(nm, px, yy, pw, .42, [para(big(q[1], fit(q[1], 23, pw, 13)), 'ctr' if len(q) > 2 else 'l')], 'ctr', wrap=False)
            elif k == 'field': s.text(nm + ' label', px, yy, pw, .17, [para(run(q[1], 9.5, 'soft'))], 'ctr'); s.sp(nm, px, yy + .18, pw, .26, squircle(.06, .26), solid('FFFFFF' if D else 'a1', 8 if D else 5), ln(HI if cap else 'ink', 100 if cap else 26, 1.25 if cap else .6), paras=[para(run(q[2], 10.5, 'ink', True))], anchor='ctr', ins=(.08, 0, .04, 0)); hit = (s.id, px, yy + .18, pw, .26) if cap else hit
            elif k == 'row': s.text(nm, px, yy, pw, .22, [para(run(q[1], 9.5, 'soft'))], 'ctr', wrap=False); s.text(nm + ' value', px, yy, pw, .22, [para(run(q[2], 9.8, 'ink', True), 'r')], 'ctr', wrap=False); rule(s, nm + ' rule', px, yy + .235, px + pw, yy + .235, 18)
            elif k == 'list':
                for j, it in enumerate(q[1]):
                    ic, t, v = (list(it) + ['', ''])[:3]; zy = yy + j * .30; on = cap and j == (q[2] if len(q) > 2 else 0); s.sp(f'{n}: {t} row', px, zy, pw, .265, squircle(.06, .265), solid('a1', 24 if D else 14) if on else solid('FFFFFF' if D else 'a1', 6 if D else 4), ln(HI, 100, 1.25) if on else NOLINE); hit = (s.id, px, zy, pw, .265) if on else hit
                    ic and s.icon(f'{n}: {t} icon', px + .06, zy + .057, .15, ic, 'a1'); s.text(f'{n}: {t}', px + (.27 if ic else .08), zy, pw - .3, .265, [para(run(t, fit(t, 9.8, pw - .34 - (tw(v, 9.5) + .1 if v else 0), 8.5, True), 'ink', True))], 'ctr', wrap=False); v and s.text(f'{n}: {t} value', px, zy, pw - .06, .265, [para(run(v, 9.5, 'soft'), 'r')], 'ctr', wrap=False)
            elif k == 'qr': z = e - .10; zx = px + (pw - z) / 2; s.sp(nm + ' plate', zx - .05, yy - .01, z + .10, z + .10, squircle(.07, z), solid('FFFFFF')); cells(s, nm, zx + .02, yy + .06, z - .04, code(seed + i), solid('141A26')); hit = (s.id, zx, yy, z, z) if cap else hit
            elif k == 'pin': c = q[1] if len(q) > 1 and isinstance(q[1], int) else 4; [s.sp(f'{n} digit {j + 1}', px + pw / 2 + (j - (c - 1) / 2) * .20 - .045, yy + .10, .09, .09, prst('ellipse'), solid('a1') if j < (q[2] if len(q) > 2 else c) else solid('ink', 22)) for j in range(c)]
            elif k == 'ok': s.sp(nm, px + pw / 2 - .25, yy + .06, .50, .50, prst('ellipse'), solid('mute'), eff=shadow('000000' if D else s.T['shadow'], 30, .10, .04)); s.icon(nm + ' tick', px + pw / 2 - .15, yy + .16, .30, 'check', 'deep' if D else 'FFFFFF')
            elif k == 'button': plain_ = len(q) > 2 and q[2] == 'quiet'; s.sp(nm, px, yy + .03, pw, .31, squircle(.09, .31), NOFILL if plain_ else solid(dk('a2', 88) if D else 'a1'), ln('ink', 40, .75) if plain_ else NOLINE, '' if plain_ else cast(s, .5), [para(run(q[1], fit(q[1], 10.8, pw - (.52 if cap else .12), 8.5, True), 'ink' if plain_ else 'FFFFFF', True), 'ctr')], 'ctr'); hit = (s.id, px, yy + .03, pw, .31) if cap else hit
            elif k == 'note': s.sp(nm, px, yy, pw, e - .06, squircle(.07, e), solid('a5', 18 if D else 11), paras=[para(run(q[1], 9.5, 'ink'), line=94)], anchor='ctr', ins=(.09, .03, .07, .03))
            elif k == 'bar': s.sp(nm + ' track', px, yy + .10, pw, .06, prst('roundRect', ('adj', 50000)), solid('ink', 14)); s.sp(nm, px, yy + .10, pw * q[1], .06, prst('roundRect', ('adj', 50000)), solid('a1'))
            yy += e
        if hit: hx, hy, hw, hh = hit[1:]; s.sp(n + ' tap ring', hx + hw - .23, hy + hh / 2 - .10, .20, .20, prst('ellipse'), solid(HI, 34), ln(HI, 100, 1.25)); s.sp(n + ' tap', hx + hw - .165, hy + hh / 2 - .035, .07, .07, prst('ellipse'), solid(HI))
    return body, hit or body
def feeling(s, xs, y, h, vals, words, hot=None, named=False):
    """How it feels, as one line: 5 is good, 1 is bad."""
    fy = lambda v: y + h * (1 - (v - 1) / 4); pt = [(x, fy(v)) for x, v in zip(xs, vals)]; rule(s, 'Feeling guide', xs[0] - .30, fy(3), xs[-1] + .30, fy(3), 24, dash='dash'); curve = []
    for a, b in zip(pt, pt[1:]): curve += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * (t * t * (3 - 2 * t))) for t in [q / 14 for q in range(14)]]
    path(s, 'Feeling', curve + [pt[-1]], line=ln('a1', 100, 2.25), closed=False)
    for i, ((x, yy), v, w) in enumerate(zip(pt, vals, words)): hot_ = i == hot; dot(s, f'Feeling {i + 1}', x, yy, .17 if hot_ else .13, HI if hot_ else 'mute' if v >= 4 else 'a1'); up = v >= 3; wd = tw(w, 10.5, hot_) + .08; w and s.text(f'Feeling {i + 1} words', max(x - wd / 2, xs[0] - .02 if named and i == 0 else 0), yy - .32 if up else yy + .10, wd, .21, [para(run(w, 10.5, 'hi' if hot_ else 'ink', hot_), 'ctr')], 'ctr', wrap=False)


def P_phones(s, d, k):
    """A screen flow: phones side by side, each tap leading to the next."""
    head(s, d, k); P = d['phones']; n = len(P); feel = any('feel' in p for p in P); hot = d['focus']; h = 3.36 if feel else 4.40; iL, iW = inset(s); nt = iL > L_ + .1; h -= .16 if nt else 0; w = min(h * .485, (iW - .55 * (n - 1)) / n); h = w / .485; y = TOP + (.22 if nt else .06); span = min(3.3, (iW - w - (.5 if nt else 0)) / max(1, n - 1)); x0 = iL + (iW - w - span * (n - 1)) / 2; B = []; at = y + h + .12
    for i, p in enumerate(P): B.append(phone(s, p['name'], x0 + i * span, y, w, h, p['screen'], p.get('tap'), seed=len(d['title']) * 31 + i))
    for i, p in enumerate(P):
        x = x0 + i * span; ho = i == hot; cw = min(span - .12, 2.5); cx = x + w / 2; z = most(p['name'], 13.5, cw - .30, 1, 10.5); t = tw(p['name'], z, True); disc(s, f'Step {i + 1} number', cx - t / 2 - .06, at + .13, i + 1, .24, ho, 10.5); s.text(f'Step {i + 1} name', cx - t / 2 + .12, at, t + .08, .27, [para(run(p['name'], z, 'hi' if ho else 'ink', True))], 'ctr', wrap=False); s.text(f'Step {i + 1} detail', cx - cw / 2, at + .28, cw, .38, [para([run(p.get('sub', ''), 10.8, 'soft')] + ([run(('   ' if p.get('sub') else '') + p['time'], 10.8, 'ink', True)] if p.get('time') else []), 'ctr', line=94)])
    for i in range(n - 1):
        a, b = B[i][1], B[i + 1][0]; t = P[i].get('does', ''); g0 = B[i][0][1] + w; gap = span - w; ho = i == hot; a = B[i][1]; wire(s, f'Tap {i + 1}', a, b, (3, 1), HI if ho else 'a1', 100, 1.75, bend=100 * (g0 + gap * .30 - a[1] - a[3]) / max(.05, b[1] - a[1] - a[3]))
        if t: z = most(t, 10.8, gap - .12, 2, 9.5); r = rows(t, z, True, gap - .12); s.text(f'Tap {i + 1} words', g0 + .06, b[2] + b[4] / 2 - .08 - .17 * r, gap - .12, .17 * r + .03, [para(run(t, z, 'hi' if ho else 'ink', True), 'ctr', line=92)], 'b')
    if feel: fy = at + .82; rule(s, 'Feeling rule', iL, fy - .16, iL + iW, fy - .16, 26); s.text('Feeling name', iL, fy - .10, 1.2, .22, [para(run('How it feels', 11, 'ink', True))], 'ctr', wrap=False); feeling(s, [x0 + i * span + w / 2 for i in range(n)], fy + (.32 if nt else .24), BOT - fy - (.70 if nt else .50), [p.get('feel', 3) for p in P], [p.get('says', '') for p in P], hot, True)


def P_journey(s, d, k):
    """A journey map: stages across, what happens down, one line for the feeling."""
    head(s, d, k); S, R = d['stages'], d['rows']; n = len(S); lw = 1.92; x0 = L_ + lw; cw = (W_ - lw - .12) / n; D = s.T['dark']; hot = d['focus']; H = BOT - TOP; hh = .84; with_f = any(r['kind'] == 'feel' for r in R); fh = 1.30 if with_f else 0; rh = (H - hh - fh - .06) / max(1, sum(r['kind'] != 'feel' for r in R))
    with s.group('Map', L_, TOP, W_, H): pane(s, 'Map', L_, TOP, W_, H)
    s.tree = s.root
    if hot is not None: s.sp('Focus column', x0 + hot * cw + .03, TOP + .10, cw - .06, H - .20, squircle(.12, cw), solid(HI, 11 if D else 9), ln(HI, 70, 1))
    p = d.get('person') or {}
    if p: s.icon('Person', L_ + .22, TOP + .22, .36, p.get('icon', 'user-circle'), 'a1'); s.text('Person name', L_ + .68, TOP + .12, lw - .72, .62, [para(run(p.get('name', ''), fit(p.get('name', ''), 12.5, lw - .8, 10, True), 'ink', True), line=94), para(run(p.get('goal', ''), fit(p.get('goal', ''), 10.3, (lw - .8) * 1.8, 9.5), 'soft'), line=92)], 'ctr')
    T = []
    for i, g in enumerate(S):
        x = x0 + i * cw; T.append(card(s, g['name'], x + .09, TOP + .14, cw - .18, hh - .20, 'hot' if i == hot else 'task', '', None, i + 1, g.get('time', ''), sz=min(13, fit(g['name'], 13, cw - .42, 10, True))))
    for i in range(n - 1): wire(s, f'Stage {i + 1} to {i + 2}', T[i], T[i + 1], (3, 1), 'a1', 100, 1.25)
    y = TOP + hh
    for j, r in enumerate(R):
        e = fh if r['kind'] == 'feel' else rh; rule(s, f'{r["name"]} rule', L_ + .20, y, R_ - .20, y, 26); s.icon(r['name'] + ' icon', L_ + .22, y + e / 2 - .12, .24, r['icon'], 'ink', 92); s.text(r['name'] + ' row', L_ + .58, y, lw - .62, e, [para(run(r['name'], fit(r['name'], 12.5, lw - .66, 10, True), 'ink', True), line=94)] + ([para(run(r['note'], 10.3, 'soft'), line=92)] if r.get('note') else []), 'ctr')
        if r['kind'] == 'feel': feeling(s, [x0 + (i + .5) * cw for i in range(n)], y + .30, e - .60, r['values'], r.get('says', [''] * n), hot)
        for i, c in enumerate(r.get('cells', [])):
            if not c: continue
            x = x0 + i * cw + .12; w = cw - .22; ho = i == hot; c = c if isinstance(c, list) else ['', c]; ic = c[0] if r['kind'] == 'touch' else ''
            if ic: s.icon(f'{r["name"]} {i + 1} icon', x, y + e / 2 - .11, .22, ic, HI if ho else 'a1')
            q = .30 if ic else 0; z = most(c[1], 11.3, w - q, max(1, int((e - .10) / .172)), 9.5, False); s.text(f'{r["name"]} {i + 1}', x + q, y + .03, w - q, e - .06, [para(run(c[1], z, 'ink', ho and r['kind'] == 'fix'), line=94)], 'ctr')
        y += e
