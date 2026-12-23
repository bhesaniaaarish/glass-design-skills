"""Any shape. Outlines, whole SVG drawings, solids in depth and mesh files, all drawn as native shapes that can be edited.

Four parts for the free page, each open at one end:
  shape  one outline in glass: a name from OUTLINES, any icon, "points", or an SVG "path"
  svg    a whole SVG drawing, from "path" (a file) or "code"
  scene  solids on a floor: box, cylinder, cone, sphere, pyramid, prism, tube, ring, ramp, steps, or any outline pushed up
  mesh   an .obj or .stl file from a CAD or modelling tool
"""
import math, os, re
import space3d as S3
from kit import *

PI = math.pi
# ------------------------------------------------------------------ outlines: lists of ('M', x, y) ('L', x, y) ('C', x1, y1, x2, y2, x, y) ('Z',)
def poly(P, close=True):
    P = list(P); o = [('M', *P[0])] + [('L', *p) for p in P[1:]] + ([('Z',)] if close else [])
    if S3.ON[0] is not None and close and len(P) > 2 and all(hasattr(p, 'at') for p in P): o = S3.Runs(o); o.runs = [[p.at for p in P]]
    return o
def arc(cx, cy, rx, ry, a, b):
    """A piece of an ellipse as curves, from angle a to b."""
    n = max(1, math.ceil(abs(b - a) / (PI / 2) - 1e-9)); d = (b - a) / n; k = 4 / 3 * math.tan(d / 4); o = []
    for i in range(n): p, q = a + i * d, a + (i + 1) * d; o.append(('C', cx + rx * (math.cos(p) - k * math.sin(p)), cy + ry * (math.sin(p) + k * math.cos(p)), cx + rx * (math.cos(q) + k * math.sin(q)), cy + ry * (math.sin(q) - k * math.cos(q)), cx + rx * math.cos(q), cy + ry * math.sin(q)))
    return o
def oval(cx=.5, cy=.5, rx=.5, ry=.5, back=False): a, b = (0, -2 * PI) if back else (0, 2 * PI); return [('M', cx + rx, cy)] + arc(cx, cy, rx, ry, a, b) + [('Z',)]
def regular(n, turn=0): P = [(math.cos(-PI / 2 + turn + 2 * PI * i / n), math.sin(-PI / 2 + turn + 2 * PI * i / n)) for i in range(n)]; return poly(P)
def star(n=5, inner=.45): return poly([((1 if i % 2 == 0 else inner) * math.cos(-PI / 2 + PI * i / n), (1 if i % 2 == 0 else inner) * math.sin(-PI / 2 + PI * i / n)) for i in range(2 * n)])
def gear(n=10, depth=.18, hole=.34):
    P = []
    for i in range(n):
        a = 2 * PI * i / n; w = 2 * PI / n
        for t, r in ((.0, 1 - depth), (.20, 1 - depth), (.30, 1), (.70, 1), (.80, 1 - depth)): P.append((r * math.cos(a + w * t), r * math.sin(a + w * t)))
    return poly(P) + (oval(0, 0, hole, hole, True) if hole else [])
def pie(a=0, b=270, hole=0):
    a, b = math.radians(a - 90), math.radians(b - 90); o = [('M', math.cos(a), math.sin(a))] + arc(0, 0, 1, 1, a, b)
    return o + ([('L', hole * math.cos(b), hole * math.sin(b))] + arc(0, 0, hole, hole, b, a) if hole else [('L', 0, 0)]) + [('Z',)]
OUTLINES = dict(
    rectangle=lambda q: poly([(0, 0), (1, 0), (1, 1), (0, 1)]), rounded=lambda q: parse('M12 0H88C96 0 100 4 100 12V88C100 96 96 100 88 100H12C4 100 0 96 0 88V12C0 4 4 0 12 0Z'), circle=lambda q: oval(), ellipse=lambda q: oval(), triangle=lambda q: poly([(.5, 0), (1, 1), (0, 1)]), diamond=lambda q: poly([(.5, 0), (1, .5), (.5, 1), (0, .5)]), polygon=lambda q: regular(q.get('sides', 6), math.radians(q.get('turn', 0))), pentagon=lambda q: regular(5), hexagon=lambda q: poly([(.25, 0), (.75, 0), (1, .5), (.75, 1), (.25, 1), (0, .5)]), octagon=lambda q: regular(8, PI / 8),
    star=lambda q: star(q.get('points_', q.get('rays', 5)), q.get('inner', .45)), burst=lambda q: star(q.get('rays', 16), q.get('inner', .82)), gear=lambda q: gear(q.get('teeth', 10), q.get('depth', .18), q.get('hole', .34)), ring=lambda q: oval() + oval(rx=.5 * q.get('hole', .62), ry=.5 * q.get('hole', .62), back=True), pie=lambda q: pie(q.get('from', 0), q.get('to', 270)), arc=lambda q: pie(q.get('from', 0), q.get('to', 270), q.get('hole', .7)), half=lambda q: [('M', 0, 1)] + arc(.5, 1, .5, 1, PI, 2 * PI) + [('Z',)],
    arrow=lambda q: poly([(0, .28), (.62, .28), (.62, 0), (1, .5), (.62, 1), (.62, .72), (0, .72)]), arrow_left=lambda q: poly([(1, .28), (.38, .28), (.38, 0), (0, .5), (.38, 1), (.38, .72), (1, .72)]), arrow_up=lambda q: poly([(.28, 1), (.28, .38), (0, .38), (.5, 0), (1, .38), (.72, .38), (.72, 1)]), arrow_down=lambda q: poly([(.28, 0), (.72, 0), (.72, .62), (1, .62), (.5, 1), (0, .62), (.28, .62)]), arrow_both=lambda q: poly([(0, .5), (.24, 0), (.24, .28), (.76, .28), (.76, 0), (1, .5), (.76, 1), (.76, .72), (.24, .72), (.24, 1)]), chevron=lambda q: poly([(0, 0), (.80, 0), (1, .5), (.80, 1), (0, 1), (.20, .5)]), step=lambda q: poly([(0, 0), (.84, 0), (1, .5), (.84, 1), (0, 1)]),
    parallelogram=lambda q: poly([(.2, 0), (1, 0), (.8, 1), (0, 1)]), trapezoid=lambda q: poly([(.2, 0), (.8, 0), (1, 1), (0, 1)]), funnel=lambda q: poly([(0, 0), (1, 0), (.62, .52), (.62, 1), (.38, .86), (.38, .52)]), house=lambda q: poly([(.5, 0), (1, .42), (1, 1), (0, 1), (0, .42)]), cross=lambda q: poly([(.34, 0), (.66, 0), (.66, .34), (1, .34), (1, .66), (.66, .66), (.66, 1), (.34, 1), (.34, .66), (0, .66), (0, .34), (.34, .34)]), hourglass=lambda q: poly([(0, 0), (1, 0), (.58, .5), (1, 1), (0, 1), (.42, .5)]), bolt=lambda q: poly([(.58, 0), (.08, .58), (.44, .58), (.34, 1), (.92, .38), (.54, .38), (.72, 0)]), wedge=lambda q: poly([(0, 1), (1, 0), (1, 1)]), stairs=lambda q: poly([(0, 1), (0, .75), (.25, .75), (.25, .5), (.5, .5), (.5, .25), (.75, .25), (.75, 0), (1, 0), (1, 1)]),
    drop=lambda q: parse('M50 0C62 22 90 44 90 65C90 85 72 100 50 100C28 100 10 85 10 65C10 44 38 22 50 0Z'), heart=lambda q: parse('M50 96C20 72 2 54 2 31C2 14 14 4 28 4C38 4 46 10 50 19C54 10 62 4 72 4C86 4 98 14 98 31C98 54 80 72 50 96Z'), cloud=lambda q: parse('M24 92C10 92 0 82 0 68C0 56 8 47 19 45C20 24 34 8 54 8C70 8 83 18 87 33C95 37 100 46 100 58C100 78 88 92 72 92Z'), leaf=lambda q: parse('M4 96C2 40 34 4 98 2C98 64 66 98 24 90L12 98Z'), moon=lambda q: parse('M64 2C30 2 6 24 6 52C6 80 28 98 54 98C74 98 90 88 97 72C62 80 36 50 64 2Z'), shield=lambda q: parse('M50 0L96 15V50C96 74 76 92 50 100C24 92 4 74 4 50V15Z'), document=lambda q: parse('M0 0H100V86C76 74 62 82 50 90C36 98 18 100 0 88Z'), page=lambda q: parse('M0 0H70L100 26V100H0Z'), speech=lambda q: parse('M10 0H90C96 0 100 4 100 11V67C100 74 96 78 90 78H40L18 100V78H10C4 78 0 74 0 67V11C0 4 4 0 10 0Z'), tag=lambda q: parse('M0 50L26 0H100V100H26Z') + oval(25, 50, 5.5, 9, True), ticket=lambda q: parse('M0 0H100V34C90 36 90 64 100 66V100H0V66C10 64 10 36 0 34Z'), ribbon=lambda q: parse('M0 0H100V100L50 76L0 100Z'), banner=lambda q: parse('M0 0H100L88 50L100 100H0L12 50Z'), wave=lambda q: parse('M0 20C20 -8 36 0 50 14C66 30 82 26 100 4V80C82 102 66 104 50 90C36 78 20 70 0 96Z'), pin=lambda q: parse('M50 100C24 66 8 50 8 34C8 14 26 0 50 0C74 0 92 14 92 34C92 50 76 66 50 100Z') + oval(50, 34, 16, 14, True), flag=lambda q: parse('M0 0H8C30 -4 46 12 66 8C80 5 90 2 100 4V58C84 56 76 60 62 63C44 66 28 52 8 56V100H0Z'), can=lambda q: parse('M0 12C0 -4 100 -4 100 12V88C100 104 0 104 0 88Z'), bracket=lambda q: parse('M100 0C50 0 56 14 56 30C56 44 40 50 0 50C40 50 56 56 56 70C56 86 50 100 100 100V94C66 94 70 84 70 70C70 58 60 52 44 50C60 48 70 42 70 30C70 16 66 6 100 6Z'), puzzle=lambda q: parse('M0 22H32C24 8 32 0 42 0C52 0 60 8 52 22H80V48C94 40 100 48 100 58C100 68 94 76 80 68V100H52C60 86 52 80 42 80C32 80 24 86 32 100H0V68C14 76 20 68 20 58C20 48 14 40 0 48Z'))


