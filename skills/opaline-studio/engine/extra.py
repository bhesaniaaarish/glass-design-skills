"""Pages for the moments that matter, set in large type: where things stand, one batch sorted into groups, two options side by side."""
import re
from kit import *

L_, W_, TOP, BOT = .62, 12.09, 1.60, 6.82
TONE = dict(good='mute', watch='hi', info='acc', none='soft'); FILL = dict(good='mute', watch='a3', info='a1', none='a4')


def tone_(s, c): return ('hi' if c == 'watch' else 'ink') if s.T['dark'] else TONE[c]
def words(t, sz, w, b=False): return rows(t, sz, b, w) * step(sz) * .0168 + .05


def route(s, nm, R, x, y, w, col, open_, joined=True):
    """The way it goes, in small: a stop for each party, a full line when it works, a broken one when it does not."""
    if joined is False:                                      # each one stands for itself: a tick and its name
        with s.group(nm + ' route', x, y - .06, w, .74):
            for i, t in enumerate(R[:2]): lens(s, t, x + .03, y - .04 + .37 * i, .25, 'check', c=col); s.text(f'{t} name', x + .40, y - .08 + .37 * i, w - .4, .33, [para(run(t, fit(t, 15, w - .45, 10.5), 'ink'))], 'ctr', wrap=False)
        return
    m = len(R) - 1; X_ = [x + .14 + (w - .28) * i / m for i in range(m + 1)]
    with s.group(nm + ' route', x, y, w, .74):
        for i in range(m):
            a, b = X_[i] + .13, X_[i + 1] - .13; c = (a + b) / 2
            if joined is False: continue
            if open_: s.arrow(f'{nm} route {i + 1} a', a, y + .22, c - .14, y + .22, col, 100, 1.75, 'sysDash', head=False); s.arrow(f'{nm} route {i + 1} b', c + .15, y + .22, b, y + .22, col, 100, 1.75, 'sysDash')
            else: s.arrow(f'{nm} route {i + 1}', a, y + .22, b, y + .22, col, 100, 1.75)
            if open_: hair(s, nm + ' cut', [[(c - .07, y + .31), (c - .01, y + .13)], [(c + .02, y + .31), (c + .08, y + .13)]], col, 100, 1.4)
        for i, t in enumerate(R):
            z = open_ and i == 0; s.sp(f'{t} ring', X_[i] - .13, y + .09, .26, .26, prst('ellipse'), solid('FFFFFF'), ln(col, 70, .8), shadow(s.T['shadow'], 30, .06, .025)); s.sp(f'{t} stop', X_[i] - .07, y + .15, .14, .14, prst('ellipse'), NOFILL if z else solid(col), ln(col, 100, 1)); al = 'l' if i == 0 else 'r' if i == m else 'ctr'; tw_ = w / (m + 1) + .3; s.text(f'{t} name', X_[i] - .14 if i == 0 else X_[i] + .14 - tw_ if i == m else X_[i] - tw_ / 2, y + .42, tw_, .28, [para(run(t, fit(t, 13.5, tw_ - .05, 10), 'soft'), al)], 'ctr', wrap=False)


