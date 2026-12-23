"""The free page. Any parts, anywhere on a grid, joined by lines: the way to build a page that has no name yet.

{"page": "combo", "title": "...", "grid": [12, 6], "parts": [{"at": [0, 0, 4, 2], "kind": "box", ...}], "links": [...]}

"at" is [column, row, columns wide, rows high]; fractions are fine. A new kind of part is one function in PARTS.
A new kind of page is one file in the folder pages/ (or in the folder that OPALINE_PAGES names)."""
import glob, importlib.util, os
import content
from kit import *
from journey import phone

GAP = .16
TONES = dict(clear='task', main='primary', highlight='hot', decision='decision', good='end', quiet='ghost')


def _room(s, q, x, y, w, h, nm):
    """A sheet of glass with its heading. Returns what is left inside."""
    pane(s, nm, x, y, w, h, min(.18, h * .2), lift=.8); p = .22
    if q.get('name'): s.text(nm + ' name', x + p, y + .11, w - 2 * p, .30, [para(run(q['name'], fit(q['name'], 14, w - 2 * p, 10, True), 'ink', True))], 'ctr', wrap=False); q.get('sub') and s.text(nm + ' note', x + p, y + .38, w - 2 * p, .24, [para(run(q['sub'], 11, 'soft'))], 'ctr', wrap=False)
    t = (.46 if q.get('name') else .16) + (.20 if q.get('sub') else 0); return x + p, y + t, w - 2 * p, h - t - .16
def box(s, q, x, y, w, h, nm):
    """One glass part. tone: clear, main, highlight, decision, good or quiet. foot: [fact, small word]."""
    a = (s, nm, x, y, w, h, TONES[q.get('tone', 'clear')], q.get('sub', ''), q.get('icon') or guess(nm + ' ' + q.get('sub', ''), 'cube-transparent')); z = q.get('size', 14)
    return card(*a, q.get('no'), q.get('meta', ''), q.get('foot'), sz=z) if h >= .92 else tile(*a, sz=z)
def words(s, q, x, y, w, h, nm):
    """Words straight on the page: a heading line and a paragraph."""
    with lift(): P = ([para(big(q['name'], q.get('size', 28)), line=94, after=4)] if q.get('name') else []) + [rich(t, q.get('text_size', 15), 'soft', line=106, after=4) for t in str(q.get('text', '')).split('\n') if t]; s.text(nm, x, y, w, h, P, q.get('anchor', 't'))
def number(s, q, x, y, w, h, nm):
    """One figure in large type with what it means."""
    X, Y, W, H = _room(s, {k: v for k, v in q.items() if k != 'sub'}, x, y, w, h, nm); z = fit(str(q['value']), min(60, H * 40), W, 18); c = dict(highlight='hi', good='mute').get(q.get('tone'), 'ink'); s.text(nm + ' value', X, Y, W, z / 72 * 1.12, [para(big(str(q['value']), z, c), line=88)], 'ctr', wrap=False); q.get('sub') and s.text(nm + ' words', X, Y + z / 72 * 1.14, W, max(.24, H - z / 72 * 1.14), [para(run(q['sub'], 12.5, 'soft'), line=98)])
def items(s, q, x, y, w, h, nm):
    """Rows of a name, a value and an icon: [name, value?, icon?]."""
    X, Y, W, H = _room(s, q, x, y, w, h, nm); R = [list(r) if isinstance(r, (list, tuple)) else [r] for r in q['items']]; rh = min(.62, H / len(R)); d = min(.34, rh * .66)
    for i, r in enumerate(R): yy = Y + i * rh; i and rule(s, f'{nm} rule {i}', X, yy, X + W, yy, 26); v = str(r[1]) if len(r) > 1 and r[1] not in (None, '') else ''; vw = min(W * .5, tw(v, 14, True) + .1) if v else 0; lens(s, f'{nm} {i + 1}', X + .03, yy + rh / 2 - d / 2, d, (r[2] if len(r) > 2 and r[2] else None) or guess(str(r[0]), 'check')); s.text(f'{nm} {i + 1} name', X + d + .16, yy, W - d - .2 - vw, rh, [rich(str(r[0]), most(str(r[0]), 14, W - d - .25 - vw, 2 if rh > .5 else 1, 10, False), 'ink', line=94)], 'ctr'); v and s.text(f'{nm} {i + 1} value', X + W - vw, yy, vw, rh, [para(run(v, fit(v, 14, vw, 10, True), 'ink', True), 'r')], 'ctr', wrap=False)