def parse(d):
    """An SVG path as lines and curves. Every command of the standard is read."""
    T = re.findall(r'[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', d); i = 0; x = y = sx = sy = 0.; o = []; c = ''; lc = lq = None
    def flag():                                             # arc flags may be written without a space: 0 01 becomes 0, 0, 1
        nonlocal i; t = T[i]
        if t[0] in '01' and len(t) > 1: T[i] = t[1:]; return int(t[0])
        i += 1; return int(float(t))
    def num(): nonlocal i; i += 1; return float(T[i - 1])
    while i < len(T):
        if T[i][0].isalpha() and T[i][0] not in 'eE': c = T[i]; i += 1
        r = c.islower(); C = c.upper(); X = lambda v: v + (x if r else 0); Y = lambda v: v + (y if r else 0)
        if C == 'Z': o.append(('Z',)); x, y = sx, sy; lc = lq = None; continue
        if C == 'M': x, y = X(num()), Y(num()); sx, sy = x, y; o.append(('M', x, y)); c = 'l' if r else 'L'; lc = lq = None; continue
        if C in 'LHV': x, y = (X(num()), Y(num())) if C == 'L' else (X(num()), y) if C == 'H' else (x, Y(num())); o.append(('L', x, y)); lc = lq = None; continue
        if C in 'CS':
            a = (X(num()), Y(num())) if C == 'C' else (2 * x - lc[0], 2 * y - lc[1]) if lc else (x, y); b = (X(num()), Y(num())); e = (X(num()), Y(num())); o.append(('C', *a, *b, *e)); x, y = e; lc = b; lq = None; continue
        if C in 'QT': a = (X(num()), Y(num())) if C == 'Q' else (2 * x - lq[0], 2 * y - lq[1]) if lq else (x, y); e = (X(num()), Y(num())); o.append(('C', x + 2 / 3 * (a[0] - x), y + 2 / 3 * (a[1] - y), e[0] + 2 / 3 * (a[0] - e[0]), e[1] + 2 / 3 * (a[1] - e[1]), *e)); x, y = e; lq = a; lc = None; continue
        rx, ry, ph = abs(num()), abs(num()), math.radians(num()); big_, sw = flag(), flag(); X1, Y1 = X(num()), Y(num()); lc = lq = None
        if not rx or not ry or (x, y) == (X1, Y1): o.append(('L', X1, Y1)); x, y = X1, Y1; continue
        cp, sp = math.cos(ph), math.sin(ph); dx, dy = (x - X1) / 2, (y - Y1) / 2; u, v = cp * dx + sp * dy, -sp * dx + cp * dy; k = u * u / rx / rx + v * v / ry / ry
        if k > 1: rx, ry = rx * math.sqrt(k), ry * math.sqrt(k)
        m = math.sqrt(max(0, (rx * rx * ry * ry - rx * rx * v * v - ry * ry * u * u) / (rx * rx * v * v + ry * ry * u * u))) * (-1 if big_ == sw else 1); cu, cv = m * rx * v / ry, -m * ry * u / rx; cx, cy = cp * cu - sp * cv + (x + X1) / 2, sp * cu + cp * cv + (y + Y1) / 2; a = math.atan2((v - cv) / ry, (u - cu) / rx); b = math.atan2((-v - cv) / ry, (-u - cu) / rx) - a; b += 2 * PI * ((b < 0) and sw) - 2 * PI * ((b > 0) and not sw)
        for g in arc(0, 0, rx, ry, a, a + b): o.append(('C', *[w for j in (1, 3, 5) for w in (cp * g[j] - sp * g[j + 1] + cx, sp * g[j] + cp * g[j + 1] + cy)]))
        x, y = X1, Y1
    return o
def move(O, f):
    o = [(g[0], *[v for j in range(1, len(g), 2) for v in f(g[j], g[j + 1])]) for g in O]
    if S3.ON[0] is not None and hasattr(f(0, 0), 'at'): o = S3.Runs(o); o.runs = [r for r in ([f(*p).at for p in r] for r in flat(O, 5)) if len(r) > 2] if any(g[0] == 'Z' for g in O) else None
    return o
