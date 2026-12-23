"""Pages: every page is one finding, drawn from plain data. All parts are native and editable by hand."""
from kit import *
from light import field, palette, seed_of
from content import dec, show, plain
L_, R_, W_ = .62, 12.71, 12.09; TOP, BOT = 1.60, 6.82
big_ = lambda t, z, c='ink': re.sub('^<a:p>|</a:p>$', '', big(t, z, c))
num = lambda v, f='{:,}': f.format(v).replace('-', '\u2212')
facts = lambda sl: sl.get('facts') or ([sl['call']] if sl.get('call') else [])   # beside the drawing on a slide, under it on paper and the web
def panel(s, n, x=L_, y=TOP, w=W_, h=BOT - TOP, **k):
    with s.group(n, x, y, w, h): pane(s, n, x, y, w, h, **k)
    s.tree = s.root


def cover_words(s, d, k):
    bare = not d['points']; s.sp('Title', .58, 1.05 + (1.15 if bare else 0), 11.9 if bare else 6.9, 2.75 + (.35 if bare else 0), prst('rect'), paras=rich2(d['title'], min(d.get('size', 80) + (16 if bare else 0), fit(max(plain(d['title'] if '\n' not in d['title'] else max(d['title'].split('\n'), key=len)).split('\n'), key=len), 96 if bare else 80, (6.6 if d.get('picture') else 11.6 if bare else 6.7) if '\n' in d['title'] or bare else 13, 40, True)), line=86), anchor='b', ph='<p:ph type="title"/>'); d['lead'] and s.text('Summary', .68, 4.05 + (1.45 if bare else 0), 5.6 + (2 if bare else 0), 1.05 - (.4 if bare else 0), [lead_(d['lead'], 18, 'ink', line=108)]); logo(s, .68, .55, .5); c = d['control']
    rule(s, 'Control rule', .68, 6.02, 6.72, 6.02, 40); need = [max(tw(a, 11), tw(b, 13, True), .7) + .22 for a, b in c]; z = 13 if sum(need) <= 6.1 else max(9.5, 13 * 6.1 / sum(need)); q = 6.1 / max(6.1, sum(need)); at = .68; pad = max(0, 6.1 - sum(need)) / len(c)
    for (a, b), w0 in zip(c, need): s.text(a, at, 6.12, w0 * q, .56, [para(run(a, 11, 'soft'), after=1), para(run(b, z, 'ink', True))]); at += w0 * q + pad
    return d['points']
def cover_card(s, d, k):
    """The title on one sheet of glass in the lower half, so the lines have the upper half to themselves."""
    B = s.T.get('brand'); T = d['title'].split('\n'); T = T if len(T) > 1 else re.split(r'(?<=\S) (?=\*\*)', d['title'], maxsplit=1); a = plain(T[0]); b = plain(' '.join(T[1:])); w, h = 9.2, 3.55; x, y = (s.W - w) / 2, 3.20; c = d['control']
    with lift(): logo(s, .68, .55, .5)
    with s.group('Title card', x, y, w, h): pane(s, 'Card', x, y, w, h, .24, lift=1.25)
    s.tree = s.root; big2 = bool(b) and '**' in ' '.join(T[1:]); z = fit(a, 32 if big2 else 60, w - 1.0, 22, True); s.sp('Title', x + .3, y + (.34 if big2 else .42), w - .6, .62 if big2 else 1.0, prst('rect'), paras=[para(ttl(a, z), 'ctr')], anchor='ctr', ph='<p:ph type="title"/>'); b and s.text('Second line', x + .3, y + (.94 if big2 else 1.40), w - .6, 1.06 if big2 else .60, [para(run(b if big2 else b[:1].upper() + b[1:], fit(b, 60 if big2 else 27, w - 1.0, 16, True), 'acc', big2), 'ctr')], 'ctr'); u = 1.9; q = s.W / 2 - u / 2
    if B and B.get('stripe'): [s.sp('Brand line', q + u * o, y + 2.20, u * f, .055, prst('rect'), solid(e)) for o, f, e in ((0, .62, B['stripe'][0]), (.62, .18, B['stripe'][1]), (.80, .20, B['stripe'][2]))]
    else: s.sp('Line', q, y + 2.20, u, .045, prst('rect'), solid('a1'))
    cw = (w - 1.0) / max(1, len(c))
    for j, (m, v) in enumerate(c): j and rule(s, f'{m} divider', x + .5 + j * cw, y + 2.62, x + .5 + j * cw, y + 3.12, 30); s.text(m, x + .5 + j * cw, y + 2.56, cw, .62, [para(run(m, 11, 'soft'), 'ctr', after=1), para(run(v, fit(v, 13.5, cw - .1, 9.5, True), 'ink', True), 'ctr')], 'ctr')
def P_cover(s, d, k):
    if (d.get('style') or s.d.spec.get('cover')) == 'card' and not d['points']: return cover_card(s, d, k)
    if d.get('picture'):                                    # a product, a mark or an illustration with a clear ground, on the right
        from PIL import Image; a, b = Image.open(d['picture']).size; q = min(6.5 / a, 6.7 / b); p = s.sl.shapes.add_picture(d['picture'], E(12.95 - a * q), E(.35 + (6.7 - b * q) / 2), E(a * q), E(b * q)); p.name = 'Cover picture'; p._element.nvPicPr.cNvPr.set('descr', d.get('alt', plain(d['title'])))
    with lift(): it = cover_words(s, d, k); dot(s, 'Control line end', 6.72, 6.02, .06, 'acc', False)
    x, y, w, h = 7.55, .72, 5.16, 6.06
    if not it: return
    rh = min(1.75, (h - 1.0) / len(it)); h = 1.0 + rh * len(it); y = .72 + (6.06 - h) / 2
    with s.group('Card', x, y, w, h):
        pane(s, 'Card', x, y, w, h, .30, lift=1.2); s.text('Card title', x + .36, y + .26, w - .7, .34, [para(run(d['card'], 15, 'ink', True))], 'ctr'); s.text('Card key', x + w - 2.0, y + .26, 1.64, .34, [para(run(d['key'], 11, 'soft'), 'r')], 'ctr')
        for j, q in enumerate(it):
            v, t, u = q[:3]; yy = y + .80 + j * rh; hot = len(q) > 4 and q[4] == 'hot'; s.text(f'{t} value', x + .33, yy + .10, 1.9, .66, [para(big(v, 36, 'hi' if hot else 'ink'))], 'ctr', wrap=False); s.text(t, x + 2.18, yy + .13, w - 2.5, .62, [para(run(t, 14, 'ink', True), line=94), para(run(u, 11.5, 'soft'), line=96)], 'ctr')
            if len(q) > 3 and q[3]:
                a, b = q[3][:2]; m = max(q[3]); full = w - .72; s.sp(f'{t}, before', x + .36, yy + rh - .235, full * a / m, .035, prst('rect'), solid('ink', 26)); [rule(s, f'{t} tick {i}', x + .36 + full * i / 20, yy + rh - .112, x + .36 + full * i / 20, yy + rh - (.075 if i % 5 else .045), 45) for i in range(21)]; s.sp(f'{t}, now', x + .36, yy + rh - .180, full * b / m, .055, prst('rect'), solid(HI if hot else 'a1'))


def jump(s, name, page):
    """Clicking the part goes to a page. The link is made once every page exists."""
    s.d.jumps.append((s, name, page))
def P_control(s, d, k):
    """Who wrote it, who checked it, what changed, the short version, and the owner's notice."""
    S = s.d.spec; B = s.T.get('brand') or {}; head(s, d, k); c = S['slides'][0].get('control', []); rv, H, sm, nt = S['reviewers'], S['history'][-5:], S['summary'], B.get('notice', ''); low = BOT - (1.22 if nt else 0); w1 = 4.35; y0 = 1.22; panel(s, 'Facts', L_, y0, w1, low - y0); y = y0 + .16; s.T['dark'] or band(s, 'Facts heading', L_, y0, w1, .50, .22, True); s.text('Facts title', L_ + .26, y0 + .08, 3, .34, [para(run('This document', 15, 'ink' if s.T['dark'] else 'FFFFFF', True))], 'ctr'); y += .42; F = [(a, b) for a, b in c if not a.startswith('Review')]; n = len(F) + (len(rv) + 1.3 if rv else 0); rh = min(.46, (low - y - .1) / max(1, n))
    for a, b in F: rule(s, f'{a} rule', L_ + .26, y, L_ + w1 - .26, y, 22); s.icon(f'{a} icon', L_ + .28, y + rh / 2 - .09, .18, {'Status': 'flag', 'Version': 'git-branch', 'Date': 'calendar-blank'}.get(a) or guess(a, 'info'), 'a2'); s.text(a, L_ + .56, y, .9, rh, [para(run(a, 14, 'soft'))], 'ctr'); s.text(f'{a} value', L_ + 1.45, y, w1 - 1.70, rh, [para(run(b, fit(b, 14.5, w1 - 1.75, 9.5, True), 'ink', True))], 'ctr', wrap=False); y += rh
    if rv:
        s.text('Reviewers title', L_ + .26, y + .10, 3, .3, [para(run('Reviewers', 16, 'ink', True))], 'ctr'); y += rh * 1.3 + .02
        for q in rv: t = '   '.join(z for z in (q['role'], q['date']) if z); rule(s, f'{q["name"]} rule', L_ + .26, y, L_ + w1 - .26, y, 22); s.text(f'{q["name"]} reviewer', L_ + .26, y, w1 - .52, rh, [para([run(q['name'], 14, 'ink', True), run('   ' + t, 12.5, 'soft')])], 'ctr', wrap=False); y += rh
    x = L_ + w1 + .18; w = W_ - w1 - .18; hs = (rows(sm, 12.5, False, w - .56) * .235 + .72) if sm else 0; hs = min(hs, (low - y0) * .55); panel(s, 'History', x, y0, w, low - y0 - (hs + .18 if sm else 0)); s.T['dark'] or band(s, 'History heading', x, y0, w, .50, .22, True); s.text('History title', x + .26, y0 + .08, 4, .34, [para(run('What changed', 15, 'ink' if s.T['dark'] else 'FFFFFF', True))], 'ctr'); cx = [x + .26, x + 1.06, x + 2.72, x + 4.36]; cw = [.78, 1.62, 1.60, w - 4.62]; y = y0 + .56; [s.text(f'{t} head', cx[i], y, cw[i], .26, [para(run(t, 12.5, 'soft'))], 'ctr') for i, t in enumerate(('Version', 'Date', 'Author', 'Change'))]; y += .28; rh = min(.54, (low - y0 - (hs + .18 if sm else 0) - .90) / max(1, len(H)))
    for j, h in enumerate(H):
        rule(s, f'Change rule {j + 1}', x + .26, y, x + w - .26, y, 40 if j == 0 else 20); [s.text(f'Change {j + 1}, {t}', cx[i], y, cw[i], rh, [para(run(h[i], most(h[i], 14, cw[i] - .04, 1 if i < 3 else 2, 9.5, i == 0), 'ink', i == 0), line=92)], 'ctr') for i, t in enumerate(('version', 'date', 'author', 'change'))]; y += rh
    if sm: panel(s, 'Summary', x, low - hs, w, hs); s.text('Summary title', x + .26, low - hs + .14, 4, .3, [para(run('In short', 16, 'ink', True))], 'ctr'); s.text('Summary words', x + .26, low - hs + .48, w - .52, hs - .58, [rich(sm, most(sm, 12.5, w - .56, max(1, int((hs - .58) / .215)), 10, False), 'ink', line=102)])
    if nt: s.text('Notice', L_ + .04, low + .12, W_ - .08, 1.02, [para(run(nt, most(nt, 9.6, W_ - .1, 6, 8, False), LIFT['soft'] if s.T.get('night') else 'soft'), line=98)])