def bars(s, q, x, y, w, h, nm):
    """Bars to one scale: [name, number, tone?]. unit is written after each number."""
    X, Y, W, H = _room(s, q, x, y, w, h, nm); R = q['items']; rh = min(.72, H / len(R)); mx = max(r[1] for r in R) or 1; vw = max(tw(f'{r[1]:,g}{q.get("unit", "")}', 13, True) for r in R) + .1
    for i, r in enumerate(R): yy = Y + i * rh; b = min(.24, rh * .36); s.text(f'{nm}: {r[0]}', X, yy, W - vw, rh - b - .08, [para(run(r[0], 12.5, 'ink'))], 'b', wrap=False); by = yy + rh - b - .04; groove(s, f'{nm}: {r[0]} track', X, by, W - vw - .06, b); slab(s, f'{nm}: {r[0]} bar', X, by, max(.05, (W - vw - .06) * r[1] / mx), b, dict(highlight='a3', good='mute', clear='a2').get(r[2] if len(r) > 2 else '', 'a1' if r[1] == mx else 'a2')); s.text(f'{nm}: {r[0]} value', X + W - vw, by - .06, vw, b + .12, [para(run(f'{r[1]:,g}{q.get("unit", "")}', 13, 'ink', True), 'r')], 'ctr', wrap=False)
def graph_(s, q, x, y, w, h, nm):
    """A live chart: draw is column, stacked, bar, line, area, doughnut, radar, scatter or bubble."""
    X, Y, W, H = _room(s, q, x, y, w, h, nm); a = {k: v for k, v in q.items() if k in ('lines', 'focus', 'labels', 'fmt', 'gap', 'lo', 'hi', 'axis', 'legend')}; a.setdefault('axis', True); chart(s, nm, q.get('draw', 'column'), X, Y, W, H, q.get('cats', []), [tuple(z) for z in q['series']], sz=10, **a)
def sketch(s, q, x, y, w, h, nm):
    """A small drawing: draw is gauge, tree, mind, venn, cycle, time, quad, lanes or seq."""
    import deck; q.setdefault('text', f'{q.get("value", 0)}{q.get("unit", "%")}'); q = dict(q, value=q['value'] / 100) if q.get('value', 0) > 1 else q; getattr(deck, 'K_' + q['draw'])(s, q, *_room(s, q, x, y, w, h, nm))
def steps(s, q, x, y, w, h, nm):
    """Numbered steps, down the page or across it: [name, detail?]."""
    X, Y, W, H = _room(s, q, x, y, w, h, nm); R = [list(r) if isinstance(r, (list, tuple)) else [r] for r in q['items']]; n = len(R); across = w > h * 1.6 and q.get('across', True)
    if across and H < .98:  # a low strip: the words stand beside the numbers
        cw = W / n; z = min(14, *(fit(r[0], 14, cw - .50, 10, True) for r in R)); z2 = min([12] + [fit(r[1], 12, cw - .50, 9) for r in R if len(r) > 1])
        for i, r in enumerate(R): cx = X + i * cw + .16; disc(s, f'{nm} {i + 1}', cx, Y + H / 2, i + 1, .30, i == q.get('focus', -1), 12.5); s.text(f'{nm} {i + 1} words', cx + .24, Y - .04, cw - .44, H + .08, [para(run(r[0], z, 'ink', True), line=92)] + ([para(run(r[1], z2, 'soft'), line=94)] if len(r) > 1 and H > .34 else []), 'ctr')
        return
    if not across and H / n < .50:                          # many steps in little height: name and detail on one line
        rh = H / n; z = min(13.5, rh * 40); nw = max(tw(r[0], z, True) for r in R) + .16; z2 = min([12] + [fit(r[1], 12, W - .42 - nw, 9) for r in R if len(r) > 1])
        for i, r in enumerate(R):
            cy = Y + (i + .5) * rh; i < n - 1 and rule(s, f'{nm} rule {i + 1}', X + .42, cy + rh / 2, X + W, cy + rh / 2, 26); disc(s, f'{nm} {i + 1}', X + .15, cy, i + 1, min(.27, rh * .78), i == q.get('focus', -1), min(12, rh * 34)); s.text(f'{nm} {i + 1} words', X + .42, cy - rh / 2, nw, rh, [para(run(r[0], z, 'ink', True))], 'ctr', wrap=False); len(r) > 1 and s.text(f'{nm} {i + 1} detail', X + .42 + nw, cy - rh / 2, W - .42 - nw, rh, [para(run(r[1], z2, 'soft'), 'r')], 'ctr', wrap=False)
        return
    for i, r in enumerate(R):
        if across: cw = W / n; cx, cy = X + i * cw + .18, Y + .20; i < n - 1 and s.arrow(f'{nm} line {i + 1}', cx + .22, cy, cx + cw - .22, cy, 'a2', 80, 1.25); a = (X + i * cw, Y + .44, cw - .14, H - .44)
        else: rh = H / n; cx, cy = X + .17, Y + i * rh + .20; i < n - 1 and rule(s, f'{nm} line {i + 1}', cx, cy + .20, cx, cy + rh - .20, 60, 1, c='a2'); a = (X + .46, Y + i * rh + .02, W - .46, rh - .04)
        disc(s, f'{nm} {i + 1}', cx, cy, i + 1, .30, i == q.get('focus', -1), 12.5); s.text(f'{nm} {i + 1} words', *a, [para(run(r[0], 14, 'ink', True), line=94)] + ([para(run(r[1], 12, 'soft'), line=98)] if len(r) > 1 else []))