def flat(O, n=8):
    """Curves as short straight lines, one list of points for each closed run."""
    R, x, y = [], 0, 0
    for g in O:
        if g[0] == 'M': R.append([(g[1], g[2])])
        elif g[0] == 'L': R[-1].append((g[1], g[2]))
        elif g[0] == 'C': R[-1] += [tuple((1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t * t * b + t ** 3 * e for p, a, b, e in ((x, g[1], g[3], g[5]), (y, g[2], g[4], g[6]))) for t in [i / n for i in range(1, n + 1)]]
        if g[0] != 'Z': x, y = g[-2:]
    R = [[p for i, p in enumerate(r) if i == 0 or math.dist(p, r[i - 1]) > 1e-9] for r in R]; return [r[:-1] if len(r) > 2 and math.dist(r[0], r[-1]) < 1e-7 else r for r in R]
def bounds(O): P = [p for r in flat(O) for p in r]; xs, ys = zip(*P); return min(xs), min(ys), max(xs), max(ys)
def into(O, x, y, w, h, keep=True):
    """Put an outline into a place, without stretching it when keep is set."""
    a, b, c, d = bounds(O); W, H = max(c - a, 1e-6), max(d - b, 1e-6); kx, ky = w / W, h / H
    if keep: kx = ky = min(kx, ky)
    ox, oy = x + (w - W * kx) / 2, y + (h - H * ky) / 2; return move(O, lambda u, v: (ox + (u - a) * kx, oy + (v - b) * ky))
def outline(q):
    """The outline a part asks for: points, an SVG path, an icon or a name."""
    if q.get('points'): return poly([tuple(p) for p in q['points']], q.get('closed', True))
    if q.get('path'): return parse(q['path'])
    if q.get('icon') and not q.get('draw'): return [tuple(g) for g in ICONS[q['icon']]]
    return OUTLINES[q.get('draw', 'hexagon')](q)
def free(s, n, O, fill=NOFILL, line=NOLINE, eff=''):
    """One native shape from any outline in page inches."""
    a, b, c, d = bounds(O); w, h = max(c - a, .001), max(d - b, .001); P = lambda *v: ''.join(f'<a:pt x="{round((v[i] - a) * 1e5)}" y="{round((v[i + 1] - b) * 1e5)}"/>' for i in range(0, len(v), 2)); D = ''.join('<a:close/>' if g[0] == 'Z' else f'<a:moveTo>{P(*g[1:])}</a:moveTo>' if g[0] == 'M' else f'<a:lnTo>{P(*g[1:])}</a:lnTo>' if g[0] == 'L' else f'<a:cubicBezTo>{P(*g[1:])}</a:cubicBezTo>' for g in O)
    getattr(O, 'runs', None) and S3.face(n, O.runs, fill)
    s.sp(n, a, b, w, h, f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst><a:cxn ang="0"><a:pos x="hc" y="t"/></a:cxn><a:cxn ang="0"><a:pos x="l" y="vc"/></a:cxn><a:cxn ang="0"><a:pos x="hc" y="b"/></a:cxn><a:cxn ang="0"><a:pos x="r" y="vc"/></a:cxn></a:cxnLst><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{round(w * 1e5)}" h="{round(h * 1e5)}">{D}</a:path></a:pathLst></a:custGeom>', fill, line, eff); return s.id


# ------------------------------------------------------------------ one outline in glass
area_ = lambda P: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) / 2
def thin(R):
    """How wide the narrowest long part of a drawing is, so a cut edge never eats a thin line."""
    A = abs(sum(area_(r) for r in R)); L = sum(math.dist(p, q) for r in R for p, q in zip(r, r[1:] + r[:1])); return 2 * A / L if L else 1
KIND = dict(clear='task', main='primary', highlight='hot', decision='decision', good='end', quiet='ghost'); BASE = dict(main='a1', highlight='a3', decision='a5', good='mute', quiet='a4')
def shape(s, q, x, y, w, h, nm):
    """An outline with depth: shadow, thickness, face, light from above and a rim. Its words stand in the middle."""
    tone = q.get('tone', 'clear'); O = into(outline(q), x, y, w, h, not q.get('stretch', q.get('draw') in ('arrow', 'arrow_left', 'chevron', 'step', 'rectangle', 'rounded', 'speech', 'banner', 'ticket', 'parallelogram', 'trapezoid', 'document', 'arrow_both', 'ellipse'))); a, b, c, d = bounds(O); m = min(c - a, d - b); z = min(.045, m * .045); S = s.T['shadow']; down = move(O, lambda u, v: (u, v + z))
    R = flat(O, 14); big_o = max(R, key=lambda r: abs(area_(r))); sg = 1 if area_(big_o) > 0 else -1; e = min(.052, m * .055, thin(R) * .30); IN = lambda k: [g for r in R for g in poly(inset(r, k if (area_(r) > 0) == (sg > 0) else -k))]; ink_ = 'a1' if tone == 'clear' else 'a4' if tone == 'quiet' else BASE[tone]; D = s.T['dark']; wide = min(.20, m * .13)
    with s.group(nm, a, b, c - a, d - b):
        soft(s, nm + ' far shadow', R if len(R) < 4 else [big_o], 50 if D else 34, max(.06, wide * .8), down=wide * .5) if len(R) < 4 else None; free(s, nm + ' near shadow', down, solid(S, 60), NOLINE, shadow(S, 50, min(.09, m * .06), min(.035, m * .03)))
        if tone in ('clear', 'quiet'):
            t2 = ('a2', ('satMod', 72000)); free(s, nm + ' thickness', down, grad([(0, ('a2', ('satMod', 44000), ('lumMod', 40000), ('lumOff', 56000)), 100), (100, (ink_, ('satMod', 52000), ('lumMod', 72000), ('lumOff', 22000)), 100)], 90)); free(s, nm + ' base', O, grad([(0, 'FFFFFF', 100), (30, ('a2', ('satMod', 60000), ('lumMod', 14000), ('lumOff', 84000)), 100), (100, ('a2', ('satMod', 72000), ('lumMod', 50000), ('lumOff', 46000)), 100)], 58)); i = s.id
            F = IN(e); free(s, nm + ' face', F, grad([(0, 'FFFFFF', 100), (48, 'FBFCFF', 100), (100, ('a2', ('satMod', 52000), ('lumMod', 18000), ('lumOff', 80000)), 100)], 62)); free(s, nm + ' caught light', F, radial([(0, t2, 24), (52, t2, 6), (100, t2, 0)], 94, 100), ln('FFFFFF', 96, .7)); free(s, nm + ' border', O, NOFILL, ln(ink_, 82, .9))
        else:
            k = BASE[tone]; hot = tone == 'highlight'; free(s, nm + ' thickness', down, grad([(0, (k, ('lumMod', 62000)), 100), (100, (k, ('lumMod', 44000)), 100)], 90)); free(s, nm + ' base', O, grad([(0, (k, ('lumMod', 92000), ('lumOff', 22000)), 100), (40, (k, ('lumMod', 92000), ('lumOff', 4000)), 100), (100, (k, ('lumMod', 56000)), 100)], 60)); i = s.id
            F = IN(e); free(s, nm + ' face', F, skin(s, 'primary')[0] if tone == 'main' else grad([(0, (k, ('lumMod', 88000), ('lumOff', 2000)), 100), (55, (k, ('lumMod', 84000)), 100), (100, (k, ('lumMod', 74000)), 100)], 70)); free(s, nm + ' light', F, radial([(0, 'FFFFFF', 28 if not hot else 8), (58, 'FFFFFF', 0), (100, 'FFFFFF', 0)], 12, 0)); free(s, nm + ' return light', F, radial([(0, side(tone), 32 if not hot else 18), (60, side(tone), 0), (100, side(tone), 0)], 88, 100), ln('FFFFFF', 40, .6)); free(s, nm + ' rim', O, NOFILL, ln('FFFFFF', 84 if D else 60, .8))
        if q.get('text'):
            hx_ = {'tag': .10, 'step': -.04, 'chevron': .02}.get(q.get('draw'), 0) * (c - a); iw = (c - a) * q.get('room', .66 if q.get('draw') != 'tag' else .56); t = str(q['text']); fz = most(t, q.get('size', 18), iw, q.get('lines', 2), 9.5); fw = lambda: s.text(nm + ' words', a + hx_ + (c - a - iw) / 2, b, iw, (d - b) * (.78 if q.get('draw') == 'speech' else 1), [para(run(t, fz, 'ink', True), 'ctr', line=94)] + ([para(run(q['sub'], max(9.5, fz - 3), 'soft'), 'ctr', line=96)] if q.get('sub') else []), 'ctr')
            if tone in ('clear', 'quiet'): fw()
            else:
                with ondark(): fw()
    return (i, a, b, c - a, d - b)


# ------------------------------------------------------------------ a whole SVG drawing
NAMED = dict(black='000000', white='FFFFFF', red='C8372D', green='188644', blue='2F62C9', orange='C2580C', yellow='E0A92E', grey='808A9C', gray='808A9C', navy='1B2A5E', teal='0F766E', purple='5B3A9B', none=None, transparent=None)
def paint(v, cur='000000'):
    """An SVG colour. Theme names (a1, a2, a3, a5, ink, soft, paper, mute) keep the drawing in step with the deck."""
    v = (v or '').strip()
    if v in ('currentColor', ''): return cur
    if v in SCH: return v
    if v.startswith('#'): v = v[1:]; return (''.join(q * 2 for q in v[:3]) if len(v) in (3, 4) else v[:6]).upper()
    m = re.match(r'rgba?\(([^)]*)\)', v)
    if m: return ''.join(f'{min(255, round(float(q.strip("% ")) * (2.55 if "%" in q else 1))):02X}' for q in re.split(r'[,\s/]+', m[1].strip())[:3])
    return NAMED.get(v.lower(), cur)
def matrix(t):
    """transform="..." as one 2 by 3 matrix."""
    M = (1, 0, 0, 1, 0, 0); mul = lambda a, b: (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3], a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])
    for f, v in re.findall(r'(\w+)\s*\(([^)]*)\)', t or ''):
        v = [float(q) for q in re.findall(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', v)]; c = lambda a: (math.cos(a), math.sin(a), -math.sin(a), math.cos(a), 0, 0)
        if f == 'matrix': M = mul(M, tuple(v))
        elif f == 'translate': M = mul(M, (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0))
        elif f == 'scale': M = mul(M, (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0))
        elif f == 'rotate': M = mul(mul(mul(M, (1, 0, 0, 1, *v[1:3])), c(math.radians(v[0]))), (1, 0, 0, 1, -v[1], -v[2])) if len(v) > 2 else mul(M, c(math.radians(v[0])))
        elif f in ('skewX', 'skewY'): k = math.tan(math.radians(v[0])); M = mul(M, (1, 0, k, 1, 0, 0) if f == 'skewX' else (1, k, 0, 1, 0, 0))
    return M, mul
def svg(s, q, x, y, w, h, nm):
    """Reads paths, boxes, circles, lines, groups, gradients and words. Every element becomes a native shape or a text box."""
    from lxml import etree
    code = q['code'].encode() if q.get('code') else open(q['path'], 'rb').read(); R = etree.fromstring(code, etree.XMLParser(resolve_entities=False, no_network=True, recover=True)); tag = lambda e: etree.QName(e).localname if isinstance(e.tag, str) else ''; F = lambda v, d=0: float(re.match(r'\s*([-+]?[\d.]+(?:[eE][-+]?\d+)?)', v)[1]) if v and re.match(r'\s*[-+]?[\d.]', v) else d
    css = {}; [css.setdefault(k.strip(), {}).update(dict(z.split(':', 1) for z in b.split(';') if ':' in z)) for e in R.iter() if tag(e) == 'style' for K, b in re.findall(r'([^{}]+)\{([^}]*)\}', e.text or '') for k in K.split(',')]; ids = {e.get('id'): e for e in R.iter() if e.get('id')}
    vb = [float(v) for v in re.split(r'[,\s]+', R.get('viewBox', '').strip()) if v] or [0, 0, F(R.get('width'), 100), F(R.get('height'), 100)]; K = min(w / vb[2], h / vb[3]); ox, oy = x + (w - vb[2] * K) / 2 - vb[0] * K, y + (h - vb[3] * K) / 2 - vb[1] * K; n = [0]; _, mul = matrix(''); HREF = '{http://www.w3.org/1999/xlink}href'
    def style(e, up):
        st = dict(up); st.pop('opacity', None); own = {}
        [own.update(css.get(k, {})) for k in (tag(e), *['.' + c for c in (e.get('class') or '').split()], '#' + (e.get('id') or ''))]; own = {k.strip(): v.replace('!important', '').strip() for k, v in own.items()}; at = {k: v for k, v in e.attrib.items() if k in ('fill', 'stroke', 'stroke-width', 'opacity', 'fill-opacity', 'stroke-opacity', 'font-size', 'font-weight', 'text-anchor', 'stroke-dasharray', 'color', 'dominant-baseline')}; st.update(at); st.update(own); st.update({k.strip(): v.strip() for k, v in (z.split(':', 1) for z in (e.get('style') or '').split(';') if ':' in z)}); st['a'] = up.get('a', 1) * F(st.get('opacity'), 1); return st
    def fill(v, a, cur):
        m = re.match(r'url\(["\']?#([^)"\']+)', v or '')
        if not m: c = paint(v, cur); return NOFILL if c is None or a <= .004 else solid(c, a * 100)
        g = ids.get(m[1]); g0 = g
        while g is not None and not [z for z in g if tag(z) == 'stop'] and (g.get('href') or g.get(HREF)): g = ids.get((g.get('href') or g.get(HREF))[1:])
        if g is None: return NOFILL
        P = []
        for z in g:
            if tag(z) == 'stop': t = style(z, {}); own = {k.strip(): v_.strip() for k, v_ in (u.split(':', 1) for u in (z.get('style') or '').split(';') if ':' in u)}; o = z.get('offset', '0'); P.append((min(100, F(o) * (1 if '%' in o else 100)), paint(own.get('stop-color') or z.get('stop-color') or '#000') or 'FFFFFF', F(own.get('stop-opacity') or z.get('stop-opacity'), 1) * a * 100))
        if not P: return NOFILL
        P = P if len(P) > 1 else P * 2
        if tag(g0) == 'radialGradient': return radial(P, round(F(g0.get('cx'), 50) * (1 if '%' in (g0.get('cx') or '%') else 100 if F(g0.get('cx'), 50) <= 1 else 1)), round(F(g0.get('cy'), 50) * (1 if '%' in (g0.get('cy') or '%') else 100 if F(g0.get('cy'), 50) <= 1 else 1)))
        p = [F(g0.get(k), d) for k, d in (('x1', 0), ('y1', 0), ('x2', 1), ('y2', 0))]; return grad(P, math.degrees(math.atan2(p[3] - p[1], p[2] - p[0])) % 360)
    def walk(e, M, up, deep=0):
        t = tag(e)
        if t in ('defs', 'style', 'title', 'desc', 'metadata', 'clipPath', 'mask', 'symbol', 'linearGradient', 'radialGradient', 'marker', 'pattern', '') and not (t == 'symbol' and deep) or e.get('display') == 'none': return
        M = mul(M, matrix(e.get('transform'))[0]); st = style(e, up); G = lambda k, d=0: F(e.get(k), d)
        if t in ('svg', 'g', 'a', 'symbol', 'switch'): [walk(z, M, st, deep) for z in e]; return
        if t == 'use':
            z = ids.get((e.get('href') or e.get(HREF) or '#')[1:])
            if z is not None and deep < 6: walk(z, mul(M, (1, 0, 0, 1, G('x'), G('y'))), st, deep + 1)
            return
        k = math.sqrt(abs(M[0] * M[3] - M[1] * M[2])) * K; at = lambda u, v: (ox + K * (M[0] * u + M[2] * v + M[4]), oy + K * (M[1] * u + M[3] * v + M[5])); cur = paint(st.get('color'), 'ink'); O = None
        if t == 'path': O = parse(e.get('d', ''))
        elif t == 'rect':
            a, b, c, d = G('x'), G('y'), G('width'), G('height'); r = min(G('rx', G('ry')), c / 2, d / 2); O = poly([(a, b), (a + c, b), (a + c, b + d), (a, b + d)]) if r <= 0 else [('M', a + r, b), ('L', a + c - r, b)] + arc(a + c - r, b + r, r, r, -PI / 2, 0) + [('L', a + c, b + d - r)] + arc(a + c - r, b + d - r, r, r, 0, PI / 2) + [('L', a + r, b + d)] + arc(a + r, b + d - r, r, r, PI / 2, PI) + [('L', a, b + r)] + arc(a + r, b + r, r, r, PI, 1.5 * PI) + [('Z',)]
        elif t in ('circle', 'ellipse'): O = oval(G('cx'), G('cy'), G('r') or G('rx'), G('r') or G('ry'))
        elif t == 'line': O = poly([(G('x1'), G('y1')), (G('x2'), G('y2'))], False)
        elif t in ('polygon', 'polyline'): v = [float(z) for z in re.findall(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', e.get('points', ''))]; O = poly(list(zip(v[::2], v[1::2])), t == 'polygon') if len(v) > 3 else None
        elif t == 'text':
            L = []; pos = [G('x'), G('y')]
            def put(txt, st_, p): txt = re.sub(r'\s+', ' ', txt or ''); txt.strip() and L.append((txt, st_, list(p)))
            put(e.text, st, pos)
            for z in e:
                if tag(z) == 'tspan': sz_ = style(z, st); p = [F(z.get('x'), pos[0]), F(z.get('y'), pos[1]) + F(z.get('dy')) * (F(sz_.get('font-size'), 16) if 'em' in (z.get('dy') or '') else 1)]; same = z.get('x') is None and z.get('y') is None and z.get('dy') is None; (L.append((re.sub(r'\s+', ' ', z.text or ''), sz_, None)) if same and L else put(z.text, sz_, p)); pos = p
                put(z.tail, st, pos)
            rowz = []
            for txt, sx, p in L: rowz.append([p, [(txt, sx)]]) if p is not None or not rowz else rowz[-1][1].append((txt, sx))
            for p, runs in rowz:
                n[0] += 1; X0, Y0 = at(*p); pt = lambda z: max(1, F(z.get('font-size'), 16) * k * 72); W = sum(tw(t_, pt(z), F(z.get('font-weight'), 700 if z.get('font-weight') == 'bold' else 400) >= 600) for t_, z in runs) + .04; H = max(pt(z) for _, z in runs) / 72 * 1.22; al = st.get('text-anchor', 'start'); X0 -= W / 2 if al == 'middle' else W if al == 'end' else 0; mid = runs[0][1].get('dominant-baseline') in ('middle', 'central'); s.text(f'{nm} words {n[0]}', X0, Y0 - H * (.5 if mid else .80), W, H, [para([run(t_, pt(z), paint(z.get('fill'), cur) or cur, F(z.get('font-weight'), 700 if z.get('font-weight') == 'bold' else 400) >= 600) for t_, z in runs], {'middle': 'ctr', 'end': 'r'}.get(al, 'l'))], 'ctr', wrap=False)
            return
        if not O or not any(g[0] != 'M' for g in O): return
        O = move(O, at); n[0] += 1; a = st['a']; sw = F(st.get('stroke-width'), 1) * k * 72; sc = paint(st.get('stroke', 'none'), cur) if st.get('stroke') else None; ds = st.get('stroke-dasharray', 'none') not in ('none', '0', ''); closed = t not in ('line', 'polyline')
        free(s, e.get('id') or f'{nm} {t} {n[0]}', O, fill(st.get('fill', '#000'), a * F(st.get('fill-opacity'), 1), cur) if closed or st.get('fill') not in (None, 'none') else NOFILL, f'<a:ln w="{max(1, round(sw * 12700))}" cap="rnd">{solid(sc, a * F(st.get("stroke-opacity"), 1) * 100)}' + ('<a:prstDash val="dash"/>' if ds else '') + '<a:round/></a:ln>' if sc else NOLINE)
    with s.group(nm, x, y, w, h): walk(R, (1, 0, 0, 1, 0, 0), {})


# ------------------------------------------------------------------ solids
SUN = (.262, .576, .774)                                    # light from the upper left, over the reader's shoulder
def tint_(tone, k):
    """The colour of a face that catches k of the light, 0 to 1."""
    k = max(0, min(1, k))
    if tone == 'clear': m = 7 + (1 - k) * 46; return ('a2', ('satMod', 50000), ('lumMod', round(m * 1000)), ('lumOff', round((100 - m) * (1 - (1 - k) * .16) * 1000)))
    c = BASE.get(tone, 'a1'); return (c, ('satMod', round((100 - max(0, k - .3) * 46) * 1000)), ('lumMod', round((60 + k * 34) * 1000)), ('lumOff', round(max(0, k - .35) * (26 if tone == 'main' else 14) * 1000)))
def lit(n, turn=0): m = math.sqrt(sum(v * v for v in n)) or 1; return .10 + .90 * max(0, sum(a * b for a, b in zip(n, SUN)) / m)
def dcol(c): return solid(c), ln(c, 100, .5)
class View:
    """Three directions on flat paper: x runs down to the right, y down to the left, z up."""
    def __init__(v, k, ox, oy): v.k, v.ox, v.oy = k, ox, oy
    def __call__(v, x, y, z=0):
        q = v.ox + (x - y) * .8660 * v.k, v.oy + ((x + y) * .5 - z) * v.k
        if S3.ON[0] is not None: q = S3.P3(q); q.at = (x, y, z)
        return q
def prism(s, nm, V, runs, z0, z1, tone, up=None, top=True):
    """Any flat outline pushed up. runs: lists of points on the floor, holes included; the first run is the outer edge."""
    area = lambda P: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) / 2; W = []
    for i, P in enumerate(runs):
        P = P if (area(P) > 0) == (i == 0) else P[::-1]; n = len(P)
        for j in range(n):
            a, b = P[j], P[(j + 1) % n]; nx, ny = b[1] - a[1], a[0] - b[0]
            if math.hypot(nx, ny) < 1e-7 or nx + ny <= 1e-9: continue
            W.append((sum(a) + sum(b), a, b, lit((nx, ny, 0))))
    W.sort(key=lambda q: q[0]); join = []
    for d, a, b, k in W:                                    # neighbours that catch the same light are one face
        if join and abs(join[-1][2] - k) < .012 and join[-1][1][-1] == a: join[-1][1].append(b)
        elif join and abs(join[-1][2] - k) < .012 and join[-1][1][0] == b: join[-1][1].insert(0, a)
        else: join.append([d, [a, b], k])
    for i, (d, P, k) in enumerate(join): f, l = dcol(tint_(tone, k)); free(s, f'{nm} side {i + 1}', poly([V(*p, z1) for p in P] + [V(*p, z0) for p in P[::-1]]), f, l)
    if top: T = [g for P in runs for g in poly([V(*p, z1) for p in P])]; free(s, nm + ' top', T, grad([(0, tint_(tone, 1), 100), (100, tint_(tone, .80), 100)], 40), ln('FFFFFF', 62, .8))
    return s.id
def _oval(V, cx, cy, r, z): x, y = V(cx, cy, z); return x, y, r * 1.22474 * V.k, r * .70711 * V.k
def _round(tone, side=1):
    """Light across a round wall, left to right."""
    o = []
    for i in range(15): t = PI * (1 - i / 14); c, q = math.cos(t), math.sin(t); n = ((c + q) / 1.41421, (q - c) / 1.41421, 0); o.append((50 + 50 * math.cos(t), tint_(tone, lit(n) if side > 0 else .10 + .5 * lit((-n[0], -n[1], .3)))))
    return grad([(p, c, 100) for p, c in o], 0)
def cylinder(s, nm, V, cx, cy, r, z0, z1, tone, r1=None, hole=0):
    """A round column. r1 is the radius at the top, 0 for a cone; hole makes a pipe."""
    r1 = r if r1 is None else r1; x, y0, a0, b0 = _oval(V, cx, cy, r, z0); _, y1, a1, b1 = _oval(V, cx, cy, r1, z1); H = y0 - y1; q = (b0 - b1) / H if H > 1e-6 else 0; t = math.asin(max(-1, min(1, -q))) if abs(q) < 1 else 0; A, B = t, PI - t
    p = lambda a, b, y, g: (x + a * math.cos(g), y + b * math.sin(g)); O = [('M', *p(a1, b1, y1, B)), ('L', *p(a0, b0, y0, B))] + arc(x, y0, a0, b0, B, A) + [('L', *p(a1, b1, y1, A))] + (arc(x, y1, a1, b1, A, B) if r1 else []) + [('Z',)]; free(s, nm + ' wall', O, _round(tone)); i = s.id
    if r1: free(s, nm + ' top', oval(x, y1, a1, b1), grad([(0, tint_(tone, 1), 100), (100, tint_(tone, .80), 100)], 40), ln('FFFFFF', 62, .8))
    if hole: h_ = hole * r1 if hole < 1 else hole; free(s, nm + ' opening', oval(x, y1, a1 * h_ / r1, b1 * h_ / r1), _round(tone, -1), ln('FFFFFF', 50, .7))
    return i
def ball(s, nm, V, cx, cy, r, z, tone):
    x, y, a, _ = _oval(V, cx, cy, r, z); y += (r - 0) * 0; free(s, nm + ' ball', oval(x, y - r * V.k * 0, a, a), radial([(0, tint_(tone, 1.0), 100), (34, tint_(tone, .82), 100), (72, tint_(tone, .44), 100), (100, tint_(tone, .12), 100)], 36, 28)); i = s.id; free(s, nm + ' light', oval(x - a * .30, y - a * .44, a * .34, a * .20), radial([(0, 'FFFFFF', 70), (100, 'FFFFFF', 0)], 50, 50)); return i
SOLIDS = {}
def solid_(f): SOLIDS[f.__name__.strip('_')] = f; return f
@solid_
def prism_(s, nm, V, q, x, y, z, w, d, h, tone): return prism(s, nm, V, flat(into(regular(q.get('sides', 6), PI / 12), x, y, w, d)), z, z + h, tone)
@solid_
def ring(s, nm, V, q, x, y, z, w, d, h, tone):
    r = min(h / 2, min(w, d) / 4); R_ = min(w, d) / 2 - r; T = []; A, B = 56, 16
    for i in range(A):
        for j in range(B): P = [((R_ + r * math.cos(v)) * math.cos(u), (R_ + r * math.cos(v)) * math.sin(u), r * math.sin(v)) for u, v in ((2 * PI * (i + a) / A, 2 * PI * (j + b) / B) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)))]; T.append([(p[0] + x + w / 2, p[1] + y + d / 2, p[2] + z + r) for p in P])
    return facets(s, nm, V, T, tone, 0)
@solid_
def mesh_(s, nm, V, q, x, y, z, w, d, h, tone):
    T = load(q['file'], q.get('turn', 0), q.get('up', 'z')); P = [p for t in T for p in t]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]; k = min(a / max(b - c, 1e-9) for a, b, c in zip((w, d, h), hi, lo)); m = (x + (w - (hi[0] - lo[0]) * k) / 2, y + (d - (hi[1] - lo[1]) * k) / 2, z); return facets(s, nm, V, [[tuple(m[i] + (p[i] - lo[i]) * k for i in range(3)) for p in t] for t in T], tone)


