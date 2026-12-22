"""Checks a finished deck: unique part numbers, lines glued to real parts, no line across words or boxes, words that fit, contrast."""
import re, sys
from pptx import Presentation
from base import step
from kit import tw as tw_
from color import ratio
P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'; A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'; K = 914400
def tw(t, sz, b=False): return tw_(t, sz, b) * sz / step(sz)     # sizes read from a file are final


def poly(q):
    """The path a glued line really takes, from its preset, turn and flips."""
    x = q.find(P + 'spPr'); f = x.find(A + 'xfrm'); o, e = f.find(A + 'off'), f.find(A + 'ext'); X, Y, W, H = (int(v) / K for v in (o.get('x'), o.get('y'), e.get('cx'), e.get('cy'))); g = x.find(A + 'prstGeom').get('prst'); m = x.find('.//' + A + 'gd'); b = int(m.get('fmla').split()[-1]) / 100000 if m is not None else .5
    pt = {'line': [(0, 0), (1, 1)], 'straightConnector1': [(0, 0), (1, 1)], 'bentConnector2': [(0, 0), (1, 0), (1, 1)], 'bentConnector3': [(0, 0), (b, 0), (b, 1), (1, 1)]}.get(g, [(0, 0), (1, 1)]); cx, cy = X + W / 2, Y + H / 2; r = int(f.get('rot', 0)) // 5400000 % 4; out = []
    for u, v in pt:
        u, v = (1 - u if f.get('flipH') == '1' else u) - .5, (1 - v if f.get('flipV') == '1' else v) - .5; a, c = u * W, v * H
        for _ in range(r): a, c = -c, a
        out.append((cx + a, cy + c))
    return out
def cuts(a, b, B, m=.02):
    """Does the straight piece a to b pass through box B?"""
    x0, y0, x1, y1 = B[0] + m, B[1] + m, B[2] - m, B[3] - m
    if min(abs(a[0] - b[0]), abs(a[1] - b[1])) > .05: return any(x0 < a[0] + (b[0] - a[0]) * i / 200 < x1 and y0 < a[1] + (b[1] - a[1]) * i / 200 < y1 for i in range(201))
    return x1 > x0 and y1 > y0 and min(a[0], b[0]) < x1 and max(a[0], b[0]) > x0 and min(a[1], b[1]) < y1 and max(a[1], b[1]) > y0
def words(q, x, y, w, h):
    """The box the words really fill, and how tall they stand."""
    tb = q.find(P + 'txBody'); bp = tb.find(A + 'bodyPr'); l, t, r, b = (int(bp.get(k, 0)) / K for k in ('lIns', 'tIns', 'rIns', 'bIns')); room = max(.05, w - l - r); mw = mh = 0; al = 'l'
    for p in tb.findall(A + 'p'):
        rs = p.findall(A + 'r')
        if not rs: continue
        pr = p.find(A + 'pPr'); al = pr.get('algn', 'l') if pr is not None else 'l'; sz = max(int(z.find(A + 'rPr').get('sz')) / 100 for z in rs); ls = pr.find(f'{A}lnSpc/{A}spcPct') if pr is not None else None; k = int(ls.get('val')) / 100000 if ls is not None else 1; W = last = 0; n = 1; long = 0
        for z in rs:
            f = z.find(A + 'rPr'); s_, bd, mono = int(f.get('sz')) / 100, f.get('b') == '1', any('Consolas' in (e.get('typeface') or '') for e in f.iter(A + 'latin'))
            for v in re.findall(r'\S+\s*|\s+', z.find(A + 't').text or ''):
                ww = len(v) * s_ * .55 / 72 if mono else tw(v, s_, bd) + int(f.get('spc', 0)) / 7200 * len(v); u = len(v.rstrip()) * s_ * .55 / 72 if mono else tw(v.rstrip(), s_, bd)
                if bp.get('wrap') != 'none' and W and W + u > room + .025: long = max(long, last); W = 0; n += 1
                last = W + u; W += ww
        mw = max(mw, last if rs else 0, long); mh += n * sz * 1.2 * k / 72
    if not mw: return None
    X = x + l if al == 'l' else x + w - r - mw if al == 'r' else x + l + (room - mw) / 2; an = bp.get('anchor', 't'); Y = y + t if an == 't' else y + h - b - mh if an == 'b' else y + t + (h - t - b - mh) / 2; return (X, Y, X + mw, Y + mh), mw - room if bp.get('wrap') != 'none' else 0, mh - (h - t - b)