def screen(s, q, x, y, w, h, nm):
    """A phone. screen holds the same lines as on a phones page."""
    pw = min(w, h * .485); phone(s, nm, x + (w - pw) / 2, y, pw, pw / .485, q['screen'], q.get('tap'))
def image(s, q, x, y, w, h, nm):
    """The user's own picture, whole, inside its place."""
    from PIL import Image; a, b = Image.open(q['path']).size; k = min(w / a, h / b)
    if q.get('frame', q['path'].lower().endswith(('.jpg', '.jpeg'))):           # a photo or a capture lies on the page like a print: a white edge, a fine rim, its own shadow
        e = .035; s.sp(nm + ' print', x + (w - a * k) / 2 - e, y + (h - b * k) / 2 - e, a * k + 2 * e, b * k + 2 * e, prst('roundRect', ('adj', 1400)), solid('FFFFFF'), line_('a2', 34, .5), shadow(s.T['shadow'], 48, .22, .08))
    p = s.sl.shapes.add_picture(q['path'], E(x + (w - a * k) / 2), E(y + (h - b * k) / 2), E(a * k), E(b * k)); p.name = nm; p._element.nvPicPr.cNvPr.set('descr', q.get('alt', nm))
def code(s, q, x, y, w, h, nm):
    """A sample of code: light words on a near-black card, in every look."""
    from content import CODE, tokens; R = q['text'].rstrip('\n').split('\n'); b = .38 if q.get('title') else 0; n = max(map(len, R)) or 1; z = min(q.get('size', 16), (w - .44) * 72 / (n * .612), (h - b - .30) * 72 / (len(R) * 1.24)) - .7; g = squircle(min(.16, h * .1), min(w, h)); c = '000000' if s.T['dark'] else s.T['shadow']
    s.sp(nm + ' ground', x, y, w, h, g, solid(CODE['ground']), line_('FFFFFF', 30, .75), shadow(c, 40, .34, .14))
    if b: s.sp(nm + ' bar', x + .01, y + .01, w - .02, b, squircle(min(.15, b * .5), min(w, b)), solid(CODE['bar'])); s.text(nm + ' title', x + .22, y, w - .44, b, [para(run(q['title'], 12.5, 'FFFFFF', True) + (run('   ' + q['lang'], 11, '9FB0CC') if q.get('lang') else ''))], 'ctr', wrap=False)
    s.text(nm + ' code', x + .22, y + b + .12, w - .44, h - b - .16, [para(''.join(run(v, z, c, font='Consolas') for v, c in tokens(l or ' ')), line=104) for l in R], 't' if b else 'ctr', wrap=False)
from forms import mesh, scene, shape, svg
import forms
PARTS = dict(shape=shape, svg=svg, scene=scene, mesh=mesh, box=box, words=words, number=number, items=items, bars=bars, chart=graph_, sketch=sketch, steps=steps, phone=screen, image=image, code=code)
NEEDS = dict(scene=('items',), mesh=('file',), number=('value',), items=('items',), bars=('items',), chart=('series',), sketch=('draw',), steps=('items',), phone=('screen',), image=('path',), code=('text',))