def P_contents(s, d, k):
    """The index: every page by its finding, in the order of the deck. Click a line to go there."""
    head(s, dict(d, title=d['title'] or '**Contents**'), k); panel(s, 'Contents'); A = s.d.spec['slides']; it = [(i, q) for i, q in enumerate(A, 1) if i > k and q['page'] not in ('contents', 'control')]; two = len(it) > 11; n = -(-len(it) // 2) if two else len(it); cw = (W_ - .9) / 2 if two else W_ - .64; rh = min(.46, (BOT - TOP - .36) / max(1, n)); sz = 13 if rh > .38 else 12 if rh > .31 else 10.8
    for j, (i, q) in enumerate(it):
        x = L_ + .32 + (j // n) * (cw + .26); y = TOP + .18 + (j % n) * rh; sec = q['page'] == 'section'; t = plain(q['title']); nm = f'Line {i}'; rule(s, f'{nm} rule', x, y + rh, x + cw, y + rh, 46 if sec else 18); z = fit(t, sz, cw - .75, 9.5, sec); s.text(nm, x + (0 if sec else .18 if any(b['page'] == 'section' for _, b in it) else 0), y, cw - .6, rh, [para(run(t, z, 'acc' if sec else 'ink', sec))], 'ctr', wrap=False); jump(s, nm, i); s.text(f'{nm} page', x + cw - .5, y, .5, rh, [para(run(i, sz, 'soft', sec), 'r')], 'ctr')
    if two: X_m = L_ + .32 + cw + .13; rule(s, 'Middle rule', X_m, TOP + .22, X_m, BOT - .22, 18)
def P_section(s, d, k):
    with lift(): P_section_on(s, d, k)
def P_section_on(s, d, k):
    """An opener: its number, its name, one sentence, and the pages that follow."""
    logo(s, .68, .55, .5); foot(s, d, k); A = s.d.spec['slides']; end_ = next((i for i, q in enumerate(A[k:], k) if q['page'] == 'section'), len(A)); it = [(i + 1, plain(A[i]['title'])) for i in range(k, end_)][:9]; s.text('Section number', .60, 1.28, 3.2, 2.10, [para(big(f'{d["no"]}', 108, 'acc'))], 'b', wrap=False); s.sp('Title', .60, 3.20, 6.6, 1.5, prst('rect'), paras=rich2(d['title'], most(plain(d['title']), 50, 6.3, 2, 30), line=90), anchor='t', ph='<p:ph type="title"/>'); z = most(plain(d['title']), 50, 6.3, 2, 30); s.text('Reading', .66, 3.36 + rows(plain(d['title']), z, True, 6.3) * z * .0135, 5.7, .95, [lead_(d['lead'], 16, 'ink', line=106)])
    if not it: return
    x, w = 7.55, 5.16; rh = min(.56, 5.0 / len(it)); h = .78 + rh * len(it); y = .72 + (6.06 - h) / 2
    with s.group('Card', x, y, w, h): pane(s, 'Card', x, y, w, h, .26, lift=1.1); s.text('Card title', x + .34, y + .20, w - .7, .32, [para(run('In this section', 14, 'ink', True))], 'ctr')
    for j, (i, t) in enumerate(it): yy = y + .64 + j * rh; rule(s, f'Line {i} rule', x + .34, yy, x + w - .34, yy, 24); s.text(f'Line {i}', x + .34, yy, w - 1.2, rh, [para(run(t, fit(t, 13, w - 1.25, 10), 'ink'))], 'ctr', wrap=False); jump(s, f'Line {i}', i); s.text(f'Line {i} page', x + w - .84, yy, .5, rh, [para(run(i, 12.5, 'soft'), 'r')], 'ctr')
def P_moment(s, d, k):
    """One number at full size, then where the saving came from, stage by stage."""
    foot(s, d, k); s.sp('Title', 7.3, .62, 5.4, 1.25, prst('rect'), paras=rich2(d['title'], fit(plain(d['title']), 28, 9.6, 20), line=96), anchor='b', ph='<p:ph type="title"/>'); s.text('Reading', 7.3, 1.98, 5.4, .95, [lead_(d['lead'], 14, 'soft', line=106)]); s.text('Big number', .30, .28, 6.8, 3.0, [para([big(d['value'], fit(d['value'], 226, 4.6, 90), LIFT['hi'] if s.T.get('night') else 'hi'), big(' ' + d['unit'], 42, 'FFFFFF' if s.T.get('night') else 'ink')], line=80)], 'ctr', wrap=False); ms = d['per'] == 'ms'; sec = lambda v: f'{v / 1000:.1f} s' if ms else f'{v:,g} {d["per"]}'
    y, H = 3.46, BOT - 3.46; panel(s, 'Scale', y=y, h=H); A, B = d['rows']; sa, sb = (sum(v for _, v in r['parts']) for r in (A, B)); x0 = L_ + 1.95; sc = (W_ - 2.95) / max(sa, sb); ya, yb, bh = y + .56, y + 2.24, .70
    for t in [d['tick'] * q for q in range(int(sa / d['tick'] + 1e-9) + 1)]:
        X_t = x0 + t * sc; [rule(s, f'Tick {t} {i}', X_t, p, X_t, p + .09, 50) for i, p in ((1, ya - .11), (2, yb + bh + .03))]; s.text(f'Tick {t} label', X_t - .4, y + .12, .8, .22, [para(run(sec(t), 10, 'soft'), 'ctr')], 'ctr')
    [rule(s, f'Fine tick {t}', x0 + t * d['tick'] / 5 * sc, ya - .06, x0 + t * d['tick'] / 5 * sc, ya - .025, 45) for t in range(int(sa * 5 / d['tick']) + 1) if t % 5]; xa = xb = x0; hot = d.get('focus', [])
    for j, ((n, a), (_, b)) in enumerate(zip(A['parts'], B['parts'])):
        wa, wb = a * sc, b * sc; bank = n in hot; path(s, f'{n} change', [(xa + .015, ya + bh), (xa + wa - .015, ya + bh), (xb + wb - .015, yb), (xb + .015, yb)], grad([(0, 'a1' if bank else 'a2', 30 if bank else 20), (100, 'a1' if bank else 'a2', 12 if bank else 7)], 90)); s.text(f'{n} saved', (xa + wa / 2 + xb + wb / 2) / 2 - .5, (ya + bh + yb) / 2 - .13, 1.0, .26, [para(run(show(b - a, dec([b - a])), 11.5, 'ink', True), 'ctr')], 'ctr')
        for r, x, w, v, yy, now in ((A, xa, wa, a, ya, False), (B, xb, wb, b, yb, True)):
            f = grad([(0, dk('a2', 84 if bank else 58), 100), (100, dk('a2', 68 if bank else 45), 100)], 90) if s.T['dark'] else solid('a1' if bank else lt('a2', 30)); tc = 'FFFFFF'; fits = w > tw(n, 11.5, True) + .14
            with s.group(f'{r["name"]}: {n}', x, yy, w, bh): slab(s, f'{n} bar', x + .015, yy, w - .03, bh, 'a1' if bank else 'a2', .07, 1 if now else .6); s.text(f'{n} words', x, yy, w, bh, ([para(run(n, 11.5, tc, True), 'ctr', line=94)] if fits else []) + [para(run(f'{v:,g} {d["per"]}' if fits else f'{v:,g}', 10.5, tc), 'ctr', line=94)], 'ctr')
            if not fits: s.text(f'{r["name"]} {n} name', x + w / 2 - .4, yy - .34 if not now else yy + bh + .10, .8, .2, [para(run(n, 10.5, 'ink', True), 'ctr')], 'ctr')
        xa += wa; xb += wb
    for r, yy, t, x, hh in ((A, ya, sa, xa, False), (B, yb, sb, xb, True)): s.text(r['name'], L_ + .26, yy, 1.62, bh, [para(run(r['name'], 14, 'ink', True), line=94), para(run(r['when'], 11, 'soft'))], 'ctr'); s.text(r['name'] + ' total', x + .10, yy - (.14 if hh else 0), .85, bh, [para(big(sec(t), fit(sec(t), 24, .95, 14), 'hi' if hh else 'ink'))], 'ctr', wrap=False)
    x1, x2, yy = xb + .03, xa, yb + bh - .10; rule(s, 'Saving line', x1, yy, x2, yy, 90, 1.25, c=HI); [rule(s, f'Saving end {i}', q, yy - .1, q, yy + .1, 90, 1.25, c=HI) for i, q in enumerate((x1, x2))]; s.text('Saving', x2 - 1.4, yb + .06, 1.4, .3, [para(run(d['saved'], 13, 'hi', True), 'r')], 'ctr')


def P_sequence(s, d, k):
    """Who says what to whom. Each actor is one group with its line, its bar and its ends, so moving it takes the messages along."""
    head(s, d, k); panel(s, 'Diagram'); A, M_, ph, u, T = d['actors'], d['messages'], d['phases'], d['unit'], d['total']; n = len(A); hot = set(d['focus']); D = s.T['dark']; ms = u == 'ms'; xl, xr = (3.02, 11.20 if n > 3 else 11.05) if not T and n < 5 and len(M_) < 8 else (2.76 - .10 * max(0, n - 5), 9.40 if T else 11.6); gap_ = (xr - xl) / (n - 1); xs = [xl + j * gap_ for j in range(n)]; G = not T and n < 5 and len(M_) < 8; y0 = 2.92 if G else 2.56; Wt = [1.5 if G and i_ and M_[i_ - 1][0] == M_[i_ - 1][1] else 1 for i_ in range(len(M_))]; at_ = lambda i_: y0 + st * sum(Wt[:i_]); st = (6.72 - y0) / max(5.6, sum(Wt)) if G else ((6.40 if T else 6.56) - y0) / max(6, len(M_)); end = at_(len(M_)); ay = [at_(i + 1) - st * .30 if G else y0 + i * st + st * .62 for i in range(len(M_))]; bw = min((2.95 if n < 4 else 2.50) if G else 1.62, gap_ - (.34 if G else .10)); parts = {j: [] for j in range(n)}; Z = 14.5 if st > .43 and gap_ > 2.6 else 12; zs = 11 if Z > 12 else 9.5; up = .28 if Z > 12 else .235; lh = up - .035; Z, zs, up, lh = (20 if n < 4 else 18, 14.5 if n < 4 else 13, .37, .33) if G else (Z, zs, up, lh)
    amount = lambda v: f'{v:,g} {u}'; own = lambda j, f: (lambda c: (f(), parts[j].extend(list(s.root)[c:])))(len(s.root))
    for j, (nm, a, b) in enumerate(ph):
        yy = at_(a) + (st * .36 if G and a and M_[a - 1][0] == M_[a - 1][1] else 0); t = sum(m[4] for m in M_[a:b + 1]); p, q = sum(m[4] for m in M_[:a]), sum(m[4] for m in M_[:b + 1]); ye = (lambda q: at_(q) + (st * .36 if G and M_[q - 1][0] == M_[q - 1][1] else 0))(b + 1) if b + 1 < len(M_) else end; D or (s.sp(f'{nm} band', .82, yy, 11.64, ye - yy, prst('rect'), grad([(0, 'a2', 15 if j % 2 == 0 else 5), (22, 'a2', 5 if j % 2 == 0 else 2), (100, 'a2', 0)], 0)), s.sp(f'{nm} edge', .82, yy + .03, .045, ye - yy - .06, prst('roundRect', ('adj', 50000)), grad([(0, 'a2', 100), (100, 'a1', 100)], 90), eff=shadow(s.T['shadow'], 30, .05, .02)), None); rule(s, f'{nm} rule', .82, yy, 12.46, yy, 30 if j else 45); w1 = xs[0] - (.40 if n > 5 else .55) - .82
        if not D and not T:
            hi__ = ye - yy; z = .40 if G else .28; pi = guess(nm, 'flag'); lens(s, f'{nm} phase', 1.04, yy + .13, z, pi); s.text(f'{nm} phase', 1.04 + z + .14, yy + .09, w1 - z - .30, .62, [para(run(nm, fit(nm, 18 if G else 13, w1 - z - .34, 10.5, True), 'ink', True), line=94), para(run(f'Step {a + 1}' if a == b else f'Steps {a + 1} to {b + 1}', 12 if G else 10, 'soft'), line=96)]); continue
        s.text(f'{nm} phase', .82 if D else 1.02, yy + .07, w1 if D else w1 - .18, min(.66, max(.40, ye - yy - .09)), [para(run(nm, fit(nm, 18 if G else 13, w1, 10.5, True), 'ink', True), line=94)] + ([para(run(amount(t), 11, 'hi' if any(m[0] in hot and m[5] == 'reply' for m in M_[a:b + 1]) else 'ink', True))] + ([para(run(f'{p / 1000:.2f} to {q / 1000:.2f} s' if ms else f'{p:,g} to {q:,g} {u}', 9.5, 'soft'))] if ye - yy > .66 else []) if T else []))
    rule(s, 'Total rule', .82, end, 12.46, end, 45); T and rule(s, 'Divider', 10.28, 1.80, 10.28, 6.74, 22)
    cuts = {j: [] for j in range(n)}
    for j, a in enumerate(A): own(j, lambda: dot(s, f'{a["name"]} end', xs[j], end, .055, 'a1', False))
    got = {j: [i for i, m in enumerate(M_) if m[1] == j and m[0] != j] for j in range(n)}; sent = {j: [i for i, m in enumerate(M_) if m[0] == j] for j in range(n)}
    for j in range(1, n):
        if not got[j]: continue
        a, b = got[j][0], max([i for i in sent[j] if i > got[j][0]] or [got[j][0]]); h_ = j in hot; own(j, lambda: s.sp(f'{A[j]["name"]} at work', xs[j] - .045, ay[a], .09, max(.08, ay[b] - ay[a]), prst('roundRect', ('adj', 50000)), solid(HI if h_ else 'a1') if D else grad([(0, (HI if h_ else 'a2', ('lumMod', 78000)), 100), (38, (HI if h_ else 'a2', ('lumMod', 88000), ('lumOff', 24000)), 100), (100, (HI if h_ else 'a2', ('lumMod', 70000)), 100)], 0), eff=shadow(s.T['shadow'], 44, .07, .03)))
        if h_ and T:                                         # the time beside the bar, on the side with no words
            t = amount(sum(M_[i][4] for i in sent[j] if M_[i][5] == 'reply')); y = (ay[a] + ay[b]) / 2; near = [m for i, m in enumerate(M_) if abs(ay[i] - .12 - y) < .28 and m[4] >= 0]; w = tw(t, 12.5, True) + .06
            right = not any(min(m[:2]) == j or min(m[:2]) < j < max(m[:2]) for m in near); left = not any(max(m[:2]) == j or min(m[:2]) < j < max(m[:2]) for m in near); (right or left) and own(j, lambda: s.text(f'{A[j]["name"]} time', xs[j] + .11 if right else xs[j] - .11 - w, y - .14, w, .28, [para(run(t, 12.5, 'hi', True), 'l' if right else 'r')], 'ctr', wrap=False))
    lead_a = max(range(n), key=lambda j: sum((m[0] == j) + (m[1] == j) for m in M_)) if n > 2 else -1
    for j, a in enumerate(A): own(j, lambda: tile(s, a['name'], xs[j] - bw / 2, 1.84 if G else 1.78, bw, .86 if G else .60, 'primary' if a.get('main') or (j == lead_a and not any(z.get('main') for z in A)) else 'task', a.get('role', ''), (a.get('icon') or guess(a['name'], 'user')) if n < 7 and (D is False or not G) else None, 18 if G else 10.9, al='ctr' if n > 6 or (G and D) else None))
    wires = []
    for i, m in enumerate(M_):
        f, t, lab, sub, dur, kind = m[:6]; mi = None if D else (m[6] if len(m) > 6 else guess(f'{lab} {sub}', 'chat-circle' if kind == 'reply' else 'arrow-right')); iz = 0 if not mi else .22 if G else .15; rp = kind == 'reply'; y = ay[i]; own(f, lambda: disc(s, f'Message {i + 1} number', xs[f], y, i + 1, .32 if G else .20, sz=13 if G else 9)); d0 = s.id
        if f == t:                                           # a step the actor does alone
            sd = 1 if f < n - 1 else -1; x = xs[f] + sd * .10; own(f, lambda: path(s, f'Message {i + 1} loop', [(x, y - .04), (x + sd * .26, y - .04), (x + sd * .26, y + st * .36), (x + sd * .20, y + st * .36)], line=f'<a:ln w="15875">{solid("ink")}<a:round/></a:ln>', closed=False)); own(f, lambda: s.arrow(f'Message {i + 1} loop end', x + sd * .22, y + st * .36, xs[f] + sd * .055, y + st * .36, 'ink', 100, 1.25)); lx, room = (x + .34, gap_ - .62) if sd > 0 else (x - .34 - gap_ + .62, gap_ - .62); sx = x + .34 if sd > 0 else x - .34 - iz; mi and own(f, lambda: s.icon(f'Message {i + 1} icon', sx, y + (.08 if G else -.02) - iz / 2, iz, mi, 'a2')); lx, room = (lx + iz + .07, room - iz - .07) if mi and sd > 0 else (lx, room - iz - .07) if mi else (lx, room); z = fit(lab, Z, room, 9.5); own(f, lambda: s.text(f'Message {i + 1} text', lx, y - (.10 if G else .13), room, (.36 if G else .21 + (Z > 12) * .04), [para(run(lab, z, 'ink', True), 'l' if sd > 0 else 'r')], 'ctr', wrap=False)); continue
        def stop(j, w): own(j, lambda: s.sp(f'Message {i + 1} {"start" if w > .15 else "end"}', xs[j] - w / 2, y - .05, w, .10, prst('rect'))); return (s.id, xs[j] - w / 2, y - .05, w, .10)
        a, b = stop(f, .20), stop(t, .12 if t and got[t] else .02); wires.append((i, a, b, (3, 1) if t > f else (1, 3), rp)); lo, hi_ = min(xs[f], xs[t]), max(xs[f], xs[t]); lx = lo + (.26 if G else .17); mi and s.icon(f'Message {i + 1} icon', lx, y - up + lh / 2 - iz / 2, iz, mi, 'a2' if not rp else 'soft'); lx += iz + .07 if mi else 0; span = hi_ - lo - (.56 if G else .36) - (iz + .07 if mi else 0); one = sub and (rp or st < .41 or Z > 12) and tw(lab, 10.5 if Z < 13 else Z * (.84 if G else 1), not rp) + tw(sub, zs) + .16 < span; z = fit(lab, Z, span - (tw(sub, zs) + .12 if one else 0), 9.5, not rp); wl = tw(lab, z, not rp); far = wl > span
        s.sp(f'Message {i + 1} text', lx, y - up, wl + .06, lh, prst('rect'), NOFILL, paras=[para(run(lab, z, 'ink', not rp))], anchor='ctr', wrap=False)
        [cuts[j].append((y - up - .01, y - up + lh + .01)) for j in range(n) if j != f and lx - (iz + .12) < xs[j] < lx + wl + (tw(sub, zs) + .16 if one else 0) + .06]
        if sub and not one and st < .40: s.left.append(f'Message {i + 1}: {sub}')
        elif sub: x_, y_ = (lx + wl + .10, y - up + .012) if one else (lx, y + .03); s.sp(f'Message {i + 1} detail', x_, y_, (tw(sub, zs) + .06) if one else 1.4, lh if one else .16, prst('rect'), NOFILL, paras=[para(run(sub, zs, 'soft', font='Consolas' if re.search(r'[/_{]|^[A-Z0-9]+$', sub) else None))], anchor='ctr', wrap=False)
    for i, a, b, sd, rp in wires: wire(s, f'Message {i + 1} line', a, b, sd, 'ink', 78 if rp else 100, 1.1 if rp else 1.75 if D else 1.5, 'dash' if rp else None)
    for j, a in enumerate(A):                                # the line of each actor, open where words cross it
        c0 = len(s.root); y = 2.70 if G else 2.38
        for c, (p, q) in enumerate(sorted(cuts[j]) + [(end, end)]):
            if p > y: rule(s, f'{a["name"]} lifeline' + (f' {c + 1}' if c else ''), xs[j], y, xs[j], p, 30 if D else 42, .75 if D else .6)
            y = max(y, q)
        new = list(s.root)[c0:]; [parts[j][0].addprevious(e) for e in new]; parts[j][:0] = new; bundle(s, f'Actor: {a["name"]}', parts[j])
    if not T: return
    x0, tw_ = 10.46, 1.36; sc = tw_ / T; t0 = 0; s.text('Time title', x0, 1.78, 2.1, .34, [para(run('Time used, in ' + dict(ms='milliseconds', s='seconds', min='minutes', h='hours').get(u, u), 11, 'ink', True))], 'ctr')
    [rule(s, f'Fine time {q}', x0 + tw_ * q / 18, y0 - .035, x0 + tw_ * q / 18, y0, 55) for q in range(19)]
    for q in range(4): v = T * q / 3; X_t = x0 + v * sc; rule(s, f'Time tick {q}', X_t, y0 - .06, X_t, end, 14); s.text(f'Time tick {q} label', X_t - .3, y0 - .26, .6, .18, [para(run(f'{v / 1000:.1f} s' if ms else f'{v:,.0f}', 9.5, 'soft'), 'ctr')], 'ctr')
    for i, m in enumerate(M_):
        h_ = m[0] in hot and m[5] == 'reply'; w = max(.035, m[4] * sc); slab(s, f'Step {i + 1} time', x0 + t0 * sc, ay[i] - .08, w, .16, HI if h_ else 'a1'); s.text(f'Step {i + 1} amount', 11.88, ay[i] - .13, .58, .26, [para(run(f'{m[4]:,g}', 13 if h_ else 11.5, 'hi' if h_ else 'ink', h_), 'r')], 'ctr'); t0 += m[4]
    bt = sum(m[4] for m in M_ if m[0] in hot and m[5] == 'reply'); bt and s.text('Focus total', 6.3, 6.42, 3.85, .30, [para([run(d['focus_name'] + '  ', 12, 'ink'), run(amount(bt), 13, 'hi', True)], 'r')], 'ctr'); s.text('Total', x0, 6.42, 2.0, .30, [para([run('Total', 12, 'ink', True), run('  ' + amount(T), 12, 'ink', True)], 'r')], 'ctr')
def bundle(s, name, els):
    """Put finished parts, groups included, into one group."""
    B = [(int(f[0].get('x')), int(f[0].get('y')), int(f[0].get('x')) + int(f[1].get('cx')), int(f[0].get('y')) + int(f[1].get('cy'))) for e in els for f in [next(e.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}xfrm'))]]; x, y, X2, Y2 = (f(q[i] for q in B) for i, f in enumerate((min, min, max, max))); s.group(name, x / 914400, y / 914400, (X2 - x) / 914400, (Y2 - y) / 914400); at = list(s.root).index(els[0]); g = s.tree; s.tree = s.root; s.root.insert(at, g); [g.append(e) for e in els]


def P_lanes(s, d, k):
    D_ = s.T['dark']
    head(s, d, k); panel(s, 'Process'); C = d['cols']; L, N, K = d['lanes'], d['nodes'], d['links']; x0 = 2.39; cp = (R_ - .16 - x0) / C; ph = .50; lh = (BOT - TOP - ph - .10) / len(L); pos = {}; lw = 1.34
    for nm, sub, a, b in d['phases']: xa, xb = x0 + a * cp + .10, x0 + (b + 1) * cp - .10; rule(s, f'{nm} span', xa, TOP + .42, xb, TOP + .42, 70, 1); s.text(nm, xa, TOP + .11, xb - xa, .28, [para([run(nm, 13, 'ink', True), run('   ' + sub, 11, 'soft')])], 'ctr')
    at_ = {q['id']: q for q in N}
    def gaps(j):
        cut = sorted((x0 + (at_[q['a']]['col'] + .5) * cp + .04, x0 + (at_[q['a']]['col'] + .5) * cp + .18 + tw(q['text'], 11, True)) for q in K if q.get('text') and tuple(q.get('side', (3, 1)))[0] in (0, 2) and min(at_[q['a']]['lane'], at_[q['b']]['lane']) < j <= max(at_[q['a']]['lane'], at_[q['b']]['lane'])); x, o = L_ + .02, []
        for a, b in cut: o.append((x, a)); x = b
        return o + [(x, R_ - .02)]
    for j, l in enumerate(L):
        y = TOP + ph + j * lh; j and [rule(s, f'Lane rule {j}{c}', xa, y, xb, y, 30) for c, (xa, xb) in zip(' abcdef', gaps(j))]; s.icon(l['name'] + ' icon', .84, y + lh / 2 - .13, .26, l['icon'], 'ink', 90); s.text(l['name'] + ' lane', 1.18, y, 1.16, lh, [para(run(l['name'], 13.5, 'ink', True), line=94), para(run(l['note'], 9.8, 'soft'), line=94)], 'ctr', wrap=False)
    rule(s, 'Lane head rule', 2.34, TOP + ph, 2.34, BOT - .02, 26); at = len(s.root)
    for q in N:
        dec = q.get('kind') == 'decision'; w, h = min(1.45, cp - (.42 if any(z.get('text') and tuple(z.get('side', (3, 1))) == (3, 1) for z in K) else .22)), min(.92, lh - .16); pos[q['id']] = card(s, q['text'], x0 + q['col'] * cp + (cp - w) / 2, TOP + ph + q['lane'] * lh + (lh - h) / 2, w, h, q.get('kind', 'task'), q.get('sub', ''), None if D_ else q.get('icon') or guess(q['text'] + ' ' + q.get('sub', ''), 'flag'), N.index(q) + 1, q.get('meta', ''), sz=12)
    mk = len(s.root)
    for j, q in enumerate(K):
        a, b = pos[q['a']], pos[q['b']]; f = q.get('flow'); wire(s, f'Step {j + 1}', a, b, tuple(q.get('side', (3, 1))), HI if f == 'hot' else 'a1' if f == 'main' else 'ink', 100, 1.75 if f else 1, label=q.get('text', ''), sub=q.get('sub', ''))
    under(s, at, mk)


def side_fact(s, fy, j, v, t):
    yy = fy + j * .66; rule(s, f'Side fact {j + 1} rule', .62, yy, 3.55, yy, 34); s.text(f'Side fact {j + 1} value', .62, yy + .05, 1.25, .56, [para(big(v, 25))], 'ctr', wrap=False); s.text(f'Side fact {j + 1}', 1.80, yy + .05, 1.78, .56, [para(run(t, 11.5, 'ink'), line=94)], 'ctr')
def P_stack(s, d, k):
    y = side(s, d, k, 2.95); X0, y0, tH, g = 3.95, .55, 1.4875, .14; F = d['facts']; fy = BOT - .66 * len(F)
    with lift(): [side_fact(s, fy, j, v, t) for j, (v, t) in enumerate(F)]
    A = d['across']; xa, wa = 11.36, 1.35; Hh = 4 * tH + 3 * g; ah = (Hh - .70) / len(A)
    with s.group('Across all layers', xa, y0, wa, Hh):
        pane(s, 'Across all layers', xa, y0, wa, Hh); s.text('Across title', xa + .16, y0 + .14, wa - .2, .44, [para(run('Across every layer', 12, 'ink', True), line=92)], 'ctr')
        for j, (ic, a, b) in enumerate(A): yy = y0 + .70 + j * ah; rule(s, f'{a} rule', xa + .16, yy, xa + wa - .16, yy, 24); s.icon(a + ' icon', xa + .16, yy + .16, .28, ic, 'ink', 92); s.text(a + ' note', xa + .16, yy + .50, wa - .26, .66, [para(run(a, 12, 'ink', True), line=94), para(run(b, 10.5, 'soft'), line=94)])
    pos = {}; cx0, cw, cg = 5.36, 1.30, .165
    for j, t in enumerate(d['tiers']): y = y0 + j * (tH + g); panel(s, t['name'], X0, y, 7.27, tH, lift=.8); s.text(t['name'] + ' name', X0 + .20, y + .16, 1.18, .5, [para(run(t['name'], 14, 'ink', True), line=94), para(run(t['note'], 10.5, 'soft'), line=94)]); s.text(t['name'] + ' load', X0 + .20, y + tH - .62, 1.18, .5, [para(big(t['load'], 19), line=90), para(run(t['unit'], 10.5, 'soft'))], 'b')
    at = len(s.root)
    for j, t in enumerate(d['tiers']):
        y = y0 + j * (tH + g)
        for q in t['items']: pos[q['id']] = card(s, q['text'], cx0 + q['col'] * (cw + cg), y + .17, cw, tH - .34, q.get('kind', 'task'), q.get('sub', ''), q['icon'], None, q.get('meta', ''), sz=12.4)
    mk = len(s.root)
    for j, q in enumerate(d['links']): sp = len(q) > 3; wire(s, f'Link {j + 1}', pos[q[0]], pos[q[1]], tuple(q[2]), 'a1' if sp else 'soft', 100, 1.75 if sp else 1)
    under(s, at, mk)


def P_arch(s, d, k):
    """Architecture: zones inside zones, parts on a shared grid, glued lines with what they carry. tree is a nest of rows, columns and zones."""
    L_, R_, W_, TOP, BOT = (.86, 12.47, 11.61, 1.80, 6.66) if s.T.get('night') else (.62, 12.71, 12.09, 1.60, 6.82)
    head(s, d, k); D = s.T['dark']; key = d.get('key'); y1 = BOT - (.62 if key else 0); pos, cells, zone = {}, [], {}; gp = d.get('gap', .34)
    ids = lambda t: set().union(*map(ids, t['kids'])) if 'kids' in t else {q['id'] for q in t['nodes']}; cnt = lambda t: sum(map(cnt, t['kids'])) if 'kids' in t else len(t['nodes']); zn = 14.5 if cnt(d['tree']) < 10 else 12.5; wide = lambda q: max(tw(q['text'], 13.5 if zn > 13 else 11, True), tw(q.get('sub', ''), 10)) + .06
    def lay(t, x, y, w, h):
        if 'kids' in t:
            g = t.get('gap', gp); row = t['dir'] == 'row'; K = t['kids']; I = [ids(q) for q in K]; G = [max([g] + ([wide(q) + .10 for q in d['links'] if q.get('text') and not q.get('at') and ({q['a'], q['b']} & I[i] and {q['a'], q['b']} & I[i + 1])] if row else [])) for i in range(len(K) - 1)]; T = (w if row else h) - sum(G); W = sum(q.get('w', 1) for q in K); q0 = x if row else y
            for i, q in enumerate(K): m = T * q.get('w', 1) / W; lay(q, *((q0, y, m, h) if row else (x, q0, w, m))); q0 += m + (G + [0])[i]
            return
        n = t.get('name'); hd = .40 if n else 0
        if n:
            soft = t.get('kind') == 'outside'; al = t.get('head', 'l')
            with s.group(n, x, y, w, h):
                if soft: s.sp(n + ' boundary', x, y, w, h, squircle(.18, min(w, h)), solid('FFFFFF' if D else 'a2', 5 if D else 5), f'<a:ln w="12700">{solid("a2" if not D else "FFFFFF", 60 if not D else 55)}<a:prstDash val="dash"/><a:round/></a:ln>')
                else: pane(s, n, x, y, w, h, .18, lift=.75, tint='a5' if t.get('kind') == 'safe' else None)
                t.get('icon') and s.icon(n + ' icon', x + .16 if al == 'l' else x + w - .36, y + .11, .20, t['icon'], 'ink' if D else 'a1', 100); q = [run(n, zn, 'ink', True)] + ([run('   ' + t['note'], 10.3, 'soft')] if t.get('note') else []); i = .44 if t.get('icon') else .16; s.text(n + ' name', x + i if al == 'l' else x + .16, y + .07, w - i - .16, .28, [para(q, al)], 'ctr', wrap=False); rule(s, n + ' rule', x + .16, y + hd, x + w - .16, y + hd, 24)
        cells.append((t, x, y + hd, w, h - hd - (.05 if n else 0))); [zone.__setitem__(q['id'], (x, x + w)) for q in t['nodes']]
    lay(d['tree'], L_, TOP, W_, y1 - TOP); few = sum(len(t_['nodes']) for t_, *_ in cells) < 10; NZ = 16.5 if few else 12.4; lz = 13.5 if few else 11; cw, ch = d.get('card') or [min(2.75, max([1.42] + [tw(q['text'], NZ, True) + (.76 if q.get('foot') and q.get('icon') else .30) for t, *_ in cells for q in t['nodes']])), 1.14 if any(q.get('foot') for t, *_ in cells for q in t['nodes']) else 1.02]; at = len(s.root)
    for t, x, y, w, h in cells:
        C, R = t.get('cols', 1), t.get('rows', 1); px, py = (w - .16) / C, h / R; col = {q['id']: q.get('c', 0) for q in t['nodes']}; lab = max([0] + [wide(q) for q in d['links'] if q.get('text') and q['a'] in col and q['b'] in col and abs(col[q['a']] - col[q['b']]) == 1 and q['side'][0] in (1, 3)])
        un = sorted(pos[q['under']][1] + pos[q['under']][3] / 2 for q in t['nodes'] if q.get('under') in pos); far = min([b_ - a_ for a_, b_ in zip(un, un[1:])] or [99]); lab2 = max([0] + [wide(q) for q in d['links'] if un and q.get('text') and q['a'] in col and q['b'] in col])
        for q in t['nodes']:
            say_ = any(q_.get('text') and tuple(q_.get('side', (3, 1)))[0] in (0, 2) and q_['a'] in col and q_['b'] in col for q_ in d['links']); fit = min(ch, py - (.36 if R > 1 and say_ else .33 if R > 1 and any(z.get('foot') for z in t['nodes']) else .14 if R > 1 else .26)); full = fit >= .92; nw = q.get('w') or min(cw if full else cw + .12, px - .06 - max(.34 if any(z.get('foot') for z in t['nodes']) and any(q_['a'] in col and q_['b'] in col and q_['side'][0] in (1, 3) for q_ in [dict(side=z.get('side', (3, 1)), **{k_: v_ for k_, v_ in z.items() if k_ != 'side'}) for z in d['links']]) else .10, lab + .12), far - max(.14, lab2 + .14)); nh = fit if full else min(.66, py - .10); cx = pos[q['under']][1] + pos[q['under']][3] / 2 if q.get('under') else x + .08 + (q.get('c', 0) + .5) * px; cy = pos[q['level']][2] + pos[q['level']][4] / 2 if q.get('level') in pos else y + (q.get('r', 0) + .5) * py; a = (s, q['text'], cx - nw / 2, cy - nh / 2, nw, nh, q.get('kind', 'task'), q.get('sub', ''), q.get('icon'))
            pos[q['id']] = card(*a, q.get('no'), q.get('meta', ''), q.get('foot'), sz=NZ) if full else tile(*a, sz=NZ - .4)
    F = {'main': ('a1', 2.25, None), 'side': ('a1', 1.1, None), 'hot': (HI, 2.25, None), 'event': ('soft', 1.15, 'dash')}
    big1 = {(q['b'], tuple(q.get('side', (3, 1)))[1]) for q in d['links'] if q.get('flow') in ('main', 'hot')}
    for j, q in sorted(enumerate(d['links']), key=lambda q: q[1].get('flow') in ('main', 'hot')):
        c, w, ds = F.get(q.get('flow'), ('soft', 1.1, None)); sd = tuple(q.get('side', (3, 1))); a, b = pos[q['a']], pos[q['b']]; o = q.get('at'); za, zb = zone[q['a']], zone[q['b']]
        if not o and q.get('text') and sd in ((3, 1), (1, 3)) and abs(a[2] + a[4] / 2 - b[2] - b[4] / 2) < .02 and za != zb: x0, x1 = sorted((za, zb)); lw = max(tw(q['text'], 11, True), tw(q.get('sub', ''), 10)) + .06; o = ((x0[1] + x1[0]) / 2 - lw / 2 - a[1] - a[3] * (sd[0] == 3), -.05 - .20 - (.17 if q.get('sub') else 0))
        if not o and q.get('text') and sd in ((0, 2), (2, 0)) and a[3] / 2 < wide(q) + .10 and any(z['a'] == q['a'] and z['side'][0] == 3 and z is not q for z in d['links']): o = (a[3] / 2 - wide(q) - .05, (a[2] + b[2] + (b[4] if sd[0] == 0 else a[4])) / 2 - .11 - a[2] - a[4] / 2)
        bent = sd in ((3, 1), (1, 3)) and abs(a[2] + a[4] / 2 - b[2] - b[4] / 2) > .02; sg = 1 if sd[0] == 3 else -1; run_ = abs((b[1] if sg > 0 else b[1] + b[3]) - (a[1] + a[3] if sg > 0 else a[1])); bd = q.get('bend', 50)
        if bent and q.get('text') and not o:
            lw = wide(q); hh = .25 + (.17 if q.get('sub') else 0); end_ = sum(z['a'] == q['a'] and z['side'][0] == sd[0] for z in d['links']) > 1
            if end_: bd = q.get('bend', 100 * .11 / run_); o = (sg * (run_ - .10) - (lw if sg > 0 else 0), b[2] + b[4] / 2 - a[2] - a[4] / 2 - hh)
            else: bd = q.get('bend', min(88, max(50, 100 * (lw + .14) / run_)))
        wire(s, f'Link {j + 1}', a, b, sd, c, 100, w, ds, head=q.get('flow') in ('main', 'hot') or (q['b'], sd[1]) not in big1, bend=bd, label=q.get('text', ''), sub=q.get('sub', ''), lc='ink', port=True, lz=lz, pos=o and (a[1] + a[3] * (sd[0] == 3) + o[0], a[2] + a[4] / 2 + o[1]))
    if key:
        z = 12.5; need = lambda z: sum(.90 + tw(t, z) for t, _ in key.get('lines', [])) + sum(tw(v, z + 4.5) + tw(t, z) + .46 for v, t in key.get('facts', []))
        while z > 10.5 and need(z) > W_: z -= .25
        while key.get('facts') and need(z) > W_: s.left.append(': '.join(map(str, key['facts'][-1]))); key = {**key, 'facts': key['facts'][:-1]}
        yk = BOT - .20; rule(s, 'Key rule', L_, BOT - .42, R_, BOT - .42, 34); x = L_
        for t, fl in key.get('lines', []): c, w, ds = F.get(fl, ('soft', 1.1, None)); s.arrow(f'Key {t}', x, yk, x + .46, yk, c, 100, w, ds); s.text(f'Key {t} text', x + .56, yk - .14, tw(t, z) + .1, .28, [para(run(t, z, 'soft'))], 'ctr', wrap=False); x += .56 + tw(t, z) + .34
        x = R_
        for v, t in reversed(key.get('facts', [])): w = tw(v, z + 4.5) + tw(t, z) + .16; s.text(f'{t} fact', x - w, yk - .19, w, .38, [para([big_(v, z + 4.5), run('  ' + t, z, 'soft')], 'r')], 'ctr', wrap=False); x -= w + .30


def lay_spine(nodes, edges):
    """The longest route runs straight. Everything that leaves it sits above or below."""
    L, lay, back = place(nodes, edges); N = {n['id']: n for n in nodes}; out = {i: [b for a, b, *_ in edges if a == i and (a, b) not in back] for i in N}; memo = {}
    def lp(i): memo[i] = memo.get(i) or max(([i] + lp(j) for j in out[i]), key=len, default=[i]); return memo[i]
    sp = next((d for d in [[n['id'] for n in nodes if n.get('spine')]] if d), None) or max((lp(i) for i in N), key=len); row = {i: 0 for i in sp}; used = {(lay[i], 0) for i in sp}; flip = -1
    for n in nodes:
        i = n['id']
        if 'layer' in n: lay[i] = n['layer']
        if i in row: continue
        if 'r' in n: row[i] = n['r']
        else:
            pr = [a for a, b, *_ in edges if b == i and a in row]; want = row[pr[0]] if pr and row[pr[0]] else flip; r = want
            while (lay[i], r) in used: r += 1 if want > 0 else -1
            row[i] = r; flip = -flip
        used.add((lay[i], row[i]))
    return lay, row, back
def draw_graph(s, d, x, y, w, h, nw=1.42, nh=.80, sz=12.5):
    lay, row, back = lay_spine(d['nodes'], d['edges']); N = {n['id']: n for n in d['nodes']}; ml = max(lay.values()) or 1; r0, r1 = min(row.values()), max(row.values()); up = any(len(e) > 2 and e[2] and lay[e[0]] == lay[e[1]] for e in d['edges']); h -= .24 if back and r1 > r0 else 0; nh = max(1.0, min(nh, (h - .32 * (r1 - r0)) / (r1 - r0 + 1))) if up and nh > 1 else nh; cw = (w - nw) / ml; rp = min(d.get('gap', 1.55), (h - nh) / max(1, r1 - r0)); cy = y + h / 2 - (r0 + r1) / 2 * rp; pos = {}; at = len(s.root)
    s.stacked = any(tw(n['text'], sz, True) > nw - .74 for n in N.values())   # one arrangement for every card on the page
    for i, n in N.items(): pos[i] = card(s, n['text'], x + lay[i] * cw, cy + row[i] * rp - nh / 2, nw, nh, n.get('kind', 'task'), n.get('sub', ''), n.get('icon'), n.get('no'), n.get('top', ''), n.get('foot'), n.get('split'), sz)
    s.stacked = False; mk = len(s.root); low = max(q[2] + q[4] for q in pos.values())
    for k, e in sorted(enumerate(d['edges']), key=lambda q: len(q[1]) > 3 and q[1][3] == 'main'):
        a, b = pos[e[0]], pos[e[1]]; t = e[2] if len(e) > 2 else ''; hot = len(e) > 3 and e[3]; c, w_ = ('a1', 1.75) if hot == 'main' else (HI, 1.75) if hot == 'hot' else ('soft', 1); u = e[4] if len(e) > 4 else ''
        if (e[0], e[1]) in back or lay[e[0]] > lay[e[1]]:
            x1 = a[1] + a[3] / 2; loop(s, f'Return {k + 1}', a, b, (2, 4), low + .17 - max(a[2] + a[4], b[2] + b[4])); t and s.text(f'Return {k + 1} label', x1 + .12, a[2] + a[4] + .34, 2.15, .80, [para(run(t, 12, 'ink', True), line=94), para(run(u, 10.3, 'soft'), line=96)], 't'); continue
        ra, rb = row[e[0]], row[e[1]]; sd = (3, 1) if ra == rb else ((2, 0) if rb > ra else (0, 2)) if lay[e[0]] == lay[e[1]] else ((2, 1) if rb > ra else (0, 1)) if ra == 0 else (3, 1); wire(s, f'Link {k + 1}', a, b, sd, c, 100, w_, label=t, sub=u)
    under(s, at, mk); return pos
def P_graph(s, d, k):
    head(s, d, k); panel(s, 'Diagram'); st = d.get('strip'); draw_graph(s, d, L_ + .32, TOP + .16, W_ - .64, BOT - TOP - (1.28 if st else .36), d.get('nw', 1.62), d.get('nh', 1.13), d.get('sz', 13))
    if st: rule(s, 'Strip rule', L_ + .32, BOT - 1.02, R_ - .32, BOT - 1.02, 26); strip(s, 'Strip', L_ + .32, BOT - .97, W_ - .64, st['title'], st['parts'], unit=st.get('unit', ''))


def P_model(s, d, k):
    y = side(s, d, k, 3.0); c = d.get('call'); c and stat(s, 'Side fact', .60, 4.95, 3.1, *c); D = s.T['dark']; pos = {}; at = len(s.root); hh, fh = .44, .292
    for t in d['tables']:
        x, y, w = t['x'], t['y'], t.get('w', 2.42); h = hh + fh * len(t['fields']) + .10; hot = t.get('hot')
        with s.group(t['name'], x, y, w, h):
            pane(s, t['name'], x, y, w, h, .14, lift=.75); s.sp(t['name'] + ' head', x, y, w, hh, prst('round2SameRect', ('adj1', 24000), ('adj2', 0)), grad([(0, (HI if hot else 'a2', ('lumMod', 86000 if hot else 94000), ('lumOff', 2000)), 100), (48, (HI, ('lumMod', 84000)) if hot else 'a1', 100), (100, (HI if hot else 'a1', ('lumMod', 66000 if hot else 80000)), 100)], 62), eff=shadow(s.T['shadow'], 40, .09, .04)); s.sp(t['name'] + ' head light', x + .012, y + .012, w - .024, hh - .012, prst('round2SameRect', ('adj1', 24000), ('adj2', 0)), grad([(0, 'FFFFFF', 40), (18, 'FFFFFF', 20), (55, 'FFFFFF', 2), (100, '081030', 14)], 90)); tc = HINK if hot else 'FFFFFF'; s.icon(t['name'] + ' icon', x + .14, y + .11, .22, t['icon'], tc); s.text(t['name'] + ' name', x + .46, y, w - .5, hh, [para(run(t['name'], 13, tc, True))], 'ctr'); t.get('count') and s.text(t['name'] + ' count', x + w - 1.2, y, 1.08, hh, [para(run(t['count'], 10.5, tc), 'r')], 'ctr')
            for j, f in enumerate(t['fields']):
                a, b = f[:2]; key = len(f) > 2 and f[2]; yy = y + hh + .05 + j * fh; j and rule(s, f'{t["name"]} rule {j}', x + .12, yy, x + w - .12, yy, 14)
                s.sp(f'{t["name"]}.{a} row', x, yy, w, fh, prst('rect'), solid('FFFFFF' if D else 'a1', 7) if key else NOFILL); pos[f'{t["name"]}.{a}'] = (s.id, x, yy, w, fh)
                if key: s.text(f'{t["name"]}.{a} key', x + .12, yy, .3, fh, [para(run(key, 9.5, 'acc', True))], 'ctr', wrap=False)
                s.text(f'{t["name"]}.{a}', x + .42, yy, w * .62, fh, [para(run(a, 10.5, 'ink', bool(key), font='Consolas'))], 'ctr', wrap=False); s.text(f'{t["name"]}.{a} type', x + w * .55, yy, w * .45 - .14, fh, [para(run(b, 10.5, 'soft'), 'r')], 'ctr')
    mk = len(s.root)
    done = set()
    for a, b, bend, ta, tb, hot in sorted(d['links'], key=lambda q: bool(q[5])):
      with lift():
        A, B = pos[a], pos[b]; wire(s, f'{a} to {b}', A, B, (3, 1), HI if hot else 'ink', 100 if hot else 85, 2 if hot else 1.15, head=False, bend=bend)
        for q, sd, t in ((A, 3, ta), (B, 1, tb)):
            if (q[0], sd, t) in done: continue
            done.add((q[0], sd, t)); px = q[1] + (q[3] + .05 if sd == 3 else -.27); s.text(f'{a} {b} {t}', px, q[2] + q[4] / 2 - .22, .22, .2, [para(run(t, 11, 'hi' if hot else 'ink', True), 'ctr')], 'ctr')
    under(s, at, mk)


def P_board(s, d, k):
    head(s, d, k); F = d['figures']; g = .1767; cw = (W_ - 3 * g) / 4; D = s.T['dark']; wide = {1: [4], 2: [2, 2], 3: [2, 1, 1], 4: [1] * 4}[len(F)]; left = [L_ + sum(wide[:j]) * (cw + g) for j in range(len(F))]; c1 = cw; Y1, H1, Y2 = 1.62, 1.30, 3.10; H2 = BOT - Y2
    for j, f in enumerate(F):
        x = left[j]; cw = wide[j] * c1 + (wide[j] - 1) * g; hot = f.get('hot'); up = not f['delta'].startswith(('-', '\u2212')); tone = 'ink' if not f['better'] else 'mute' if up == (f['better'] == 'up') else 'hi'; panel(s, f['label'], x, Y1, cw, H1, r=.18, lift=.8); s.text(f['label'] + ' name', x + .22, Y1 + .12, cw - .4, .26, [para(run(f['label'], fit(f['label'], 12.5, cw - .42, 10, True), 'ink', True))], 'ctr'); s.text(f['label'] + ' value', x + .20, Y1 + .37, 1.5, .56, [para(big(f['value'], fit(f['value'], 34, 1.62, 18), 'hi' if hot else 'ink'))], 'ctr', wrap=False); f['delta'] and s.text(f['label'] + ' change', x + .22, Y1 + .95, cw - .4, .24, [para([run(f['delta'].replace('-', '\u2212'), 11.5, tone, True), run('  on ' + d['compare'] if d['compare'] else '', 11, 'soft')])], 'ctr', wrap=False)
        sp_ = f['spark']
        if len(sp_) < 2: continue
        lo, hi = min(sp_), max(sp_); hi += hi == lo; sx, sw, sy, sh = x + 1.78, cw - 2.02, Y1 + (.40 if tw(f['label'], 12.5, True) > 1.45 else .33), .40 if tw(f['label'], 12.5, True) > 1.45 else .46; pt = [(sx + sw * i / (len(sp_) - 1), sy + sh * (1 - (v - lo) / (hi - lo))) for i, v in enumerate(sp_)]; path(s, f['label'] + ' trend', pt, line=ln(HI if hot else 'a1', 100, 1.75), closed=False); rule(s, f['label'] + ' base', sx, sy + sh + .06, sx + sw, sy + sh + .06, 40); [rule(s, f'{f["label"]} mark {i + 1}', sx + sw * i / (len(sp_) - 1), sy + sh + .06, sx + sw * i / (len(sp_) - 1), sy + sh + .095, 40) for i in range(len(sp_))]; dot(s, f['label'] + ' start', *pt[0], .065, 'a4', False); dot(s, f['label'] + ' now', *pt[-1], .11, HI if hot else 'a1')
    cw = c1; m = d['main']; w1 = 2 * cw + g; panel(s, m['title'], L_, Y2, w1, H2); s.text(m['title'] + ' title', L_ + .26, Y2 + .15, w1 - .5, .3, [para(run(m['title'], 14, 'ink', True))], 'ctr'); px, pw = L_ + .74, w1 - 1.36; n = len(m['cats']); fx = lambda i: px + (i + .5) * pw / n; ya, ha, yb, hb = Y2 + .86, 1.42, Y2 + 2.70, .66; i0 = m['mark']
    if i0 is not None: s.sp('After the change', fx(i0) - pw / n / 2, ya - .12, px + pw - fx(i0) + pw / n / 2, ha + .12, prst('rect'), grad([(0, 'FFFFFF' if D else 'a1', 7), (100, 'FFFFFF' if D else 'a1', 2)], 90)); [rule(s, f'Change line {q}', fx(i0) - pw / n / 2, p0, fx(i0) - pw / n / 2, p1, 90, 1) for q, p0, p1 in ((1, ya - (.34 if fx(i0) - pw / n / 2 > L_ + .40 + tw(m['a'][0] + '  ' + m['a'][1], 11, True) else .12), ya + ha), (2, yb - .08, yb + hb))]; s.text('Change text', fx(i0) - pw / n / 2 + .08, ya - (.36 if (free := fx(i0) - pw / n / 2 > L_ + .40 + tw(m['a'][0] + '  ' + m['a'][1], 11, True)) else .17), 2.4, .20, [para(run(m['mark_text'], 11, 'ink', True))], 'ctr', wrap=False)
    for (nm, un, v, y, h, lo, hi, st, kind, _) in ((*m['a'], ya, ha, 0, m['ahi'], m['astep'], 'column', '0'), (*m['b'], yb, hb, 0, m['bhi'], m['bstep'], 'line', '0.0')):
        t = lo
        while t <= hi + 1e-6: yy = y + h * (1 - (t - lo) / (hi - lo)); t < hi and rule(s, f'{nm} grid {t:g}', px, yy, px + pw, yy, 40 if t == lo else 13); s.text(f'{nm} grid {t:g} label', px - .50, yy - .1, .42, .2, [para(run(f'{t:,g}', 10, 'soft'), 'r')], 'ctr'); t += st
        s.text(f'{nm} name', L_ + .26, y - .36, 3, .22, [para([run(nm, 11, 'ink', True), run('  ' + un, 10.5, 'soft')])], 'ctr', wrap=False)
        gf = chart(s, nm, kind, px, y, pw, h, m['cats'], [(nm, v)], axis=False, lo=lo, hi=hi, gap=38); pin(gf); e = gf.chart.plots[0].series[0]
        if kind == 'line': spPr(e._element, stroke(HI, 2.5)); dot(s, f'{nm} now', fx(n - 1), y + h * (1 - v[-1] / hi), .12, HI); s.text(f'{nm} now text', fx(n - 1) + .10, y + h * (1 - v[-1] / hi) - .13, .6, .26, [para(run(show(v[-1], dec(v)), 12, 'hi', True))], 'ctr', wrap=False)
        else:
            for i, q in enumerate(v[:-1]): s.text(f'Week {i + 1} value', fx(i) - .3, y + h * (1 - q / hi) - .185, .6, .18, [para(run(show(q, dec(v)), 8.8, 'soft'), 'ctr')], 'ctr', wrap=False)
            s.text(f'{nm} now text', fx(n - 1) - .4, y + h * (1 - v[-1] / hi) - .25, .8, .22, [para(run(show(v[-1], dec(v)), 12, 'ink', True), 'ctr')], 'ctr', wrap=False)
    for i, c in enumerate(m['cats']): s.text(f'Week {c}', fx(i) - .3, yb + hb + .04, .6, .2, [para(run(c, 10.5, 'ink', i in (i0, n - 1)), 'ctr')], 'ctr')
    q = d['bars']; x = L_ + w1 + g; panel(s, q['title'], x, Y2, cw, H2); s.text(q['title'] + ' title', x + .24, Y2 + .15, cw - .4, .68, [para(run(q['title'], most(q['title'], 14, cw - .44, 2, 10.5), 'ink', True)), para(run(q['note'], 11, 'soft'))]); rh = (H2 - 1.0) / len(q['cats']); mx = max(q['values'])
    for i, (c, v) in enumerate(zip(q['cats'], q['values'])): yy = Y2 + .86 + i * rh; ww = (cw - .98) * v / mx; s.text(c, x + .24, yy, 2.0, .24, [para(run(c, 11.5, 'ink', i == 0))], 'ctr'); groove(s, f'{c} track', x + .24, yy + .25, cw - .98, .16); slab(s, f'{c} bar', x + .24, yy + .25, ww, .16, 'a1' if i == 0 else 'a2'); s.text(f'{c} value', x + cw - .70, yy + .19, .48, .27, [para(run(f'{v}%', 13 if i == 0 else 12, 'ink', i == 0), 'r')], 'ctr')
    q = d['ring']; x = x + cw + g; panel(s, q['title'], x, Y2, cw, H2); s.text(q['title'] + ' title', x + .24, Y2 + .15, cw - .4, .5, [para(run(q['title'], most(q['title'], 14, cw - .44, 2, 10.5), 'ink', True)), para(run(q['note'], 11, 'soft'))]); dd = 1.72; dx = x + (cw - dd) / 2; dy = Y2 + .80; chart(s, q['title'], 'doughnut', dx, dy, dd, dd, q['cats'], [('Share', q['values'])]); s.text('Ring value', dx, dy + dd / 2 - .3, dd, .6, [para(big(f'{q["values"][0]}%', 25), 'ctr', line=90), para(run(q['cats'][0], 10.5, 'soft'), 'ctr')], 'ctr')
    for i, (c, v) in enumerate(zip(q['cats'], q['values'])): lx = x + .24 + (i % 2) * (cw / 2 - .1); ly = Y2 + 2.76 + (i // 2) * .44; s.sp(f'{c} key', lx, ly + .06, .06, .28, prst('rect'), solid(SER[i])); s.text(f'{c} share', lx + .14, ly, 1.1, .40, [para(run(f'{v}%', 12.5, 'ink', True), line=90), para(run(c, 10.5, 'soft'), line=90)], 'ctr', wrap=False)
def pin(gf):
    """Fix the plot to the full frame so drawn marks and the native chart always agree."""
    pa = gf.chart._chartSpace.find(f'{{{CN}}}chart/{{{CN}}}plotArea'); o = pa.find(f'{{{CN}}}layout'); o is not None and pa.remove(o); pa.insert(0, parse_xml(f'<c:layout xmlns:c="{CN}"><c:manualLayout><c:layoutTarget val="inner"/><c:xMode val="edge"/><c:yMode val="edge"/><c:x val="0"/><c:y val="0"/><c:w val="1"/><c:h val="1"/></c:manualLayout></c:layout>')); [v.set('val', 'between') for v in pa.iter(f'{{{CN}}}crossBetween')]


def P_trend(s, d, k):
    head(s, d, k); panel(s, 'Chart'); X, Y, W, H = L_, TOP, W_, BOT - TOP; px, pw, py, ph = X + .74, W - 2.45, Y + .74, H - 2.06; lo, hi = d['lo'], d['hi']; n = len(d['cats']); fx = lambda i: px + (i + .5) * pw / n; fy = lambda v: py + ph * (1 - (v - lo) / (hi - lo)); now, last = d['now'], d['last']; i0 = d['mark']; D = s.T['dark']; bw = pw / n; dc = dec(now + last); N1, N2 = d['now_name'], d['last_name']
    s.text('Axis title', X + .26, Y + .20, 5, .28, [para(run(d['unit'], 12, 'ink', True))], 'ctr'); t = lo
    while t <= hi + 1e-6: t < hi and rule(s, f'Grid {t:g}', px, fy(t), fx(n - 1), fy(t), 46 if t == lo else 14); s.text(f'Grid {t:g} label', px - .50, fy(t) - .12, .40, .24, [para(run(f'{t:g}', 11, 'soft'), 'r')], 'ctr'); t += d['step']
    if i0 is not None: xm = fx(i0) - bw / 2; s.sp('After the change', xm, py - .10, fx(n - 1) - xm, ph + .10, prst('rect'), grad([(0, 'FFFFFF' if D else 'a1', 8), (100, 'FFFFFF' if D else 'a1', 2)], 90)); rule(s, 'Change line', xm, py - .16, xm, py + ph, 95, 1); s.text('Change text', xm + .10, py - .16, 3, .42, [para(run(d['mark_text'][0], 13, 'ink', True), line=92), para(run(d['mark_text'][1], 11, 'soft'))], wrap=False)
    gf = chart(s, d['name'], 'area', px, py, pw, ph, d['cats'], [(N1, now)] + ([(N2, last)] if last else []) + [(N1 + ' line', now)], {N2: ('ink', 1.25, 72, 'dash'), N1 + ' line': (HI, 3)}, axis=False, lo=lo, hi=hi); pin(gf)
    ex = fx(n - 1); dot(s, 'Now', ex, fy(now[-1]), .16, HI); last and dot(s, 'Before', ex, fy(last[-1]), .10, 'a4'); s.text('Now text', ex + .18, fy(now[-1]) - .30, 1.6, .62, [para(big(show(now[-1], dc), 25, 'hi'), line=88), para(run(N1, 11, 'ink', True))], 'ctr', wrap=False); last and s.text('Last text', ex + .18, fy(last[-1]) - .25, 1.6, .5, [para(run(show(last[-1], dc), 14, 'ink', True), line=90), para(run(N2, 11, 'soft'))], 'ctr', wrap=False)
    for i, v in enumerate(now[:-1]): dot(s, f'Week {i + 1} point', fx(i), fy(v), .075, HI, False); i in (0, i0, 10 * n // 13) and s.text(f'Week {i + 1} value', fx(i) - .3, fy(v) + .06, .6, .22, [para(run(show(v, dc), 11, 'ink', True), 'ctr')], 'ctr')
    [rule(s, f'Fine step {q}', px - .07, py + ph * q / 25, px, py + ph * q / 25, 45) for q in range(26)]
    for q in d['notes_']: dot(s, q['a'] + ' point', fx(q['i']), fy(now[q['i']]), .11, 'a1'); note(s, q['a'], fx(q['i']), fy(now[q['i']]) - .07, fx(q['i']) - .02, py + q['y'], q['w'], q['a'], q['b'])
    for i, c in enumerate(d['cats']): s.text(f'Week {c}', fx(i) - .4, py + ph + .05, .8, .22, [para(run(c, 11, 'ink', i in (i0, n - 1)), 'ctr')], 'ctr')
    d['each'] and s.text('Each', px - .66, py + ph + .05, .62, .22, [para(run(d['each'], 11, 'soft'), 'r')], 'ctr')
    if not last: return
    gy = py + ph + .52; gh = .44; g_ = [round(100 * (a / b - 1)) for a, b in zip(now, last)]; gm = max(max(g_), 1); s.text('Growth name', X + .26, gy - .20, 4, .22, [para(run(f'Above {N2[0].lower() + N2[1:]}, percent', 11, 'ink', True))], 'ctr')
    for i, v in enumerate(g_): h = gh * max(v, 0) / gm; slab(s, f'Week {i + 1} growth', fx(i) - bw * .32, gy + .14 + gh - h, bw * .64, h, 'a2' if i < n - 1 else HI, .035); s.text(f'Week {i + 1} growth text', fx(i) - .3, gy + .14 + gh - h - .19, .6, .18, [para(run(show(v), 10.5, 'hi' if i == n - 1 else 'ink', i == n - 1), 'ctr')], 'ctr')


def P_bridge(s, d, k):
    head(s, d, k); panel(s, 'Bridge'); it = d['steps']; n = len(it); X, Y, W, H = L_, TOP, W_, BOT - TOP; px, pw = X + .74, W - 1.10; bw = pw / n; hi = d['hi']; py = Y + .55; base = BOT - 1.42; fy = lambda v: base - (base - py) * v / hi; run_ = 0; t = 0; good = {'down': -1, 'up': 1}.get(d['better'], 0); part = lambda v: abs(v) if v * good > 0 or not good else 0; gain = sum(part(v) for _, v, kd, _ in it if kd == 'step') or 1; dc = dec([q[1] for q in it])
    while t <= hi + 1e-6: rule(s, f'Grid {t:g}', px, fy(t), px + pw, fy(t), 50 if t == 0 else 13); s.text(f'Grid {t:g} label', px - .50, fy(t) - .12, .40, .24, [para(run(show(t, dec([d['step']])), 11, 'soft'), 'r')], 'ctr'); t = round(t + d['step'], 3)
    s.text('Axis title', X + .26, Y + .14, 5, .26, [para(run(d['unit'], 12, 'ink', True))], 'ctr'); rule(s, 'Share rule', X + .26, BOT - .56, X + W - .26, BOT - .56, 26); s.text('Share name', X + .26, BOT - .50, 1.0, .36, [para(run('Share of gain' if good else 'Share of change', 10.5, 'soft'), line=90)], 'ctr')
    for i, (nm, v, kind, sub) in enumerate(it):
        x = px + i * bw + bw * .19; w = bw * .62
        if kind == 'total': a, b = 0, v; run_ = v
        else: a, b = (run_ + v, run_) if v < 0 else (run_, run_ + v); run_ = round(run_ + v, 4)
        hot = nm == d['focus']; c = HI if hot else 'a1' if kind == 'total' else 'a2'; h = max(.035, fy(a) - fy(b)); slab(s, nm + ' bar', x, fy(b), w, h, c, .07)
        if i < n - 1: rule(s, f'{nm} carry', x + w, fy(run_), x + bw, fy(run_), 80, .75); kind == 'step' and s.text(f'{nm} running', x + w + .02, fy(run_) - .20, bw - w - .02, .18, [para(run(show(run_, dc), 9.5, 'soft'), 'ctr')], 'ctr', wrap=False)
        t = show(v, dc) if kind == 'total' else show(v, dc, True); below = kind == 'step' and v < 0; s.text(nm + ' value', x - .3, fy(a) + .05 if below else fy(b) - .42, w + .6, .38, [para(big(t, 26 if hot or kind == 'total' else 19, 'hi' if hot else 'ink'), 'ctr')], 't' if below else 'b'); s.text(nm, x - .30, base + .08, w + .60, .70, [para(run(nm, 13, 'ink', True), 'ctr', line=92), para(run(sub, 11, 'soft'), 'ctr', line=94)])
        if kind == 'step' and part(v): s.text(nm + ' share', x - .3, BOT - .50, w + .6, .36, [para(run(f'{100 * part(v) / gain:.0f}%', 14 if hot else 12.5, 'hi' if hot else 'ink', True), 'ctr')], 'ctr')


def P_flowmap(s, d, k):
    head(s, d, k); panel(s, 'Flow'); X, Y, W, H = L_, TOP, W_, BOT - TOP; cols = d['cols']; tot = max(sum(q[1] for q in c['nodes']) for c in cols); g = .22; nw = .13; bh = H - 1.05; pos = {}; m = len(cols); x0, x1 = X + 1.95, X + W - 2.15; mx = max(len(c['nodes']) for c in cols); sc = (bh - g * (mx - 1)) / tot; D = s.T['dark']; hot = d.get('hot')
    for j, c in enumerate(cols):
        x = x0 + j * (x1 - x0) / (m - 1); n = len(c['nodes']); hh = sum(q[1] for q in c['nodes']) * sc + g * (n - 1); y = Y + .72 + (bh - hh) / 2; al = 'r' if j == 0 else 'l'; s.text(c['name'], x - 1.75 if j == 0 else x, Y + .20, 1.75 + nw, .28, [para(run(c['name'], 13, 'ink', True), al)], 'ctr')
        for q in c['nodes']: h = q[1] * sc; pos[q[0]] = dict(x=x, y=y, h=h, out=y, inn=y, v=q[1], j=j, c=q[2]); y += h + g
    F = []
    for a, b, v in d['flows']: A, B = pos[a], pos[b]; h = v * sc; F.append((a, b, v, h, A['x'] + nw, B['x'], A['out'], B['inn'])); A['out'] += h; B['inn'] += h
    for a, b, v, h, xa, xb, ya, yb in sorted(F, key=lambda f: [f[0], f[1]] == hot): m_ = (xa + xb) / 2; ho = [a, b] == hot; c = pos[a]['c']; path(s, f'{a} to {b}: {v}', [(xa, ya), (m_, ya, m_, yb, xb, yb), (xb, yb + h), (m_, yb + h, m_, ya + h, xa, ya + h)], solid(HI, 30) if ho else grad([(0, c, 50 if c != 'a4' else 30), (50, c, 32 if c != 'a4' else 20), (100, c, 46 if c != 'a4' else 28)], 0), ln(HI, 100, 1) if ho else ln('FFFFFF' if D else 'a2', 30, .4))
    for a, b, v, h, xa, xb, ya, yb in F:
        if h > .17 and [a, b] != hot: s.text(f'{a} to {b} amount', xa + .08, ya + h / 2 - .1, .4, .2, [para(run(f'{v}', 11, 'ink', True))], 'ctr', wrap=False)
    for nm, q in pos.items():
        L, R = q['j'] == 0, q['j'] == m - 1; ho = hot and nm == hot[1]; slab(s, nm + ' bar', q['x'], q['y'], nw, q['h'], HI if ho else q['c'], .04); big_ = 24 if ho else 17 if L or R else 14
        if L or R: s.text(nm, q['x'] - 1.75 if L else q['x'] + nw + .14, q['y'] + q['h'] / 2 - .32, 1.62 if L else 2.0, .64, [para(big(f'{q["v"]:g}', big_, 'hi' if ho else 'ink'), 'r' if L else 'l', line=88), para(run(nm, 12, 'ink', ho), 'r' if L else 'l', line=92)], 'ctr')
        else: w = tw(f'{q["v"]:g}  {nm}', 12.5, True) + .16; low = nm == cols[q['j']]['nodes'][-1][0]; s.text(nm, q['x'] - .10 - w if not low else q['x'] + nw - w, q['y'] + q['h'] / 2 - .13 if not low else q['y'] + q['h'] + .03, w, .26, [para([run(f'{q["v"]:g}', 13, 'ink', True), run('  ' + nm, 12, 'ink')], 'r')], 'ctr', wrap=False)
    if hot and d.get('hot_text'): f = next(f for f in F if [f[0], f[1]] == hot); s.text('Finding', (f[4] + f[5]) / 2 - 1.2, (f[6] + f[7] + f[3]) / 2 - .30, 2.4, .6, [para(run(d['hot_text'][0], 15, 'ink', True), 'ctr', line=94), para(run(d['hot_text'][1], 11.5, 'ink'), 'ctr')], 'ctr')


def P_heat(s, d, k):
    head(s, d, k); panel(s, 'Heat'); X, Y, W, H = L_, TOP, W_, BOT - TOP; V = d['values']; rows = d['rows']; nC = len(V[0]); x0, y0 = X + 1.05, Y + 1.32; cw = (W - 1.05 - 1.68) / nC; ch = (BOT - .92 - y0) / len(rows); mx = max(map(max, V)); tot = sum(map(sum, V)); cs = [sum(r[c] for r in V) for c in range(nC)]; cm = max(cs); steps = (10, 28, 50, 74, 100) if s.T['dark'] else (12, 30, 52, 76, 100); cl = lambda v: steps[min(4, int(v / mx * 4.999))]
    s.text('All days', X + .26, y0 - .60, .8, .5, [para(run(d['all'], 11, 'soft'))], 'b')
    for c in range(nC): h = .66 * cs[c] / cm; ev = bool(d['band']) and d['band'][0] <= c <= d['band'][1]; s.sp(f'{d["cols"][c]} share', x0 + c * cw + .02, y0 - .10 - h, cw - .04, h, squircle(.03, min(cw - .04, h)), grad([(0, ('a1' if ev else 'a2', ('lumMod', 90000), ('lumOff', 17000)), 100), (50, 'a1' if ev else 'a2', 100), (100, ('a1' if ev else 'a2', ('lumMod', 74000)), 100)], 40), ln('FFFFFF', 60, .5), shadow(s.T['shadow'], 40, .08, .03)); s.text(f'{d["cols"][c]}', x0 + c * cw - .2, y0 + ch * len(rows) + .05, cw + .4, .24, [para(run(d['cols'][c], fit(str(d['cols'][c]), 10, cw + .1, 8.5), 'ink', c % 3 == 0 and nC > 12), 'ctr')], 'ctr')
    if d['band']: a, b = d['band']; xa, xb = x0 + a * cw, x0 + (b + 1) * cw; yy = y0 - .86; rule(s, 'Band line', xa, yy, xb, yy, 100, 1.25, c='a1'); [rule(s, f'Band end {i}', q, yy, q, yy + .08, 100, 1.25, c='a1') for i, q in enumerate((xa, xb))]; s.text('Band text', xa - 1.2, yy - .28, xb - xa + 2.4, .25, [para([run(d['band_text'][0] + '  ', 13, 'ink', True), run(d['band_text'][1], 11.5, 'soft')], 'ctr')], 'ctr')
    for i, r in enumerate(rows):
        y = y0 + i * ch; s.text(r, X + .26, y, .75, ch, [para(run(r, 13, 'ink', any(p[0] == i for p in d['peaks'])))], 'ctr'); q = 100 * sum(V[i]) / tot; s.text(f'{r} share', x0 + nC * cw + .14, y, .55, ch, [para(run(f'{q:.0f}%', 12.5, 'ink', any(p[0] == i for p in d['peaks'])))], 'ctr'); s.text(f'{r} busiest', x0 + nC * cw + .72, y, .7, ch, [para(run(f'{sum(V[i]) * d.get("scale", 1):,.0f}', 11.5, 'ink', any(p[0] == i for p in d['peaks'])))], 'ctr')
        with s.group(f'{r} hours', x0, y, nC * cw, ch):
            for c in range(nC): pk = [i, c] in d['peaks']; s.sp(f'{r} {d["cols"][c]}, {V[i][c]}', x0 + c * cw + .012, y + .012, cw - .024, ch - .024, squircle(.035, min(cw, ch) - .024), grad([(0, (HI, ('lumMod', 86000), ('lumOff', 2000)) if pk else ('a1', ('lumMod', 88000), ('lumOff', 18000)), 100 if pk else cl(V[i][c])), (100, (HI if pk else 'a1', ('lumMod', 76000 if pk else 92000)), 100 if pk else cl(V[i][c]))], 62), ln('FFFFFF', 95 if pk else 62, .75 if pk else .5), shadow(s.T['shadow'], 46, .10, .045) if pk else '', paras=[para(run(round(V[i][c] * d.get('scale', 1)), 11, HINK, True), 'ctr')] if pk else None, anchor='ctr')
    s.text('Share title', x0 + nC * cw + .14, y0 - .50, .55, .4, [para(run('Share', 11, 'soft'), line=92)], 'b'); s.text('Busiest title', x0 + nC * cw + .72, y0 - .50, .7, .4, [para(run(d.get('total_name', 'Total'), 11, 'soft'), line=92)], 'b'); lx, ly = x0, BOT - .40; s.text('Key title', X + .26, ly - .05, .8, .24, [para(run(d['ends'][0], 11, 'soft'))], 'ctr', wrap=False); lx = X + .26 + .48
    for i, q in enumerate(steps): s.sp(f'Key {i + 1}', lx + i * .34, ly, .32, .14, prst('rect'), solid('a1', q))
    s.text('Key end', lx + 1.78, ly - .05, .7, .24, [para(run(d['ends'][1], 11, 'soft'))], 'ctr', wrap=False); s.sp('Peak key', lx + 2.42, ly, .32, .14, prst('rect'), solid(HI)); s.text('Peak key text', lx + 2.82, ly - .05, 4.2, .24, [para(run(d['peak_text'], 11, 'ink'))], 'ctr', wrap=False)


def P_funnel(s, d, k):
    y = side(s, d, k, 3.05); d.get('call') and stat(s, 'Side fact', .60, 5.35, 3.1, *d['call'], sz=48); X, Y, W, H = 4.10, .55, R_ - 4.10, BOT - .55; panel(s, 'Steps', X, Y, W, H); it = d['steps']; n = len(it); x0 = X + 1.86; full = W - 1.86 - 1.12; top = Y + .62; rh = (H - .62 - .18) / n; mx = it[0][1]; s.text('Head 1', X + .26, Y + .18, 2, .3, [para(run('Step', 11.5, 'soft'))], 'ctr'); s.text('Head 2', x0, Y + .18, 3, .3, [para(run(f'{d["who"]} who reach it', 11.5, 'soft'))], 'ctr'); s.text('Head 3', X + W - 1.3, Y + .18, 1.06, .3, [para(run('Go on', 11.5, 'soft'), 'r')], 'ctr')
    for i, (nm, v, sub) in enumerate(it):
        y = top + i * rh; w = full * v / mx; hot = i + 1 == d['focus'] + 1 + 0 and False; nxt = it[i + 1][1] if i < n - 1 else v; lost = v - nxt; lw = full * lost / mx; hot = i == d['focus']; bh = rh * .46; by = y + .10; rule(s, f'{nm} rule', X + .26, y, X + W - .24, y, 28); s.text(nm, X + .26, y + .04, 1.55, rh - .1, [para(run(nm, 14, 'ink', True), line=94), para(run(sub, 11, 'soft'), line=94)], 'ctr')
        groove(s, f'{nm} start', x0, by, full, bh, .07); i and i < n - 1 and s.text(f'{nm} of start', x0, by + bh + .07, 2.4, .26, [para(run(f'{100 * v / mx:.0f}% of those who start', 11, 'soft'))], 'ctr', wrap=False); [rule(s, f'{nm} tick {q}', x0 + full * q / 20, by + bh + .005, x0 + full * q / 20, by + bh + (.05 if q % 5 else .08), 40) for q in range(21)]; slab(s, f'{nm} go on', x0, by, w - lw, bh, 'a1', .07); s.text(f'{nm} people', x0 + .16, by, 1.6, bh, [para(big(f'{v:,}', 24, 'FFFFFF'))], 'ctr', wrap=False)
        if lost: slab(s, f'{nm} leave', x0 + w - lw + .012, by, lw - .012, bh, HI if hot else 'a4', .05, 1 if hot else .5, 100 if hot else 70); t = f'{lost} leave here'; tl = tw(t, 13 if hot else 11.5, True); s.text(f'{nm} leave text', x0 + w - tl - .02, by + bh + .07, tl + .06, .26, [para(run(t, 13 if hot else 11.5, 'hi' if hot else 'ink', hot), 'r')], 'ctr', wrap=False); s.text(f'{nm} rate', X + W - 1.1, by, .86, bh, [para(run(f'{100 * nxt / v:.0f}%', 14, 'hi' if hot else 'ink', True), 'r')], 'ctr')
        else: s.text(f'{nm} end', x0, by + bh + .07, full, .26, [para(run(f'{100 * v / mx:.0f} of every 100 finish', 11.5, 'ink'))], 'ctr')


def P_matrix(s, d, k):
    head(s, d, k); panel(s, 'Options'); C, R = d['cols'], d['rows']; X, W = L_, W_; lw = 3.70; cw = (W - lw - .2) / len(C); hh = .74; rh = (BOT - TOP - hh) / len(R); D = s.T['dark']
    for i, r in enumerate(R):
        y = TOP + hh + i * rh; pk = r.get('pick')
        if pk: s.sp('Best row', X + .10, y + .07, W - .20, rh - .14, squircle(.12, rh - .14), grad([(0, dk('a2', 66), 100), (100, dk('a2', 52), 100)], 90) if D else solid(lt('a2', 16)), eff=cast(s, 1.6)); s.sp('Best row edge', X + .10, y + .07, W - .20, rh - .14, squircle(.12, rh - .14, .013), solid(HI))
        elif not (i and R[i - 1].get('pick')): rule(s, f'Row rule {i}', X + .26, y, X + W - .26, y, 26)
        s.icon(r['name'] + ' icon', X + .32, y + rh / 2 - .16, .32, r['icon'], 'ink', 95); s.text(r['name'], X + .84, y, lw - 1.0, rh, [para([run(r['name'], 15, 'ink', True)] + ([run('   Best choice', 12, 'hi', True)] if pk else []), line=94), para(run(r['how'], 11.5, 'soft'), line=96)], 'ctr')
        for j, v in enumerate(r['cells']):
            cx = X + lw + j * cw; cy = y + rh / 2
            if isinstance(v, list): t, q = v; b = cw - .46; s.text(f'{r["name"]}, {C[j][0]}', cx, cy - .32, cw - .2, .32, [para(run(t, 14, 'ink', bool(pk)))], 'ctr'); groove(s, f'{r["name"]}, {C[j][0]} scale', cx, cy + .055, b, .11); [rule(s, f'{r["name"]}, {C[j][0]} mark {z}', cx + b * z / 4, cy + .175, cx + b * z / 4, cy + .21, 50) for z in range(5)]; slab(s, f'{r["name"]}, {C[j][0]} bar', cx, cy + .055, b * q, .11, HI if pk else 'a1')
            else: s.text(f'{r["name"]}, {C[j][0]}', cx, y, cw - .16, rh, [para(run(v, 13, 'ink', bool(pk)), line=96)], 'ctr')
    for j, (a, b) in enumerate(C): s.text(a + ' column', X + lw + j * cw, TOP + .06, cw - .1, hh - .08, [para(run(a, 13, 'ink', True), line=94), para(run(b, 11, 'soft'), line=94)], 'ctr')


MONTHS = 'January February March April May June July August September October November December'.split()
def bar(s, n, x, y, w, h, t, solid_, when=''):
    """Solid when the date cannot slip, outline when it can."""
    ps = [para(run(t, fit(t, 12, w - .16, 9.5, True), 'FFFFFF' if solid_ else 'ink', True), line=92)] + ([para(run(when, 9.5, 'FFFFFF' if solid_ else 'soft'), line=92)] if tw(when, 9.5) < w - .12 else [])
    with s.group(n, x, y, w, h):
        if solid_: i = slab(s, n + ' base', x, y, w, h, 'a1', .08)
        else: s.sp(n + ' base', x, y, w, h, squircle(.08, h), grad([(0, 'FFFFFF', 100), (100, ('a2', ('lumMod', 16000), ('lumOff', 82000)), 100)], 90), ln('a2', 100, 1.1), shadow(s.T['shadow'], 42, .14, .06)); i = s.id
        s.text(n + ' words', x + .09, y, w - .11, h, ps, 'ctr', wrap=False)
    return (i, x, y, w, h)
def P_plan(s, d, k):
    head(s, d, k); panel(s, 'Plan'); Pd, R = d['periods'], d['rows']; X, W = L_, W_; lw = 2.45; hh = .72; pw = (W - lw - .3) / len(Pd); rh = (BOT - TOP - hh - .12) / len(R); px = lambda v: X + lw + v * pw; pos = {}; D = s.T['dark']
    for j, p in enumerate(Pd):
        s.text(p, px(j) + .08, TOP + .12, pw - .1, .28, [para(run(p, 13, 'ink', True))], 'ctr'); rule(s, f'{p} line', px(j), TOP + .16, px(j), BOT - .12, 24)
        for q in range(4): rule(s, f'{p} week {q + 1}', px(j + q / 4), TOP + hh - .10, px(j + q / 4), TOP + hh, 40); q and rule(s, f'{p} week {q + 1} line', px(j + q / 4), TOP + hh, px(j + q / 4), BOT - .12, 7)
    v = d.get('today'); v is not None and rule(s, 'Today', px(v), TOP + .52, px(v), BOT - .12, 100, 1.25); v is not None and s.sp('Today flag', px(v) - .30, TOP + .42, .60, .22, squircle(.05, .22), solid('ink'), eff=cast(s), paras=[para(run('Today', 10.5, 'paper', True), 'ctr')], anchor='ctr'); at = len(s.root); G = []
    ML = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31); mi = lambda m: MONTHS.index(Pd[m]); dt = lambda v, e=0: f'{ML[mi(int(v) - 1)]} {Pd[int(v) - 1][:3]}' if e and abs(v - round(v)) < 1e-6 else f'{max(1, round((v - int(v)) * ML[mi(int(v))]) + (0 if e else 1))} {Pd[int(v)][:3]}'
    if not all(p in MONTHS for p in Pd): dt = lambda v, e=0: ''
    dt2 = lambda a, b: '' if not dt(a) else (lambda p, q: f'{p.split()[0]} to {q}' if p.split()[1] == q.split()[1] else f'{p} to {q}')(dt(a), dt(b, 1))
    for i, r in enumerate(R):
        y = TOP + hh + i * rh; rule(s, f'Row rule {i + 1}', X + .26, y, X + W - .24, y, 26); s.icon(r['name'] + ' icon', X + .28, y + rh / 2 - .14, .28, r['icon'], 'ink', 92); s.text(r['name'] + ' row', X + .74, y, lw - .8, rh, [para(run(r['name'], 14, 'ink', True), line=94), para(run(r['owner'], 11.5, 'soft'), line=94)], 'ctr')
        for a, b, t, st in r['bars']:
            x, w, h = px(a), (b - a) * pw, .46; yy = y + rh / 2 - h / 2; pos[t] = bar(s, f'{r["name"]}: {t}', x, yy, w, h, t, st in ('crit', 'done'), dt2(a, b))
            if st == 'done': s.icon(f'{t} done', x + w - .27, yy + .11, .18, 'check', 'FFFFFF')
        for g_, t in r.get('gates', []): x, yy = px(g_), y + rh / 2; ho = t == d.get('focus'); q = .30 if ho else .22; s.sp(f'Gate: {t}', x - q / 2, yy - q / 2, q, q, prst('diamond'), grad([(0, (HI if ho else 'a2', ('lumMod', 92000), ('lumOff', 16000)), 100), (50, HI if ho else 'a1', 100), (100, (HI if ho else 'a1', ('lumMod', 70000)), 100)], 60), ln('FFFFFF', 80, .75), shadow(s.T['shadow'], 50, .12, .05)); pos[t] = (s.id, x - q / 2, yy - q / 2, q, q); up = any(a_ == t for a_, _ in d['needs']); z = 13.5 if ho else 12.5; w_ = max(tw(t, z, True), 0) + tw('  ' + dt(g_), 9.5) + .1; late = not up and x + q / 2 + .07 + tw(t, z, True) + .1 > px(len(d['periods'])) - .06; up and chip(s, f'{t} plate', x - q / 2 - .10, yy - q / 2 - .29, w_ + .14, .25, None); late and chip(s, f'{t} plate', x + q / 2 - w_ - .06, yy + q / 2 + .025, w_ + .12, .25, None); late and s.text(f'{t} label', x + q / 2 - w_, yy + q / 2 + .04, w_, .22, [para([run(t, z, 'hi' if ho else 'ink', True), run('  ' + dt(g_), 9.5, 'soft')], 'r')], 'ctr', wrap=False); late or s.text(f'{t} label', x + q / 2 + .07 if not up else x - q / 2, yy - .2 if not up else yy - q / 2 - .26, tw(t, z, True) + .1 if not up else w_, .4 if not up else .22, [para(run(t, z, 'hi' if ho else 'ink', True), 'l', line=92), para(run(dt(g_), 9.5, 'soft'))] if not up else [para([run(t, z, 'hi' if ho else 'ink', True), run('  ' + dt(g_), 9.5, 'soft')])], 'ctr', wrap=False)
    mk = len(s.root)
    for a, b in sorted(d['needs'], key=lambda q: list(q) in d['critical']): A, B = pos[a], pos[b]; cr = [a, b] in d['critical']; gap = B[1] - A[1] - A[3]; wire(s, f'{b} needs {a}', A, B, (3, 1) if gap > .14 or abs(A[2] + A[4] / 2 - B[2] - B[4] / 2) < .02 else (2, 1) if False else (3, 0), 'a1' if cr else 'ink', 100 if cr else 75, 2 if cr else 1)
    under(s, at, mk)


def P_risk(s, d, k):
    foot(s, d, k); s.sp('Title', .60, .40, 6.6, .66, prst('rect'), paras=rich2(d['title'], 34), anchor='t', ph='<p:ph type="title"/>'); s.text('Reading', .62, 1.10, 6.1, .52, [lead_(d['lead'], 14, 'soft', line=104)]); X, Y, w, H = L_, 1.86, 6.1, BOT - 1.86; panel(s, 'Map', X, Y, w, H); n = 5; gx, gy = X + .92, Y + .24; cw, ch = (w - 1.14) / n, (H - .98) / n; Lk = ['Rare', 'Unlikely', 'Possible', 'Likely', 'Certain']; Im = ['Severe', 'High', 'Medium', 'Low', 'Slight']; D = s.T['dark']
    mid = lambda a, b: (gx + (a + .5) * cw, gy + (4 - b + .5) * ch); ways = [(mid(r['p'], r['i']), mid(*r['to'])) for r in d['risks']]
    def corner(i, j):
        "The corner of a cell that no arrow passes."
        for an, al in (('b', 'r'), ('t', 'l'), ('t', 'r'), ('b', 'l')):
            x, y = gx + j * cw + (cw - .26 if al == 'r' else .04), gy + i * ch + (ch - .20 if an == 'b' else .02); P = [(p[0] + (q[0] - p[0]) * z / 80, p[1] + (q[1] - p[1]) * z / 80) for p, q in ways for z in range(81)]
            if not any(x - .02 < u < x + .24 and y - .02 < w_ < y + .20 for u, w_ in P): break
        return an, al
    for i in range(n):
        for j in range(n): (an, al), v = corner(i, j), (j + 1) * (n - i); q = 7 if v < 5 else 17 if v < 10 else 30 if v < 15 else 42; s.sp(f'{Im[i]}, {Lk[j]}', gx + j * cw + .012, gy + i * ch + .012, cw - .024, ch - .024, squircle(.05, ch - .024), grad([(0, ('a1', ('lumMod', 90000), ('lumOff', 14000)), q), (100, 'a1', q + 8)], 62), ln('FFFFFF', 85, .75), paras=[para(run(v, 9.5, 'ink'), al)], anchor=an, ins=(.06, .03, .06, .03))
        s.text(f'{Im[i]} label', X + .14, gy + i * ch, .70, ch, [para(run(Im[i], 11, 'ink'), 'r')], 'ctr'); s.text(f'{Lk[i]} label', gx + i * cw, gy + n * ch + .04, cw, .24, [para(run(Lk[i], 11, 'ink'), 'ctr')], 'ctr')
    s.text('Harm axis', X + .14, gy - .20, .70, .2, [para(run('How bad', 11, 'ink', True), 'r')], 'ctr', wrap=False); s.text('Axis', gx, gy + n * ch + .30, n * cw, .28, [para([run('How likely', 11.5, 'ink', True)], 'ctr')], 'ctr'); pts = [(gx, 1), (0, 0)]; ed = [(j, next((i for i in range(n) if (j + 1) * (n - i) < 15), n)) for j in range(n)]; P_ = []
    for j, i in ed: P_ += [(gx + j * cw, gy + i * ch), (gx + (j + 1) * cw, gy + i * ch)]
    P_ = [q for i, q in enumerate(P_) if q[1] > gy + .01 or (i + 1 < len(P_) and P_[i + 1][1] > gy + .01)]; path(s, 'The line', P_, line=ln('ink', 100, 1.75), closed=False); d['line_text'] and s.text('The line text', gx + .06, gy - .02 + ch * 0, 2.0, .24, [para(run(d['line_text'], 11, 'ink', True))], 'ctr', wrap=False)
    R = d['risks']; xy = lambda a, b: (gx + (a + .5) * cw, gy + (4 - b + .5) * ch)
    for q, r in enumerate(R):
        a, b = xy(r['p'], r['i']), xy(*r['to']); s.arrow(f'{r["name"]} plan', *a, *b, HI if q == 0 else 'ink', 100, 1.5 if q == 0 else 1.1, 'sysDash')
    for q, r in enumerate(R): a, b = xy(r['p'], r['i']), xy(*r['to']); disc(s, r['name'] + ' now', *a, q + 1, .40 if q == 0 else .32, q == 0, 14 if q == 0 else 12)
    lx, ly, w2, H2 = 6.92, .42, R_ - 6.92, BOT - .42; panel(s, 'List', lx, ly, w2, H2); rh = H2 / len(R)
    for q, r in enumerate(R): y = ly + q * rh; q and rule(s, f'List rule {q}', lx + .26, y, lx + w2 - .26, y, 28); disc(s, r['name'] + ' number', lx + .46, y + .40, q + 1, .34, q == 0, 13); s.text(r['name'], lx + .80, y + .20, w2 - 1.06, .38, [para(run(r['name'], 16, 'hi' if q == 0 else 'ink', True))], 'ctr'); s.text(r['name'] + ' action', lx + .80, y + .58, w2 - 1.10, .50, [para(run(r['do'], 12.5, 'ink'), line=102)]); s.text(r['name'] + ' owner', lx + .80, y + 1.10, w2 - 1.06, .26, [para([run(r['owner'], 11.5, 'ink', True), run('   ' + r['when'], 11.5, 'soft')])], 'ctr')


def P_table(s, d, k):
    """A real PowerPoint table on glass."""
    head(s, d, k); panel(s, 'Table glass'); C, R = [list(c) for c in d['cols']], d['rows']; tot_ = sum(c[1] for c in C); C[0][1] += tot_ * .045 if not s.T['dark'] and all(d.get('icons') or [guess(plain(str(q[0]))) for q in R]) else 0; x, y, w = L_ + .14, TOP + .06, W_ - .28; hh = .48; rh = (BOT - TOP - hh - .16) / len(R); ws_ = [w * c[1] / sum(q[1] for q in C) - .30 for c in C]; TZ = next((z for z in (19, 18, 17, 16, 15, 14, 13.25) if all(rows(plain(str(v)), z, j == 0, ws_[j]) * step(z) * .0172 + .10 <= rh and max([tw(q, z, j == 0) for q in plain(str(v)).split()] or [0]) <= ws_[j] for r_ in R for j, v in enumerate(r_) if C[j][-1] != 'big')), 12.5); s.T['dark'] or band(s, 'Heading', L_, TOP, W_, hh + .06, .22, True); ic = d.get('icons') or [guess(plain(str(q[0]))) for q in R]; ic = ic if all(ic) and not s.T['dark'] and rh > .42 and ws_[0] > max(tw(plain(str(q[0])), TZ, True) for q in R) + .52 else None; gf = s.sl.shapes.add_table(len(R) + 1, len(C), E(x), E(y), E(w), E(hh + rh * len(R))); gf.name = 'Table (click to edit)'; t = gf.table; tp = t._tbl.tblPr; [tp.remove(c) for c in list(tp)]; tp.set('firstRow', '1'); tp.set('bandRow', '0'); sw = sum(c[1] for c in C)
    for j, c in enumerate(C): t.columns[j].width = E(w * c[1] / sw)
    t.rows[0].height = E(hh)
    for i in range(len(R)): t.rows[i + 1].height = E(rh)
    for i in range(len(R) + 1):
        for j, c in enumerate(C):
            v = c[0] if i == 0 else R[i - 1][j]; al = c[2] if len(c) > 2 else 'l'; tc = t.cell(i, j)._tc; hot = i and i - 1 == d['focus']; st = run(v, min(15, max(12.5, TZ - 2)), 'ink' if s.T['dark'] else 'FFFFFF', True) if i == 0 else run(v, 18, 'hi' if hot else 'ink', font='+mj') if c[-1] == 'big' else run(v, TZ + 1 if j == 0 and TZ < 13 else TZ, 'a1' if hot and j == 0 and not s.T['dark'] else 'ink', j == 0); tx = tc.find(f'{{{AN}}}txBody'); [tx.remove(q) for q in tx.findall(f'{{{AN}}}p')]; tx.append(parse_xml(para(st, al, line=96).replace('<a:p>', f'<a:p xmlns:a="{AN}">', 1)))
            o = tc.find(f'{{{AN}}}tcPr'); o is not None and tc.remove(o); no = lambda q: f'<a:{q} w="0"><a:noFill/></a:{q}>'; b = (f'<a:lnB w="{9525 if i == 0 else 6350}">' + str((solid(('deep', ('lumMod', 60000), ('lumOff', 40000), ('satMod', 50000))) if s.T['dark'] else solid('a1')) if i == 0 else solid(('deep', ('lumMod', 78000), ('lumOff', 20000), ('satMod', 60000))) if s.T['dark'] else solid(lt('a2', 50))) + f'</a:lnB>') if i < len(R) else no('lnB'); tc.append(parse_xml(f'<a:tcPr xmlns:a="{AN}" marL="{E(.62 if ic and j == 0 and i else .13)}" marR="{E(.13)}" marT="{E(.03)}" marB="{E(.03)}" anchor="ctr">{no("lnL")}{no("lnR")}{no("lnT")}{b}{(solid("FFFFFF", 13) if s.T["dark"] else solid("a2", 13)) if hot else "<a:noFill/>"}</a:tcPr>'))

    if ic:
        for i, q in enumerate(R): z = min(.36, rh * .62); lens(s, plain(str(q[0])), x + .14, y + hh + rh * (i + .5) - z / 2, z, ic[i])


    big_c = next((j for j, c in enumerate(C) if c[-1] == 'big'), None)
    if big_c is not None:
        cx = x + w * sum(c[1] for c in C[:big_c]) / sw + .13; cw = w * C[big_c][1] / sw - .26
        for i, r in enumerate(R if all(str(r[big_c]).endswith('%') for r in R) else []): v = float(str(r[big_c]).strip('%')) / 100; yy = y + hh + (i + .5) * rh + .20; s.sp(f'{r[0]} scale', cx, yy, cw, .035, prst('rect'), solid('ink', 18)); s.sp(f'{r[0]} bar', cx, yy, cw * v, .035, prst('rect'), solid(HI if i == d['focus'] else 'a1'))


# ------------------------------------------------------------------ catalogue
def P_kinds(s, d, k):
    head(s, d, k); X, Y, W, H = L_, TOP, W_, BOT - TOP; nc = d.get('across', 4); it = d['items']; nr = math.ceil(len(it) / nc); g = .1767; w, h = (W - g * (nc - 1)) / nc, (H - g * (nr - 1)) / nr
    for i, q in enumerate(it):
        x, y = X + (i % nc) * (w + g), Y + (i // nc) * (h + g); panel(s, q['name'], x, y, w, h, r=.16, lift=.7); s.text(q['name'] + ' name', x + .18, y + .09, w - .3, .26, [para(run(q['name'], 12.5, 'ink', True))], 'ctr'); b = (x + .18, y + .42, w - .36, h - .56)
        if q['kind'] == 'sketch': globals()['K_' + q['draw']](s, q, *b)
        elif q['kind'] == 'graph': draw_tree(s, q, *b, q.get('nw', .66), q.get('nh', .27))
        else: a = {k_: v for k_, v in q.items() if k_ in ('lines', 'focus', 'labels', 'fmt', 'gap', 'lo', 'hi', 'axis')}; a.setdefault('axis', False); chart(s, q['name'], q['kind'], *b, q.get('cats', []), q['series'], sz=9.5, **a)
def draw_tree(s, d, x, y, w, h, nw, nh):
    L, lay, back = place(d['nodes'], d['edges']); N = {n['id']: n for n in d['nodes']}; pos = {}; cw = (w - nw) / max(1, len(L) - 1); at = len(s.root)
    for c, col in enumerate(L):
        for j, i in enumerate(col): n = N[i]; ch = h / len(col); pos[i] = tile(s, n['text'], x + c * cw, y + ch * (j + .5) - nh / 2, nw, nh, n.get('kind', 'task'), '', None, 9.5, r=.05)
    mk = len(s.root); [wire(s, f'Link {j + 1}', pos[e[0]], pos[e[1]], (3, 1), w=1) for j, e in enumerate(d['edges'])]; under(s, at, mk)
def K_gauge(s, q, x, y, w, h):
    R = min(w / 2, h * .98); cx, cy = x + w / 2, y + h; m = 40; v = q['value']; pt = lambda r, a: (cx + r * math.cos(a), cy - r * math.sin(a))
    for i in range(m): on = (i + .5) / m < v; path(s, f'Dial {i + 1}', [pt(R, math.pi * (1 - i / m)), pt(R, math.pi * (1 - (i + .55) / m)), pt(R * .80, math.pi * (1 - (i + .55) / m)), pt(R * .80, math.pi * (1 - i / m))], solid('a1' if on else 'ink', 100 if on else 16))
    a = math.pi * (1 - v); path(s, 'Dial mark', [pt(R * 1.03, a), pt(R * .70, a)], line=ln(HI, 100, 2.5), closed=False); s.text('Dial value', cx - .8, cy - .50, 1.6, .5, [para(big(q['text'], 26, 'hi'), 'ctr')], 'b')
def K_tree(s, q, x, y, w, h):
    it = sorted(q['parts'], key=lambda p: -p[1])
    def cut(L, x, y, w, h, i0):
        if len(L) == 1: c = ('a1', 'a2', 'a5', 'a2')[i0 % 4]; tc = HINK if c == 'a1' else 'FFFFFF'; s.sp(L[0][0], x + .01, y + .01, w - .02, h - .02, prst('rect'), solid('a1' if c == 'a1' else dk('a5', 50) if c == 'a5' else dk('a2', 78 if i0 < 2 else 58)) if s.T['dark'] else solid(dk(c, 90)), paras=[para(run(L[0][0], 9.5, tc if s.T['dark'] else 'FFFFFF', True), line=90), para(run(f'{L[0][1]}%', 9.5, tc if s.T['dark'] else 'FFFFFF'))], anchor='t', ins=(.07, .04, .02, 0)); return
        t = sum(p[1] for p in L); a = 0; k = 0
        while k < len(L) - 1 and (k == 0 or a + L[k][1] <= t / 2): a += L[k][1]; k += 1
        f = a / t; (cut(L[:k], x, y, w * f, h, i0), cut(L[k:], x + w * f, y, w * (1 - f), h, i0 + k)) if w >= h else (cut(L[:k], x, y, w, h * f, i0), cut(L[k:], x, y + h * f, w, h * (1 - f), i0 + k))
    cut(it, x, y, w, h, 0)
def K_mind(s, q, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2; n = len(q['parts'])
    for i, t in enumerate(q['parts']): L = i % 2 == 0; r = i // 2; m = math.ceil(n / 2) if L else n // 2; bw = .68; bx = x if L else x + w - bw; by = y + h * (r + .5) / m; ex = bx + bw if L else bx; path(s, f'{t} branch', [(cx, cy), ((cx + ex) / 2, cy, (cx + ex) / 2, by, ex, by)], line=ln('a1', 90, 1.25), closed=False); tile(s, t, bx, by - .125, bw, .25, 'task', '', None, 9.5, r=.05)
    tile(s, q['core'], cx - .44, cy - .17, .88, .34, 'hot', '', None, 10.5, r=.07)
def K_venn(s, q, x, y, w, h):
    r = min(h / 2, w * .27); cx, cy = x + w / 2, y + h / 2
    for i, dx in enumerate((-.60, .60)): s.sp(q['parts'][i], cx + dx * r - r, cy - r, 2 * r, 2 * r, prst('ellipse'), solid(('a1', 'a2')[i], 46), ln('FFFFFF', 60, .75)); s.text(q['parts'][i] + ' label', cx + dx * r * 1.75 - .5, cy - .13, 1.0, .26, [para(run(q['parts'][i], 10.5, 'ink', True), 'ctr')], 'ctr')
    s.text('Shared', cx - .3, cy - .13, .6, .26, [para(run(q['parts'][2], 10.5, 'ink', True), 'ctr')], 'ctr')
def K_cycle(s, q, x, y, w, h):
    n = len(q['parts']); cx, cy = x + w / 2, y + h / 2; rx, ry = w * .36, h * .42; pt = lambda a: (cx + rx * math.sin(a), cy - ry * math.cos(a)); s.sp('Ring', cx - rx, cy - ry, 2 * rx, 2 * ry, prst('ellipse'), NOFILL, ln('a1', 90, 1.5))
    for i in range(n): a = 2 * math.pi * (i + .5) / n; p, b = pt(a), pt(a + .02); an = math.degrees(math.atan2(b[1] - p[1], b[0] - p[0])); s.sp(f'Turn {i + 1}', p[0] - .055, p[1] - .055, .11, .11, prst('triangle'), solid('a1'), rot=an + 90)
    for i, t in enumerate(q['parts']): p = pt(2 * math.pi * i / n); tile(s, t, p[0] - .34, p[1] - .13, .68, .26, 'primary' if i == 0 else 'task', '', None, 9.5, r=.05)
def K_time(s, q, x, y, w, h):
    n = len(q['parts']); cy = y + h * .52; s.arrow('Time line', x, cy, x + w, cy, 'ink', 90, 1.25)
    for i, (t, u) in enumerate(q['parts']): px = x + w * (i + .5) / n; up = i % 2 == 0; rule(s, f'{t} stem', px, cy, px, cy + (-.20 if up else .20), 80, .75); dot(s, t + ' point', px, cy, .13, HI if i == n - 1 else 'a1'); s.text(t, px - .55, cy - .55 if up else cy + .20, 1.1, .34, [para(run(t, 10.5, 'ink', True), 'ctr', line=92), para(run(u, 9.5, 'soft'), 'ctr', line=92)], 'ctr')
def K_quad(s, q, x, y, w, h):
    for i in range(4): s.sp(f'Quarter {i + 1}', x + (i % 2) * w / 2 + .01, y + (i // 2) * h / 2 + .01, w / 2 - .02, h / 2 - .02, prst('rect'), solid('a1', (46, 28, 18, 8)[i]), paras=[para(run(q['parts'][i], 10, 'ink', True))], anchor='t', ins=(.08, .04, 0, 0))
    for i, (a, b, r) in enumerate(q['dots']): dot(s, f'Item {i + 1}', x + a * w, y + b * h, r, 'a1' if i else HI)
def K_lanes(s, q, x, y, w, h):
    n = 3; lh = h / n; b = []; [rule(s, f'Lane {i + 1}', x, y + i * lh, x + w, y + i * lh, 40) for i in range(n + 1)]; at = len(s.root); cw = w / 4
    for i, (c, r) in enumerate(((0, 0), (1, 1), (2, 1), (2, 2), (3, 0))): b.append(tile(s, q['parts'][i], x + c * cw + .05, y + r * lh + .045, cw - .16, lh - .09, 'primary' if i in (0, 4) else 'task', '', None, 9.5, r=.05))
    mk = len(s.root); [wire(s, f'Lane link {i + 1}', b[a], b[c], sd, w=1) for i, (a, c, sd) in enumerate(((0, 1, (3, 0)), (1, 2, (3, 1)), (2, 3, (2, 0)), (3, 4, (3, 2))))]; under(s, at, mk)
def K_seq(s, q, x, y, w, h):
    xs = [x + w * (.14 + .36 * i) for i in range(3)]; [rule(s, f'Line {i + 1}', xs[i], y + .26, xs[i], y + h, 45) for i in range(3)]; [tile(s, t, xs[i] - .36, y - .02, .72, .26, 'primary' if i == 1 else 'task', '', None, 9.5, r=.05) for i, t in enumerate(q['parts'])]; ys = [y + .26 + (h - .26) * (i + .75) / 4.4 for i in range(4)]; s.sp('Work 1', xs[1] - .035, ys[0], .07, ys[3] - ys[0], prst('rect'), solid('a1')); s.sp('Work 2', xs[2] - .035, ys[1], .07, ys[2] - ys[1], prst('rect'), solid(HI))
    for i, (a, c, r) in enumerate(((0, 1, 0), (1, 2, 0), (2, 1, 1), (1, 0, 1))): dr = 1 if c > a else -1; s.arrow(f'Call {i + 1}', xs[a] + dr * .04 * (a > 0), ys[i], xs[c] - dr * .04, ys[i], 'ink', 90, 1.1, 'dash' if r else None)


def end_foot(s, q, x, y, w, first=True):
    pale = not first and not s.T['dark'] and s.T.get('parts') != 'deep'; band(s, q['do'] + ' foot', x, y, w, .66, .24, c='pale' if pale else None)
    with (__import__('contextlib').nullcontext() if pale else ondark()): s.text(q['do'] + ' who', x + .32, y, w - .6 if not q['when'] else w * .5, .66, [para(run(q['who'], 15.5 if not q['when'] else 13, 'ink', True))], 'ctr'); q['when'] and s.text(q['do'] + ' when', x + w * .5, y, w * .5 - .32, .66, [para(run(q['when'], 13, 'ink', True), 'r')], 'ctr')
def P_end(s, d, k):
    foot(s, d, k); s.sp('Title', .58, .62, 9.4, 2.1, prst('rect'), paras=rich2(balance(d['title'], 54, 9.2), 54, line=90), anchor='t', ph='<p:ph type="title"/>'); it = d['items']; Y, H, g = 3.28, BOT - 3.28, .1767; w = (W_ - g * (len(it) - 1)) / len(it)
    for j, q in enumerate(it): x = L_ + j * (w + g); hot = j == 0; panel(s, q['do'], x, Y, w, H, r=.24, lift=1.1); s.text(q['do'] + ' number', x + .30, Y + .20, 1, .74, [para(big(j + 1, 46, 'acc'))], 'ctr'); hair(s, q['do'] + ' hair line', [[(x + .98, Y + .57), (x + w - .92, Y + .57)]], 'a2', 50, .5); lens(s, q['do'], x + w - .78, Y + .34, .46, q.get('icon') or guess(q['do'] + ' ' + q['why'], 'check-circle')) if not s.T['dark'] else None; s.text(q['do'] + ' text', x + .32, Y + 1.00, w - .6, 1.85, [para(big(q['do'], min(fit(z['do'], 30, w - .62, 20) for z in it)), line=92, after=6), para(run(q['why'], min(18, most(q['why'], 18, w - .66, 4, 13, False)), 'soft'), line=102)]); end_foot(s, q, x, Y + H - .66, w, j == 0)


# ------------------------------------------------------------------ the deck
from journey import P_journey, P_phones
from combo import P_combo, more_pages
from extra import P_batch, P_cards, P_versus


def last_(sl):
    """The last page keeps its lines, but they fade out where the title stands."""
    L = balance(sl['title'], 54, 9.2).split('\n'); w = max(tw(plain(q), 54, True) * (1.14 if CUR.get('serif') else 1) for q in L); return f'last:{min(.92, (.58 + min(w, 9.4)) / 13.333 + .02):.3f}:{(.62 + .80 * max(len(L), math.ceil(w / 9.3)) + .10) / 7.5:.3f}'
def on_top(s):
    """The white footer band lies above the shadows of the page."""
    nm = lambda e: next((q.get('name') for q in e.iter('{*}cNvPr')), ''); R = list(s.root); i = next((i for i, e in enumerate(R) if nm(e) == 'Footer band'), None)
    if i is None: return
    j = next(q for q in range(i, len(R)) if nm(R[q]) == 'Page'); [s.root.append(e) for e in R[i:j + 1]]


class Folio(Deck):
    def __init__(d, spec, look, art, brand_=None): d.look = look; super().__init__(spec, palette(look, brand_), art); d.prs.core_properties.keywords = f'opaline:{look["seed"]}'
    def wall(d, k, level='page'):
        L = d.look; sd = seed_of(f'{L["seed"]}|{k}'); key = f'{level[0]}{sd:08x}{int(L["light"])}{L["pal"]["fill"]}{L["pal"]["accent"]}{L["pal"]["power"]:g}{L["pal"].get("tex", "silk")}{L["pal"].get("base", 0)}'; a, b = f'{d.art}/{key}.jpg', f'{d.art}/{key}-frost.jpg'
        if not os.path.exists(b): im = field(2240, 1260, L['pal'], sd, L['light'], level, 'left'); save(im, a, 93); save(frost(im, 40, 1.12, -.04 if not L['light'] else .22, cap=88 if not L['light'] else None), b, 92)
        return a, b
    def build(d, out):
        d.spec = dict(d.spec, slides=[q for q in d.spec['slides'] if q['page'] != 'text'])
        d.ground(d.wall('new', 'page')[0]); d.jumps = []
        home = d.look, d.T, d.on; other = {}; d.T['pages'] = {}
        for k, sl in enumerate(d.spec['slides'], 1): d.wear(sl.get('look'), k, home, other); s = Slide(d, d.wall(sl.get('light', k), last_(sl) if sl['page'] == 'end' else 'front' if sl['page'] in ('cover', 'section') and not sl.get('picture') else 'page')); globals()['P_' + sl['page']](s, sl, k); B_ = d.T['brand']; band = B_ and d.T['shade'] and not B_.get('logo_dark'); band and on_top(s); B_ and not (band and sl['page'] in ('cover', 'section')) and stripe(s, 0, 6.985 if band else s.H - .035, s.W); s.morph(); d.finish(s, sl)
        d.look, d.T, d.on = home; mood(d.T)
        S = list(d.prs.slides)
        for s, nm, i in d.jumps:
            r = s.sl.part.relate_to(S[i - 1].part, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide'); c = next(e for e in s.root.iter(qn('p:cNvPr')) if e.get('name') == nm); c.insert(0, parse_xml(f'<a:hlinkClick xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:id="{r}" action="ppaction://hlinksldjump"/>'))
        d.prs.save(out); return out
    def wear(d, words, k, home, other):
        """Puts page k in its own look, when the content names one."""
        d.look, d.T, d.on = home
        if words:
            if words not in other:
                from light import direction
                L = direction(d.spec['title'].replace('**', ''), words); L['pal']['tex'] = home[0]['pal'].get('tex', 'silk'); B = home[1]['brand']; T = palette(L, B and {a: b for a, b in B.items() if a not in ('light', 'dark', 'day')}); d.look, d.T = L, T; other[words] = L, T, d.another(T, d.wall('new', 'page')[0])
            d.look, d.T, d.on = other[words]; home[1]['pages'][k] = d.T
        mood(d.T)
    def finish(d, s, sl):
        """Alternative text, the title read first, and notes for the speaker."""
        t = plain(sl['title']); r = s.root; ti = next((e for e in r.iter('{*}sp') if e.find('.//{*}ph') is not None), None)
        if ti is not None: r.remove(ti); g = next((e for e in r if e.find('.//{*}cNvPr') is not None and e.find('.//{*}cNvPr').get('name') == 'Title card'), None); r.insert(3 if g is None else list(r).index(g) + 1, ti)
        for e in r.iter('{*}graphicFrame'): c = e.find('.//{*}cNvPr'); c.set('descr', f'{re.sub(r" [(].*", "", c.get("name"))}. {t}')
        s.sl.notes_slide.notes_text_frame.text = sl.get('notes') or '\n'.join(q for q in (t, sl['lead'], *s.left, sl['note']) if q)


more_pages(globals())