def load(f, turn=0, up='z'):
    """Faces of an .obj or .stl file, as lists of points. turn is in degrees about the upright."""
    import struct
    b = open(f, 'rb').read(); T = []
    if f.lower().endswith('.obj'):
        v = []
        for l in b.decode('utf-8', 'replace').splitlines():
            p = l.split()
            if p[:1] == ['v']: v.append(tuple(float(a) for a in p[1:4]))
            elif p[:1] == ['f']: T.append([v[int(a.split('/')[0]) - (1 if int(a.split('/')[0]) > 0 else 0)] for a in p[1:]])
    elif f.lower().endswith('.stl'):
        n = struct.unpack('<I', b[80:84])[0] if len(b) > 84 else -1
        if len(b) == 84 + 50 * n: T = [[struct.unpack('<3f', b[84 + 50 * i + 12 + 12 * j:84 + 50 * i + 24 + 12 * j]) for j in range(3)] for i in range(n)]
        else: v = [tuple(float(a) for a in m) for m in re.findall(r'vertex\s+(\S+)\s+(\S+)\s+(\S+)', b.decode('utf-8', 'replace'))]; T = [v[i:i + 3] for i in range(0, len(v) - 2, 3)]
    else: raise ValueError(f'"{f}" is not an .obj or .stl file')
    c, s_ = math.cos(math.radians(turn)), math.sin(math.radians(turn)); R = (lambda p: (p[0], -p[2], p[1])) if up == 'y' else (lambda p: p); return [[(q[0] * s_ + q[1] * c, q[0] * c - q[1] * s_, q[2]) for q in map(R, t[::-1])] for t in T]       # x and y change places: a file looks along the other way round, and would come out mirrored