def table_tall(gf):
    """How far a table grows past the height it was given."""
    tb = gf.find('.//' + A + 'tbl'); cols = [int(c.get('w')) / K for c in tb.iter(A + 'gridCol')]; over = 0
    for r in tb.findall(A + 'tr'):
        need = 0
        for w, c in zip(cols, r.findall(A + 'tc')):
            pr = c.find(A + 'tcPr'); l, rr, t, b = (int((pr.get(k) if pr is not None else None) or d) / K for k, d in (('marL', 91440), ('marR', 91440), ('marT', 45720), ('marB', 45720))); h = 0
            for p in c.iter(A + 'p'):
                z = p.findall(A + 'r'); sz = max([int(q.find(A + 'rPr').get('sz', 1200)) / 100 for q in z] or [0]); h += -(-sum(tw(q.find(A + 't').text or '', sz, True) for q in z) // max(.1, w - l - rr)) * sz * 1.2 / 72
            need = max(need, h + t + b)
        over += max(0, need - int(r.get('h')) / K)
    return over
def theme(prs, m=None):
    """The theme colours of a file, and whether it is dark."""
    from lxml import etree
    m = m or prs.slide_masters[0]; t = next(r.target_part for r in m.part.rels.values() if r.reltype.endswith('/theme')); s = etree.fromstring(t.blob).find('.//' + A + 'clrScheme'); return dict(scheme={e.tag.split('}')[1]: e[0].get('val') if e[0].get('val') and len(e[0].get('val')) == 6 else e[0].get('lastClr', '000000') for e in s}, dark=m._element.find(P + 'clrMap').get('bg1') == 'dk1')
def contrast(prs):
    """Words against what really lies behind them, layer by layer: 4.5 to 1, and 3 to 1 for large type. Edge light is allowed a little."""
    import math; from scene import Reader, flatten; from pixels import picture, resize, BOX; from forms import flat
    T = theme(prs); rd = Reader(T); bad = []; hx = lambda c: [int(c[i:i + 2], 16) for i in (0, 2, 4)]
    def inside(it, u, v):
        if 'poly' not in it: it['poly'] = flat([g for p in it['paths'] for g in p], 6)
        n = 0
        for r in it['poly']:
            for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]): n += (y0 > v) != (y1 > v) and u < (x1 - x0) * (v - y0) / (y1 - y0) + x0
        return n % 2
    def at(f, u, v, w, h):
        if f[0] == 'solid': return hx(f[1]), f[2]
        if len(f) > 3: (cx, cy), R = f[3], math.hypot(max(f[3][0], 1 - f[3][0]) * w, max(f[3][1], 1 - f[3][1]) * h) or 1; t = math.hypot(u - cx * w, v - cy * h) / R
        else: a = math.radians(f[2]); c, z = math.cos(a), math.sin(a); L = abs(w * c) + abs(h * z) or 1; t = .5 + ((u - w / 2) * c + (v - h / 2) * z) / L
        S = f[1]; t = max(S[0][0], min(S[-1][0], t))
        for (p, a, x), (q, b, y) in zip(S, S[1:]):
            if p <= t <= q: k = (t - p) / (q - p) if q > p else 0; A_, B_ = hx(a), hx(b); return [m + (o - m) * k for m, o in zip(A_, B_)], x + (y - x) * k
        return hx(S[-1][1]), S[-1][2]
    for n, sl in enumerate(prs.slides, 1):
        T = theme(prs, sl.slide_layout.slide_master); rd = Reader(T); L = rd.page(sl)['items']; w = next((q for q in L if q['k'] == 'pic' and q['name'].startswith('Wallpaper')), None)
        if w is None: continue
        im = resize(picture(w['blob']), (96, 54), BOX)
        for i, it in enumerate(L):
            if it['k'] != 'shape' or not it.get('text'): continue
            r = [z for p in it['text'] for z in p['runs'] if z['t'].strip()]
            if not r: continue
            al = it['text'][0]['al']; cy = it['y'] + (min(it['h'] / 2, r[0]['sz'] / 72 * .7) if it['anchor'] == 't' else it['h'] / 2 if it['anchor'] == 'ctr' else it['h'] - min(it['h'] / 2, r[0]['sz'] / 72 * .7)); I = it['ins']; wd = min(it['w'] - I[0] - I[2], sum(tw_(z['t'], z['sz'], z['b']) for z in it['text'][0]['runs'])); x0 = it['x'] + (I[0] if al == 'l' else it['w'] - I[2] - wd if al == 'r' else I[0] + (it['w'] - I[0] - I[2] - wd) / 2); low = 99
            for k in (.15, .5, .85):
                X_, Y_ = x0 + wd * k, cy; c = [float(v) for v in im[max(0, min(53, int(Y_ / 7.5 * 54))), max(0, min(95, int(X_ / 13.333 * 96)))]]; wall = list(c)
                for q in L[:i + 1]:
                    if q['k'] != 'shape' or not (q['x'] <= X_ <= q['x'] + q['w'] and q['y'] <= Y_ <= q['y'] + q['h']) or not (q['fill'] or q['bg']) or q.get('rot') or not inside(q, X_ - q['x'], Y_ - q['y']): continue
                    if q['bg']: c = list(wall); continue
                    v, a = at(q['fill'], X_ - q['x'], Y_ - q['y'], q['w'], q['h']); c = [m + (o - m) * a for m, o in zip(c, v)]
                z = it['text'][0]['runs'][0]; ink = [m + (o - m) * z['a'] for m, o in zip(c, hx(z['c']))]; low = min(low, ratio(*('%02X%02X%02X' % tuple(round(max(0, min(255, e))) for e in q) for q in (c, ink))))
            big_ = z['sz'] >= 18 or z['b'] and z['sz'] >= 14; low < (2.8 if big_ else 4.1) and bad.append((n, 'weak contrast', f'{it["name"]} at {low:.1f} to 1'))
    return bad