def P_cards(s, d, k):
    """Two to four sheets of glass in large type. The state is the picture; what follows from it stands on a navy foot."""
    from deck import head
    head(s, d, k); L_, W_ = .62, 12.09; it = d['items']; n = len(it); st = any(q.get('state') for q in it); two = n == 4 and not st; g = .20; p = .30; H = BOT - TOP
    if two: nc, w, h = 2, (W_ - g) / 2, (H - g) / 2
    else: nc, w, h = n, (W_ - g * (n - 1)) / n, H
    iw = w - 2 * p; big_ = min(fit(q.get('state') or q['name'], 34 if two else 54 if n < 4 else 36, iw - (1.0 if two else .7), 22) for q in it); nz = min(fit(q['name'], 22, iw - .05, 14, True) for q in it); mx = max(len(q.get('facts', [])) for q in it)
    for j, q in enumerate(it):
        x = L_ + (j % nc) * (w + g); y = TOP + (j // nc) * (h + g); c = q.get('tone', 'info'); nm = q['name']; F = q.get('facts', []); fh = .62 if two else .74; dark = fh * (len(F) if two else mx) if F or mx else 0; col = FILL[c]
        with s.group(nm, x, y, w, h):
            pane(s, nm, x, y, w, h, .20, lift=.95); s.sp(nm + ' line', x + p, y + .30, .62, .05, prst('roundRect', ('adj', 50000)), solid(col), eff=shadow(s.T['shadow'], 30, .05, .02)); hair(s, nm + ' hair line', [[(x + p + .74, y + .325), (x + w - p, y + .325)]], 'a2', 50, .5); dot(s, nm + ' line end', x + w - p, y + .325, .055, col, False)
            zy = y + .42; hb = big_ * 1.2 / 72; s.text(nm + (' state' if st else ' name'), x + p, zy, iw - .66, hb, [para(big(q.get('state') or nm, big_, tone_(s, c)))], 'ctr', wrap=False)
            ic = q.get('icon') or (dict(good='check-circle', watch='hourglass', info='medal', none='info').get(c) if st else None); ic = ic if ic in ICONS else guess(nm + ' ' + str(q.get('state') or q['text']), 'flask' if st else 'info'); z = .54
            if not s.T['dark']: lens(s, nm, x + w - p - z, zy + hb / 2 - z / 2 + .03, z, ic, c=col if st else 'a1'); st or s.sp(nm + ' number', x + w - p - .16, zy + hb / 2 + .13, .24, .24, prst('ellipse'), solid('FFFFFF'), ln('a1', 80, .8), shadow(s.T['shadow'], 34, .05, .02), [para(run(j + 1, 10.5, 'a1', True), 'ctr')], 'ctr')
            zy += hb + (.06 if two else .10)
            if st: s.text(nm + ' name', x + p, zy, iw, nz * 1.35 / 72, [para(run(nm, nz, 'ink', True))], 'ctr', wrap=False); zy += nz * 1.35 / 72 + .06
            room = y + h - dark - .10 - zy - (.10 if dark else 0); z = most(q['text'], 19 if n < 4 or two else 17, iw - .05, max(1, int(room / .30)), 12.5, False); s.text(nm + ' text', x + p, zy, iw, max(.3, room), [rich(q['text'], z, 'soft', line=104)])
            R = q.get('route')
            if R and not two: route(s, nm, R, x + p, y + h - dark - .98, iw, col, c == 'watch', q.get('joined', True))
            if F:
                fy = y + h - fh * len(F); day = not s.T['dark'] and s.T.get('parts') != 'deep'; band(s, nm + ' foot', x, fy, w, fh * len(F), .20, c=(col if st and c != 'none' else 'pale') if day else None)
                with (ondark() if st or not day else __import__('contextlib').nullcontext()):
                    for i, (a, b) in enumerate(F):
                        yy = fy + i * fh; i and rule(s, f'{nm} {a} rule', x + p, yy, x + w - p, yy, 30); aw = min(1.35, tw(a, 14) + .18)
                        s.text(f'{nm} {a}', x + p, yy, aw, fh, [para(run(a, 14, 'soft'))], 'ctr', wrap=False); s.text(f'{nm} {a} value', x + p + aw, yy, iw - aw, fh, [para(run(b, fit(b, 18, iw - aw - .05, 11.5, True), 'ink', True), 'r')], 'ctr', wrap=False)


def P_batch(s, d, k):
    """One batch goes in, the middle sorts it, each group leaves its own way. Ribbon heights are to scale."""
    from deck import head
    L_, W_ = inset(s)
    head(s, d, k); D = s.T['dark']; G = d['groups']; T = sum(q['n'] for q in G); y0, y1 = 1.94, 6.54; H = y1 - y0; xa, xm, wm, xb = 3.72, 5.30, 1.96, 8.62; gap = .30; hh = (H - gap * (len(G) - 1)); cy = (y0 + y1) / 2; sc = min(2.9, H) / T; top = cy - T * sc / 2
    s.text('Total', L_, cy - 1.30, 2.95, 1.45, [para(big(str(d['count']), 100, 'ink' if D else 'acc'), line=86)], 'b', wrap=False); s.text('Total words', L_ + .06, cy + .22, 2.80, .95, [para(run(d['name'], 20, 'ink', True), line=96, after=2), para(run(d.get('note_in', ''), 15, 'soft'))])
    at = top; yb = y0; tone = [dict(info='a1', good='mute', watch='a3', none='a4')[q.get('tone', 'info')] for q in G]
    for i, q in enumerate(G):
        a0, a1 = at, at + q['n'] * sc; at = a1; h = hh * (.5 / len(G) + .5 * q['n'] / T); b0 = yb; b1 = yb + h; yb = b1 + gap; q['y'] = (b0 + b1) / 2; m1, m2 = xa + .75, (xm + wm + xb) / 2; rb0, rb1 = q['y'] - min(h, 1.05) / 2, q['y'] + min(h, 1.05) / 2; c = tone[i]
        back, front_ = ((c, ('lumMod', 88000), ('satMod', 62000)),) * 2 if c == 'a3' else ((c, ('lumMod', 70000), ('satMod', 42000)), (c, ('lumMod', 94000), ('satMod', 80000)))
        one = q.get('merge', str(q['out']).startswith('1 ')); rb0, rb1 = (q['y'] - .10, q['y'] + .10) if one else (rb0, rb1)
        path(s, f'{q["name"]} ribbon', [(xa, a0 + .012), (xm + wm, a0 + .012), (m2, a0 + .012, m2, rb0, xb, rb0), (xb, rb1), (m2, rb1, m2, a1 - .012, xm + wm, a1 - .012), (xa, a1 - .012)], grad([(0, back, 100), (34, back, 100), (60, front_, 100), (100, front_, 100)], 0) if D else grad([(0, ('a2' if c == 'a1' else c, ('lumMod', 58000), ('lumOff', 40000)), 100), (38, ('a2' if c == 'a1' else c, ('lumMod', 92000), ('lumOff', 6000)), 100), (62, c, 100), (100, (c, ('lumMod', 92000)), 100)], 0), shadow(s.T['shadow'], 34, .12, .05))
        for sd, xq in (('in', xm - .34), ('out', xm + wm)): s.sp(f'{q["name"]} shade {sd}', xq, a0 + .012, .34, a1 - a0 - .024, prst('rect'), grad([(0, '0A1230', 0 if sd == 'in' else 38), (100, '0A1230', 38 if sd == 'in' else 0)], 0))
        path(s, f'{q["name"]} top light', [(xa, a0 + .018), (xm + wm, a0 + .018), (m2, a0 + .018, m2, rb0 + .006, xb, rb0 + .006)], NOFILL, ln('FFFFFF', 80, .8), closed=False)
        u_ = d.get('line_for') or next((z for z in (1, 2, 5, 10, 20, 25, 50, 100, 250, 500, 1000) if T / z <= 24), T); nl = round(q['n'] / u_); seg = []
        for z in range(nl): t = (z + .5) / nl; ya, yb_ = a0 + (a1 - a0) * t, rb0 + (rb1 - rb0) * t; seg.append([(xa, ya), (xm + wm, ya), (m2, ya, m2, yb_, xb, yb_)])
        nl and hair(s, f'{q["name"]} lines, one for {u_}', seg, 'FFFFFF', 62, .5); hair(s, f'{q["name"]} count', [[(xa - .05, a0 + (a1 - a0) * z / max(1, nl)), (xa - (.13 if z in (0, nl) else .09), a0 + (a1 - a0) * z / max(1, nl))] for z in range(nl + 1)], c, 80, .6)
        if one: s.sp(f'{q["name"]} token', xb - .05, q['y'] - .19, .20, .38, prst('roundRect', ('adj', 50000)), skin(s, 'task')[0], ln('FFFFFF', 90, .9), shadow(s.T['shadow'], 46, .09, .03))
        else: [s.sp(f'{q["name"]} item {z + 1}', xb - .055, rb0 + (rb1 - rb0) * (z + .5) / nl - .055, .11, .11, prst('ellipse'), solid(c), ln('FFFFFF', 95, .8), shadow(s.T['shadow'], 40, .05, .02)) for z in range(nl)]
    s.text('What a line is', xa - .15, top + T * sc + .06, 1.7, .26, [para(run(f'One line is {u_:,} {d["unit"]}' if u_ > 1 else 'One line is one', 11, 'soft'))], 'ctr', wrap=False)
    with s.group(d['through']['name'], xm, y0 + .30, wm, H - .60):
        nm = d['through']['name']; pane(s, nm, xm, y0 + .30, wm, H - .60, .26, lift=1.2, ice=True)
        do = d['through'].get('does', [])
        if D:
            with lift(): s.text(nm + ' words', xm + .16, y0 + .42, wm - .32, H - .84, [para(big(nm, 34, 'ink'), 'ctr', after=6), *[para(run(t, 16, 'soft'), 'ctr', line=102, after=7) for t in do]], 'ctr')
        else:
            z = .62; ty_ = y0 + .30 + (H - .60 - (z + .70 + .46 * len(do))) / 2; lens(s, nm, xm + wm / 2 - z / 2, ty_, z, d['through'].get('icon') or guess(nm, 'share-network'), True)
            with ondark():
                s.text(nm + ' name', xm + .1, ty_ + z + .06, wm - .2, .56, [para(big(nm, 32, 'ink'), 'ctr')], 'ctr')
                for k_, t in enumerate(do): yy = ty_ + z + .74 + .46 * k_; rule(s, f'{t} rule', xm + .20, yy, xm + wm - .20, yy, 30); s.icon(f'{t} icon', xm + .24, yy + .13, .20, guess(t, 'check'), 'FFFFFF'); s.text(t, xm + .53, yy, wm - .66, .46, [para(run(t, fit(t, 14.5, wm - .86, 10.5), 'ink'))], 'ctr', wrap=False)
    for i, q in enumerate(G):
        c = q.get('tone', 'info'); x = xb + .38; w = L_ + W_ - x; i and rule(s, f'{q["name"]} rule', x, (G[i - 1]['y'] + q['y']) / 2, L_ + W_, (G[i - 1]['y'] + q['y']) / 2, 28); D or lens(s, q['name'], x, q['y'] - .23, .46, q.get('icon') or guess(q['name'], 'users'), c='a3' if c == 'watch' else 'a1'); xo = 0 if D else .62; s.text(f'{q["name"]} words', x + xo, q['y'] - .50, 1.62, 1.0, [para(run(q['name'], 21, 'ink', True)), para(run(f'{q["n"]} {d["unit"]}', 16, 'soft'))], 'ctr', wrap=False)
        v = q['out']; z = fit(v, 27, w - 1.62 - xo * .7, 15); s.text(f'{q["name"]} way out', x + 1.55 + xo * .7, q['y'] - .50, w - 1.55 - xo * .7, 1.0, [para(big(v, z, tone_(s, c)), 'r'), para(run(q.get('how', ''), 15, 'soft'), 'r')], 'ctr', wrap=False)


def rule2(s, n, x1, y, x2):
    with ondark(): rule(s, n, x1, y, x2, y, 34)
def P_versus(s, d, k):
    """Two options, the same rows, answers large enough to read from the back of the room."""
    from deck import head
    L_, W_ = inset(s); BOT = 6.62 if s.T.get('night') else 6.82; W_ += .12 if s.T.get('night') else 0
    head(s, d, k); A, B = d['sides']; R = d['rows']; Y = 1.80 if s.T.get('night') else 1.72; hd = 1.16; rh = (BOT - Y - hd - .06) / len(R); c0 = 3.05; cw = (W_ - c0) / 2; X_c = [L_ + c0, L_ + c0 + cw]
    with s.group(B['name'] + ' panel', X_c[1], Y, cw, BOT - Y): pane(s, B['name'] + ' panel', X_c[1], Y, cw, BOT - Y, .26, lift=1.0, ice=True)
    con = lambda j: ondark() if j else __import__('contextlib').nullcontext()
    for j, q in enumerate((A, B)):
      with con(j):
        x = X_c[j] + .36; s.T['dark'] or lens(s, q['name'], X_c[j] + cw - .86, Y + .34, .56, q.get('icon') or guess(q['name'] + ' ' + q.get('note', ''), 'info'), bool(j)); s.sp(q['name'] + ' line', x + .02, Y + .22, .70, .045, prst('rect'), solid(FILL[q.get('tone', 'info')])); st_ = any(z.get('state') for z in (A, B)); s.text(q['name'], x, Y + (.27 if st_ else .30), cw - .5, .88 if st_ else .84, [para(big(q['name'], fit(q['name'], 28 if st_ else 30, cw - .6, 18)), line=90 if st_ else 100), para(run(q.get('note', ''), 14 if st_ else 15, 'soft'), line=92 if st_ else 100)] + ([para(run(q.get('state') or ' ', 12.5, 'hi', True), line=92)] if st_ else []), 'ctr', wrap=False)
    for i, r in enumerate(R):
        y = Y + hd + i * rh; rule(s, f'{r[0]} rule', L_, y, X_c[1], y, 30); rule2(s, f'{r[0]} rule 2', X_c[1] + .36, y, X_c[1] + cw - .36); ri = None if s.T['dark'] else (d.get('icons') or [None] * len(R))[i] or guess(r[0], 'info'); ri and lens(s, r[0], L_ + .06, y + rh / 2 - .17, .34, ri); s.text(f'{r[0]} label', L_ + (.58 if ri else 0), y, c0 - (.58 if ri else 0), rh, [para(run(r[0], 18, 'soft'))], 'ctr', wrap=False)
        for j in (0, 1):
          with con(j):
            v = str(r[1 + j]); num = len(v) < 9 and any(z.isdigit() for z in v); hot = j == 1 and i in d.get('hot', []); s.text(f'{r[0]}, {(A, B)[j]["name"]}', X_c[j] + .36, y, cw - .6, rh, [para(big(v, min(46, rh * 50), 'hi' if hot else 'ink') if num else run(v, fit(v, 21, cw - .75, 13, True), 'ink', True))], 'ctr', wrap=False)
        val = [float(re.sub(r'[^0-9.]', '', str(z)) or 0) for z in r[1:3]]
        if i in d.get('hot', []) and all(val):
            for j in (0, 1):
              with con(j): bx = X_c[j] + .36 + min(46, rh * 50) / 72 * 3.05; bw = cw - .72 - (bx - X_c[j] - .36); by = y + rh * .56; hair(s, f'{r[0]} scale {j + 1}', scale(bx, by - .045, bw, 20, .035, .07), 'ink', 42, .5); s.sp(f'{r[0]} track {j + 1}', bx, by, bw, .045, prst('rect'), solid('ink', 11)); s.sp(f'{r[0]} bar {j + 1}', bx, by, max(.03, bw * val[j] / max(val)), .045, prst('rect'), solid('a3' if j else 'a1'))