def fitted(q, a, b):
    """The room a part from a file really fills inside its place, so its shadow and its links meet the part and not the empty box round it."""
    P = [p for t in load(q['file'], q.get('turn', 0), q.get('up', 'z')) for p in t]; e = [max(p[i] for p in P) - min(p[i] for p in P) for i in range(3)]; k = min(v / max(u, 1e-9) for v, u in zip(b, e)); c = [u * k for u in e]; return [a[0] + (b[0] - c[0]) / 2, a[1] + (b[1] - c[1]) / 2, a[2]], c
MOST = 1400
def facets(s, nm, V, T, tone, edge=1):
    """Faces seen from the front, neighbours in one plane joined, painted from back to front. Very fine meshes become one picture."""
    S3.raw(nm, tone, T)
    F = []; key = lambda p: tuple(round(v, 5) for v in p)
    for t in T:
        n = [0, 0, 0]
        for a, b in zip(t, t[1:] + t[:1]): n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
        m = math.sqrt(sum(v * v for v in n))
        if m > 1e-12 and sum(n) / m > 1e-4: F.append((tuple(v / m for v in n), [key(p) for p in t]))
    if len(F) > MOST * 12: return picture_(s, nm, V, F, tone)
    G = {}                                                  # one plane, one face
    for n, t in F: G.setdefault((*[round(v, 3) for v in n], round(sum(a * b for a, b in zip(n, t[0])), 3)), []).append((n, t))
    out = []
    for L in G.values():
        left = list(range(len(L))); E = {}; [E.setdefault(frozenset((a, b)), []).append(i) for i in left for a, b in zip(L[i][1], L[i][1][1:] + L[i][1][:1])]; seen = set()
        for i in left:
            if i in seen: continue
            st, grp = [i], []
            while st:
                j = st.pop()
                if j in seen: continue
                seen.add(j); grp.append(j); st += [k for a, b in zip(L[j][1], L[j][1][1:] + L[j][1][:1]) for k in E[frozenset((a, b))] if k not in seen]
            nx = {}; [nx.setdefault(a, []).append(b) for j in grp for a, b in zip(L[j][1], L[j][1][1:] + L[j][1][:1]) if sum(k in grp for k in E[frozenset((a, b))]) == 1]; runs = []
            while nx:
                a = p = next(iter(nx)); r = []
                while p in nx:
                    r.append(p); b = nx[p].pop(); nx[p] or nx.pop(p); p = b
                    if p == a: break
                len(r) > 2 and runs.append(r)
            pts = [p for r in runs for p in r]; runs and out.append((sum(sum(p) for p in pts) / len(pts), L[i][0], runs))
    if len(out) > MOST: return picture_(s, nm, V, F, tone)
    i = None
    for j, (_, n, runs) in enumerate(order_(V, out)): f, l = dcol(tint_(tone, lit(n))); free(s, f'{nm} face {j + 1}', [g for r in runs for g in poly([V(*p) for p in r])], f, ln('FFFFFF', 34, .5) if edge and len(out) < 160 else l); i = i or s.id
    return i