def check(path):
    prs = Presentation(path); SW, SH = prs.slide_width / K, prs.slide_height / K; bad = []
    for n, sl in enumerate(prs.slides, 1):
        root = sl.shapes._spTree; ids = [e.get('id') for e in root.iter(P + 'cNvPr')]; [bad.append((n, 'number used twice', i)) for i in {i for i in ids if ids.count(i) > 1}]; box, txt, lines, loose, home, plates = {}, [], [], [], {}, []; group = lambda q: next((a.find('.//' + P + 'cNvPr').get('id') for a in q.iterancestors(P + 'grpSp')), None)
        for z_, q in enumerate(list(root.iter(P + 'sp', P + 'cxnSp', P + 'graphicFrame'))):
            c = q.find('.//' + P + 'cNvPr'); nm = c.get('name'); f = q.find(P + 'xfrm') if q.tag == P + 'graphicFrame' else q.find(f'{P}spPr/{A}xfrm')
            if f is None: continue
            x, y, w, h = (int(v) / K for v in (f[0].get('x'), f[0].get('y'), f[1].get('cx'), f[1].get('cy'))); over = max(-x, -y, x + w - SW, y + h - SH); g = group(q)
            if q.tag == P + 'graphicFrame':
                t = table_tall(q) if q.find('.//' + A + 'tbl') is not None else 0; (over > .02 or y + h + t > SH - .5) and bad.append((n, 'runs off the page', nm)); continue
            if q.tag == P + 'cxnSp':
                a, b = q.find('.//' + A + 'stCxn'), q.find('.//' + A + 'endCxn')
                if a is None: al = q.find(f'.//{A}ln//{A}alpha'); (al is None or int(al.get('val')) >= 25000) and loose.append((nm, g, poly(q), z_)); continue
                lines.append((nm, poly(q), a.get('id'), b.get('id'), z_)); [bad.append((n, 'line ends on nothing', nm)) for e in (a, b) if e.get('id') not in ids]; continue
            home[c.get('id')] = g; over > .02 and q.find(P + 'txBody') is not None and any((t.text or '').strip() for t in q.iter(A + 't')) and bad.append((n, 'runs off the page', nm))
            nm.endswith((' plate', ' base')) and plates.append((z_, (x, y, x + w, y + h)))
            if nm.endswith(' base'): box[c.get('id')] = (nm[:-5], (x, y, x + w, y + h))
            z = words(q, x, y, w, h) if q.find(P + 'txBody') is not None else None
            if z:
                full = any(q.find(P + 'spPr').find(A + k) is not None for k in ('solidFill', 'gradFill')); txt.append((nm, z[0], g, z_ if full else -1, z_)); z[1] > .03 and bad.append((n, 'words wider than their box', f'{nm} by {z[1]:.2f} in')); z[2] > .07 and bad.append((n, 'words taller than their box', f'{nm} by {z[2]:.2f} in')); (z[0][2] > SW + .01 or z[0][3] > SH + .01) and bad.append((n, 'runs off the page', nm))
        for nm, p, a, b, o in lines:
            for u, v in zip(p, p[1:]): [bad.append((n, 'line crosses a box', f'{nm}: {t}')) for i, (t, B) in box.items() if i not in (a, b) and (home.get(i) is None or home[i] not in (home.get(a), home.get(b))) and cuts(u, v, B)]; [bad.append((n, 'line crosses words', f'{nm}: {t}')) for t, B, _, f, _ in txt if f < o and cuts(u, v, B, .03)]
        for nm, g, p, o in loose:
            if len(p) == 2 and max(abs(p[0][0] - p[1][0]), abs(p[0][1] - p[1][1])) > .3: [bad.append((n, 'rule runs through words', f'{nm}: {t}')) for t, B, h, f, z in txt if cuts(p[0], p[1], B, .04) and f < min(o, 1e9) and not (f >= 0 and z > o) and not (g is not None and g == h) and not any(o < v < z and C[0] < B[0] + .05 and C[2] > B[2] - .05 and C[1] < B[1] + .05 and C[3] > B[3] - .05 for v, C in plates)]
        for i, (a, B, _, f, z) in enumerate(txt):
            for b, C, _, f2, z2 in txt[i + 1:]: dx, dy = min(B[2], C[2]) - max(B[0], C[0]), min(B[3], C[3]) - max(B[1], C[1]); dx > .04 and dy > .06 and f2 < 0 and bad.append((n, 'words over words', f'{a} and {b}'))
    return bad + contrast(prs)


if __name__ == '__main__':
    r = check(sys.argv[1]); [print(f'page {a}: {b}: {c}') for a, b, c in r]; print(f'{len(r)} to look at'); sys.exit(bool(r))