def check(s, say, icon=None, ends=None):
    g = s.setdefault('grid', [12, 6]); s.setdefault('links', []); ids = []
    for i, q in enumerate(s['parts'], 1):
        q.setdefault('kind', 'box'); q.setdefault('at', [0, 0, 3, 2]); k = q['kind']; nm = name_of(q, i); q.setdefault('id', nm); ids.append(q['id'])
        if k not in PARTS: say(f'"{nm}" is a "{k}". Use one of {", ".join(PARTS)}'); continue
        [say(f'"{nm}" needs "{z}"') for z in NEEDS.get(k, ()) if z not in q]; q.get('tone', 'clear') in TONES or say(f'"{nm}" has tone "{q["tone"]}". Use one of {", ".join(TONES)}'); a = q['at']
        if len(a) != 4 or a[0] < 0 or a[1] < 0 or a[0] + a[2] > g[0] + .01 or a[1] + a[3] > g[1] + .01: say(f'"{nm}" sits outside the {g[0]} by {g[1]} grid')
        icon and k == 'box' and icon(q, nm)
        k in ('shape', 'svg', 'scene', 'mesh') and forms.check(q, nm, say)
        if k == 'code' and 'text' in q:
            R = str(q['text']).split('\n'); u, v = a[2] * 12.25 / g[0] - .60, a[3] * 5.38 / g[1] - .46 - (.38 if q.get('title') else 0)
            if min(u * 72 / (max(map(len, R)) * .612 or 1), v * 72 / (len(R) * 1.24)) < 8.6: say(f'"{nm}" is too long to read here: {len(R)} lines of up to {max(map(len, R))} letters. Give it more room, or show the lines that matter')
    ends and ends(s['links'], ids, lambda q: (q['a'], q['b'])); [q.setdefault('side', [3, 1]) for q in s['links']]
def name_of(q, i): return (q.get('title') or f'Code {i}') if q['kind'] == 'code' else q.get('text') or q.get('name') or f'Part {i}'
def P_combo(s, d, k):
    from deck import head
    L, W = inset(s) if d.get('sheet_under') else (.62, 12.09); head(s, d, k); T, B = 1.60, 6.82
    if d.get('sheet_under') and s.T.get('night'): plate(s)
    nc, nr = d['grid']; cw, ch = (W + GAP) / nc, (B - T + GAP) / nr; pos = {}
    for i, q in enumerate(d['parts'], 1):
        c, r, w, h = q['at']; nm = name_of(q, i); a = (L + c * cw, T + r * ch, w * cw - GAP, h * ch - GAP); s.tree = s.root; s.plated = False; got = PARTS[q['kind']](s, q, *a, nm); s.tree = s.root
        if not got: s.sp(nm + ' anchor', *a, prst('rect')); got = (s.id, *a)
        pos[q['id']] = got
    for j, q in enumerate(d['links']):
        c, w, ds = dict(main=('a1', 2.25, None), hot=('a3', 2.25, None), event=('soft', 1.15, 'dash')).get(q.get('flow'), ('ink', 1.25, None))
        if tuple(q['side']) == (2, 2):                       # back to an earlier part, under both
            from kit import loop
            with lift(): A_, B_ = pos[q['a']], pos[q['b']]; low = loop(s, f'Link {j + 1}', A_, B_, (2, 2), .20, c, 100, max(w, 1.25), ds); q.get('text') and s.text(f'Link {j + 1} label', min(A_[1], B_[1]) + abs(A_[1] - B_[1]) / 2 + A_[3] / 2 - 1.5, low + .01, 3, .22, [para(run(q['text'], 12, 'ink', True), 'ctr')], 'ctr', wrap=False)
            continue
        with lift(): wire(s, f'Link {j + 1}', pos[q['a']], pos[q['b']], tuple(q['side']), c, 100, w, ds, bend=q.get('bend', 50), label=q.get('text', ''), sub=q.get('sub', ''), port=True)


def more_pages(into):
    """Take in every page file from pages/ and from OPALINE_PAGES. A file needs draw(s, d, k); check(d, say) is optional."""
    for f in sorted(q for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pages'), os.environ.get('OPALINE_PAGES', '')) if p for q in glob.glob(os.path.join(p, '*.py'))):
        n = os.path.splitext(os.path.basename(f))[0]
        if n.startswith('_') or n in content.MORE: continue
        sp = importlib.util.spec_from_file_location('page_' + n, f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); content.PAGES.append(n); content.MORE[n] = getattr(m, 'check', lambda d, say: None); into['P_' + n] = m.draw; hasattr(m, 'upright') and into.__setitem__('U_' + n, m.upright)