def order_(V, out):
    """Faces from back to front. Two faces that overlap on paper are compared by their planes, not by their middles."""
    out = sorted(out, key=lambda q: q[0])
    if len(out) > 420: return out
    F = []
    for _, n, runs in out: P = [p for r in runs for p in r]; Q = [V(*p) for p in P]; F.append((n, sum(a * b for a, b in zip(n, P[0])), P, min(q[0] for q in Q), max(q[0] for q in Q), min(q[1] for q in Q), max(q[1] for q in Q)))
    side = lambda f, P: [sum(a * b for a, b in zip(f[0], p)) - f[1] for p in P]; N = len(F); back = [[] for _ in F]; E_ = 1e-4
    for i in range(N):
        for j in range(i + 1, N):
            A, B = F[i], F[j]
            if A[4] <= B[3] + E_ or B[4] <= A[3] + E_ or A[6] <= B[5] + E_ or B[6] <= A[5] + E_: continue
            a, b = side(B, A[2]), side(A, B[2])             # A seen from the plane of B, and the other way round
            if max(a) <= E_ or min(b) >= -E_: (max(b) > E_ or min(a) < -E_) and back[j].append(i)
            elif max(b) <= E_ or min(a) >= -E_: back[i].append(j)
    done, res = set(), []
    for i in range(N):
        st = [(i, 0)]; path = {i}
        while st:
            v, k = st.pop()
            if v in done: continue
            if k < len(back[v]):
                st.append((v, k + 1)); w = back[v][k]
                if w not in done and w not in path: st.append((w, 0)); path.add(w)
            else: done.add(v); res.append(out[v])
    return res
def picture_(s, nm, V, F, tone):
    """A mesh with thousands of faces, painted once as a sharp picture with a clear ground."""
    import io, numpy as np; from PIL import Image
    P = [[V(*p) for p in t] for _, t in F]; xs = [p[0] for t in P for p in t]; ys = [p[1] for t in P for p in t]; x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys); k = 300; W, H = int((x1 - x0) * k) + 2, int((y1 - y0) * k) + 2; Z = np.full((H, W), -1e9, np.float32); K = np.zeros((H, W), np.float32)
    for (n, t), q in zip(F, P):
        for a in range(1, len(t) - 1):
            A = [((q[i][0] - x0) * k, (q[i][1] - y0) * k, sum(t[i])) for i in (0, a, a + 1)]; u0, u1 = int(min(p[0] for p in A)), min(W, int(max(p[0] for p in A)) + 2); v0, v1 = int(min(p[1] for p in A)), min(H, int(max(p[1] for p in A)) + 2); D = (A[1][1] - A[2][1]) * (A[0][0] - A[2][0]) + (A[2][0] - A[1][0]) * (A[0][1] - A[2][1])
            if abs(D) < 1e-9: continue
            yy, xx = np.mgrid[v0:v1, u0:u1] + .5; l1 = ((A[1][1] - A[2][1]) * (xx - A[2][0]) + (A[2][0] - A[1][0]) * (yy - A[2][1])) / D; l2 = ((A[2][1] - A[0][1]) * (xx - A[2][0]) + (A[0][0] - A[2][0]) * (yy - A[2][1])) / D; l3 = 1 - l1 - l2; z = l1 * A[0][2] + l2 * A[1][2] + l3 * A[2][2]; hit = (l1 >= -1e-4) & (l2 >= -1e-4) & (l3 >= -1e-4) & (z > Z[v0:v1, u0:u1]); Z[v0:v1, u0:u1][hit] = z[hit]; K[v0:v1, u0:u1][hit] = lit(n)
    hx = s.T['scheme'][SCH_KEY.get(BASE.get(tone, 'a2'), 'accent2')]; c = np.array([int(hx[i:i + 2], 16) for i in (0, 2, 4)], np.float32); m = Z > -1e8; k_ = K[..., None]; C = (255 - (255 - c) * (.08 + (1 - k_) * .55)) if tone == 'clear' else np.clip(c * (.55 + .55 * k_) + 60 * np.maximum(0, k_ - .5), 0, 255); im = np.dstack([C, m * 255.]).astype(np.uint8); b = io.BytesIO(); Image.fromarray(im, 'RGBA').resize((W // 2 * 1, H // 2 * 1), Image.LANCZOS).save(b, 'PNG'); b.seek(0); p = s.sl.shapes.add_picture(b, E(x0), E(y0), E(x1 - x0), E(y1 - y0)); p.name = nm; p._element.nvPicPr.cNvPr.set('descr', nm); return p.shape_id
SCH_KEY = dict(a1='accent1', a2='accent2', a3='accent3', a4='accent4', a5='accent5', mute='accent6')


def apart(put, x, y, half, h, up):
    """How far up a tag has to stand so that it touches no other tag."""
    while up < 1.4 and any(abs(x - u) < half + v and y - h - up < b + .05 and y - up > a - .05 for u, v, a, b in put): up += .04
    put.append((x, half, y - h - up, y - up)); return up
def scene(s, q, x, y, w, h, nm):
    S3.begin(f'page {len(s.d.prs.slides)} {q.get("id") or nm}')
    try: return scene_(s, q, x, y, w, h, nm)
    finally: S3.end()
def scene_(s, q, x, y, w, h, nm):
    """Solids on one floor. Each has "at" [x, y, z] and "size" [wide, deep, high] in any unit you like; the scene is fitted to its place.
    stage: what they stand on. plain, floor (one low glass stage), plinths (a round one for each) or street (paving, and a road under a truck)."""
    from combo import _room
    named = bool(q.get('name')); X, Y, W, H = _room(s, q, x, y, w, h, nm) if named else (x, y, w, h); I = []
    for i, z in enumerate(q['items'], 1): z = dict(z); z.setdefault('solid', 'outline' if z.get('draw') or z.get('path') or z.get('points') or z.get('icon') else 'mesh' if z.get('file') else 'box'); a, b = [*z.get('at', [0, 0, 0]), 0, 0, 0][:3], z.get('size', [1, 1, 1]); b = [b] * 3 if isinstance(b, (int, float)) else [*b, *[b[-1]] * 3][:3]; I.append((z.get('id') or z.get('text') or f'Solid {i}', z, a, b))
    I = [(n, z, *fitted(z, a, b)) if z['solid'] == 'mesh' else (n, z, a, b) for n, z, a, b in I]
    I = [(n, z, *room(z, a, b)) if z['solid'] == 'turned' else (n, z, a, b) for n, z, a, b in I]
    row = q.get('lay') == 'row'; t = 0; kind = q.get('stage') or ('plinths' if row and not any(z['solid'] in ('tray', 'mesh') or z.get('shadow') is False for _, z, *_ in I) else 'plain'); N = s.T['dark'] or bool(s.T.get('shade')) and not named; big = max(math.hypot(*b[:2]) for *_, b in I)
    for j, (n, z, a, b) in enumerate(I):
        if z.get('on'):                                     # standing on another solid, in its middle unless "at" says otherwise
            u = next(p for p in I[:j] if p[0] == z['on']); a[0] += u[2][0] + (u[3][0] - b[0]) / 2; a[1] += u[2][1] + (u[3][1] - b[1]) / 2; a[2] += u[2][2] + u[3][2]
        elif row: r_ = max((b[0] + b[1]) / 4, disc_of((n, z, a, b), [p for p in I if not p[1].get('on')]) * .7071 if kind == 'plinths' else 0) + ((.225 if z['solid'] == 'truck' else .15) * big if kind == 'street' else 0); t += r_; a[0], a[1] = a[0] + t - b[0] / 2, a[1] - t - b[1] / 2; t += r_ + q.get('gap', .8) / 2       # side by side across the page
    fz = min(a[2] for _, _, a, _ in I); plan, th = stage_plan(kind, I, fz, row); U = View(1, 0, 0); P = [U(*p, fz - e) for _, R, _ in plan for p in R for e in (0, th)] + [U(a[0] + i * b[0], a[1] + j * b[1], a[2] + k * b[2]) for _, _, a, b in I for i in (0, 1) for j in (0, 1) for k in (0, 1)]; xs, ys = zip(*P); up_ = .40 if any(z.get('text') and z.get('on') for _, z, *_ in I) or q.get('tags') else 0; Y += up_; H -= up_; lab = (.56 if any(z.get('sub') for _, z, *_ in I) else .34) if any(z.get('text') and not up_ for _, z, *_ in I) else .06; k = min(W / (max(xs) - min(xs)), (H - lab) / (max(ys) - min(ys))) * .96; V = View(k, X + W / 2 - (max(xs) + min(xs)) / 2 * k, Y + (H - lab) / 2 - (max(ys) + min(ys)) / 2 * k); S = s.T['shadow']; ids = {}; late = []
    behind = lambda p, r: any(p[2][i] + p[3][i] <= r[2][i] + 1e-9 for i in range(3)) and not any(r[2][i] + r[3][i] <= p[2][i] + 1e-9 for i in range(3)); todo = list(I); order = []
    while todo: n = next((p for p in todo if not any(behind(r, p) for r in todo if r is not p)), min(todo, key=lambda p: sum(p[2]))); order.append(n); todo.remove(n)
    with s.group(nm + ' scene', X, Y, W, H):
        def paths(dz=0):
            for j, l in enumerate(q.get('links', [])):           # joined along the floor, one turn at most
                A, B = (next(p for p in I if p[0] == l[t]) for t in ('a', 'b')); lz = min(A[2][2], B[2][2]) + dz; m = lambda p: (p[2][0] + p[3][0] / 2, p[2][1] + p[3][1] / 2); (ax, ay), (bx, by) = m(A), m(B); pts = [V(ax, ay, lz), *([] if row else [V(bx, ay, lz)]), V(bx, by, lz)] if not row else row_ends(V, A, B, lz); c = {'main': 'a1', 'hot': 'a3'}.get(l.get('flow'), 'a2'); c = ('a2', ('lumOff', 24000)) if N and c != 'a3' and plan else c
                pts = [p for i, p in enumerate(pts) if i == 0 or math.dist(p, pts[i - 1]) > .01]; dash = '<a:prstDash val="sysDash"/>' if l.get('flow') == 'event' else ''; bare = lz <= fz + 1e-9 and not named
                with (lift() if bare else nullcontext()): free(s, f'{nm} track {j + 1}', poly(pts, False), NOFILL, f'<a:ln w="{round(76200 * min(1, k * 1.6))}" cap="rnd">{solid(c, 16)}<a:round/></a:ln>'); free(s, f'{nm} line {j + 1}', poly(pts, False), NOFILL, f'<a:ln w="{round(19050 * min(1.2, k * 1.8))}" cap="rnd">{solid(c, 92)}{dash}<a:round/></a:ln>')
        under = plan and row and kind != 'floor'; under and paths(-th); plan and stage(s, V, kind, plan, th, order, fz, N, row)
        for n, z, a, b in order:
            if z['solid'] == 'turned': continue
            if a[2] <= fz + 1e-9 and z.get('shadow', True): rest(s, n, V, foot(z, a, b), a[2], N and z['solid'] != 'none') if plan and z['solid'] != 'cloud' else (ground(s, n, V, foot(z, a, b), a[2]) if z['solid'] != 'cloud' else soft(s, n + ' far shadow', [[V(*p, a[2]) for p in foot(z, a, b)]], 46, min(.26, .20 * k)))
            elif z['solid'] not in ('cone',) and z.get('shadow', True): late.append(n)
        order.sort(key=lambda p: p[1]['solid'] != 'tray'); laid = False
        for n, z, a, b in order:
            if not laid and z['solid'] != 'tray': under or paths(); laid = True
            if n in late: contact(s, n, V, foot(z, a, b), a[2])
            with s.group(n, 0, 0, 1, 1): ids[n] = SOLIDS[z['solid']](s, n, V, z, *a, *b, z.get('tone', 'clear')); g_ = s.tree
            z['solid'] in ('tray', 'mesh', 'turned') or thin_out(s, g_, n, (b[0] + b[1]) * .866 * k)
        put_ = []
        for n, z, a, b in order:
            if not z.get('text'): continue
            if q.get('tags') or z.get('on') and any(p[0] == z['on'] and p[1]['solid'] == 'tray' for p in I): px, py = V(a[0] + b[0] / 2, a[1] + b[1] / 2, a[2] + b[2]) if z['solid'] != 'laptop' else V(a[0], a[1] + b[1] / 2, a[2] + max(b[2], .62 * b[1])); up = (py - V(a[0], a[1], a[2] + b[2])[1]) * (.42 if z['solid'] in ('bank', 'truck', 'cloud', 'terminal') else 1) if z['solid'] not in ROUND else min(b[0], b[1]) * .35 * k; up = up + .08 if z['solid'] != 'laptop' else .14; up = apart(put_, px, py, max(tw(str(z['text']), 12, True), tw(str(z.get('sub', '')), 10.5)) / 2 + .20, .46 if z.get('sub') else .30, up + z.get('lift', 0)); tag(s, n, px, py, str(z['text']), str(z.get('sub', '')), up); continue
            px, py = V(a[0] + b[0] / 2, a[1] + b[1] / 2, a[2]); rd = min(b[0], b[1]) / 2 * k; py += (rd * .225 if z['solid'] == 'sphere' else rd * .7071 if z['solid'] in ('cylinder', 'cone', 'tube', 'ring') else (b[0] + b[1]) * .25 * k) + .10; own = [R for m, R, _ in plan if row or m == n]; py = max(V(*p, fz - th)[1] for R in own for p in R) + .13 if own else py; t = str(z['text']); fs = z.get('size_text', 13); wd = max(tw(t, fs, True), tw(str(z.get('sub', '')), 11)) + .1
            with (nullcontext() if named else lift()): s.text(n + ' words', px - wd / 2, py, wd, .46 if z.get('sub') else .24, [para(run(t, fs, 'ink', True), 'ctr')] + ([para(run(z['sub'], 11, 'soft'), 'ctr')] if z.get('sub') else []), 't', wrap=False)
def mesh(s, q, x, y, w, h, nm): return scene(s, dict(q, items=[dict(solid='mesh', file=q['file'], turn=q.get('turn', 0), up=q.get('up', 'z'), size=q.get('size', [1, 1, 1]), tone=q.get('tone', 'clear'))]), x, y, w, h, nm)
from contextlib import nullcontext


from solids import ROUND, STAGES, THINGS, contact, disc_of, foot, ground, rest, row_ends, side, inset, mat, soft, stage, stage_plan, tag, thin_out
SOLIDS.update(THINGS)
from turned import room


def check(q, nm, say):
    """What is wrong with a shape, a drawing or a solid, in plain words."""
    def one(z, w):
        d = z.get('draw')
        if d and d not in OUTLINES: say(f'{w} draws "{d}". Use one of {", ".join(OUTLINES)}, or give "path", "points" or "icon"')
        if z.get('icon') and not d and z['icon'] not in ICONS: say(f'{w} uses an icon called "{z["icon"]}", which is not there')
        if z.get('tone') and z['tone'] not in KIND: say(f'{w} has tone "{z["tone"]}". Use one of {", ".join(KIND)}')
    k = q['kind']
    if k == 'shape': one(q, f'"{nm}"')
    if k == 'svg' and not (q.get('code') or os.path.isfile(q.get('path', ''))): say(f'"{nm}" needs "code", or a "path" to an SVG file that is there')
    if k == 'mesh' and not os.path.isfile(q.get('file', '')): say(f'"{nm}" needs "file", an .obj or .stl that is there')
    if k == 'scene':
        for z in q.get('items', []):
            if z.get('solid') == 'turned' and not (isinstance(z.get('profile'), list) and len(z['profile']) > 1 and all(isinstance(p, (list, tuple)) and len(p) == 2 for p in z['profile'])): say(f'"{z.get("id", nm)}" is turned and needs "profile", a list of [place along the axis, radius]')
        names = []; q.get('stage', 'plain') in STAGES or say(f'"{nm}" has stage "{q["stage"]}". Use one of {", ".join(STAGES)}')
        for i, z in enumerate(q.get('items', []), 1):
            w = f'"{nm}", solid {i}'; one(z, w); names.append(z.get('id') or z.get('text') or f'Solid {i}'); z.get('solid', 'box') in SOLIDS or say(f'{w} is a "{z["solid"]}". Use one of {", ".join(SOLIDS)}')
            if z.get('file') and not os.path.isfile(z['file']): say(f'{w}: the file "{z["file"]}" is not there')
        for l in q.get('links', []): [say(f'"{nm}" joins "{l.get(t)}", which is not in the scene') for t in ('a', 'b') if l.get(t) not in names]
