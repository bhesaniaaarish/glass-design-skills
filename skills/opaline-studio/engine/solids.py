"""Solids in glass, seen from above at one fixed angle. Every part is a native shape.

A solid is a few layers: a soft and a close shadow, walls whose light turns with the corner, colour that gathers at the foot,
a cut edge around the top, the top face, and the detail that says what the thing is.
"""
import math, re
import space3d as S3
from kit import *
from forms import View, arc, flat, free, into, move, oval, outline, parse, poly, lit, BASE

W = 'FFFFFF'; DEEP = ('a1', ('lumMod', 62000)); SOL = lambda c, a=100: solid(c, a)
night = lambda s: s.T['dark'] or bool(s.T.get('shade'))
fr = lambda F: lambda n, u, v, w, h, fill, line=NOLINE, r=.02: F.rect(n, u * F.w, v * F.h, w * F.w, h * F.h, fill, line, r * min(F.w, F.h))       # places in fractions of the face
fl = lambda F: lambda n, P, c, a, w: F.line(n, [(u * F.w, v * F.h) for u, v in P], c, a, w)
def dot_(F, n, u, v, r, fill, line=NOLINE): F.draw(n, oval(), u * F.w - r, v * F.h - r, 2 * r, 2 * r, fill, line)
def contact(s, n, V, P, z):
    """The close shadow of a thing that stands on another one."""
    k = V.k; m = .07 * min(1, max(p[0] for p in P) - min(p[0] for p in P)); free(s, n + ' contact', poly([V(*p, z + .01) for p in inset(P, m)]), solid(s.T['shadow'], 60), NOLINE, shadow(s.T['shadow'], 62, min(.16, .13 * k), min(.055, .05 * k)))
def mat(tone,k):
    k=max(0,min(1.2,k))
    if tone in('clear','quiet'):
        m=max(3,5+(1-min(1,k))*54); return ('a2',('satMod',62000+round((1-min(1,k))*22000)),('lumMod',round(m*1000)),('lumOff',round((100-m*.98)*1000)))
    c=BASE.get(tone,'a1'); warm=c=='a3'; lo=74 if warm else 66
    return (c,('satMod',round((100-max(0,k-.55)*34)*1000)),('lumMod',round((lo+min(1,k)*(98-lo))*1000)),('lumOff',round(max(0,k-.30)*(34 if tone=='main' else 22)*1000)+(5000 if tone=='main' else 0)))
def lens(E_,t,up=0):
    """a line that swells in the middle and dies at both ends"""
    n=len(E_); L=[0]
    for a,b in zip(E_,E_[1:]): L.append(L[-1]+math.dist(a,b))
    f=lambda q: math.sin(math.pi*q/L[-1])**.6 if 0<q<L[-1] else 0
    return poly([(x,y-up) for x,y in E_]+[(x,y-up-t*f(q)) for (x,y),q in list(zip(E_,L))[::-1]])
def rrect(x, y, w, d, r, n=7):
    """A rectangle with round corners on the floor, as points."""
    r = max(.001, min(r, w / 2, d / 2)); P = []
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + d - r, 0), (x + r, y + d - r, 90), (x + r, y + r, 180)): P += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cy + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return P
def round_(cx, cy, r, n=64): return [(cx + r * math.cos(2 * PI_ * i / n), cy + r * math.sin(2 * PI_ * i / n)) for i in range(n)]
PI_ = math.pi
area = lambda P: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) / 2
def inset(P, d):
    """An outline moved inwards by d. Sharp corners are held back, so nothing shoots out."""
    s = 1 if area(P) > 0 else -1; n = len(P); O = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u = (b[0] - a[0], b[1] - a[1]); v = (c[0] - b[0], c[1] - b[1]); lu, lv = math.hypot(*u) or 1e-9, math.hypot(*v) or 1e-9; n1 = (-u[1] / lu * s, u[0] / lu * s); n2 = (-v[1] / lv * s, v[0] / lv * s); m = (n1[0] + n2[0], n1[1] + n2[1]); q = m[0] ** 2 + m[1] ** 2; k = min(2 / q, 1.6) if q > 1e-6 else 0; O.append((b[0] + m[0] * k * d, b[1] + m[1] * k * d))
    return O
def hull(P):
    P = sorted(set((round(x, 5), round(y, 5)) for x, y in P)); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def half(Q):
        h = []
        for p in Q:
            while len(h) > 1 and cr(h[-2], h[-1], p) <= 0: h.pop()
            h.append(p)
        return h[:-1]
    return half(P) + half(P[::-1])
def cut(P, C):
    """The part of P that lies inside the convex outline C."""
    s = 1 if area(C) > 0 else -1
    for a, b in zip(C, C[1:] + C[:1]):
        sd = lambda p: s * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])); O = []
        for p, q in zip(P, P[1:] + P[:1]):
            u, v = sd(p), sd(q)
            if u >= 0: O.append(p)
            if u * v < 0: t = u / (u - v); O.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        P = O
        if len(P) < 3: return []
    return P
def soft(s, n, P, a, r, c=None, down=0):
    """A blurred shadow on the floor."""
    xs, ys = zip(*P[0]); cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; g = 1 + r * 1.2 / max(max(xs) - min(xs), .1); free(s, n, [q for i, R in enumerate(P) for q in poly([(cx + (x - cx) * g, cy + (y - cy) * g + down) for x, y in R])], solid(c or s.T['shadow'], a), NOLINE, f'<a:softEdge rad="{E(r)}"/>')
def ground(s,n,V,P,z,a=1.0,h=1.0):
    k=V.k; N=night(s); F=poly([V(*p,z+.01) for p in inset(P,.07*min(1,max(p[0] for p in P)-min(p[0] for p in P)))]); c='000000' if N else s.T['shadow']; hid=solid(c,60)
    if N: free(s,n+' light pool',F,hid,NOLINE,shadow(('a2',('lumOff',12000)),46*a,min(1.1,.95*k),.10*k))
    free(s,n+' far shadow',F,hid,NOLINE,shadow(c,(74 if N else 62)*a,min(.50,.42*k),min(.22,.17*k)))
    free(s,n+' contact',F,hid,NOLINE,shadow(c,(88 if N else 74)*a,min(.09,.075*k),min(.035,.03*k)))
def walls(V, P, tone, back=False):
    """Light across the walls, left to right: flat on the flat sides, turning with the corner, with one bright line where the corner faces the reader."""
    s_ = 1 if area(P) > 0 else -1; S = []
    for a, b in zip(P, P[1:] + P[:1]):
        nx, ny = (b[1] - a[1]) * s_, (a[0] - b[0]) * s_; m = math.hypot(nx, ny)
        if m < 1e-9: continue
        nx, ny = nx / m, ny / m
        if (nx + ny <= .02) != back: continue
        if back: nx, ny = -nx, -ny
        k = lit((nx, ny, .0)); t = math.degrees(math.atan2(ny, nx)); k += .28 * math.exp(-((t - 52) / 15) ** 2) if not back else -.10; S += [(V(*a)[0], k), (V(*b)[0], k)]
    S.sort(); x0, x1 = S[0][0], S[-1][0]; G = []
    for x, k in S:
        p = 100 * (x - x0) / max(x1 - x0, 1e-6)
        if G and p - G[-1][0] < 1.2: G[-1] = (G[-1][0], (G[-1][1] + k) / 2)
        else: G.append((p, k))
    while len(G) > 12:                                      # keep the stops that matter
        i = min(range(1, len(G) - 1), key=lambda i: abs(G[i][1] - (G[i - 1][1] + (G[i + 1][1] - G[i - 1][1]) * (G[i][0] - G[i - 1][0]) / max(G[i + 1][0] - G[i - 1][0], 1e-6)))); G.pop(i)
    G[0], G[-1] = (0, G[0][1]), (100, G[-1][1]); return grad([(p, mat(tone, k), 100) for p, k in G], 0)
def tag(s, n, x, y, words, sub='', up=.20):
    """A name on a small glass plate with a pin down to the thing."""
    fs = 12; w = max(tw(words, fs, True), tw(sub, 10.5) if sub else 0) + .34; h = .46 if sub else .30; Y = y - h - up; free(s, n + ' pin', poly([(x, Y + h), (x, y)], False), NOFILL, ln('FFFFFF', 92, 1.8)); free(s, n + ' pin core', poly([(x, Y + h), (x, y)], False), NOFILL, ln('a1', 86, .9)); free(s, n + ' pin end', oval(x, y, .028, .028), solid('a3'), ln('FFFFFF', 90, .5)); glass(s, n + ' tag', x - w / 2, Y, w, h, h * .34)
    s.text(n + ' tag words', x - w / 2, Y, w, h, [para(run(words, fs, 'ink', True), 'ctr', line=92)] + ([para(run(sub, 10.5, 'soft'), 'ctr', line=92)] if sub else []), 'ctr', wrap=False)
def side(tone): return ('a2', ('satMod', 82000)) if tone in ('clear', 'quiet') else ('a2', ('lumOff', 12000)) if tone == 'main' else (BASE.get(tone, 'a1'), ('lumOff', 9000))
def edge(tone): return {'main': 'a1', 'quiet': 'a4', 'clear': 'a1'}.get(tone, BASE.get(tone, 'a1'))
def top(s,n,V,runs,z,tone,b=.045,al=100):
    q=tone in('clear','quiet'); T=[g for P in runs for g in poly([V(*p,z) for p in P])]
    free(s,n+' cut edge',T,grad([(0,W,al),(45,W if q else mat(tone,1.15),al),(100,('a2',('satMod',60000),('lumMod',22000),('lumOff',78000)) if q else mat(tone,.95),al)],32),NOLINE)
    I=[inset(P,b if i==0 else -b) if area(P)>0 or i==0 else inset(P,-b) for i,P in enumerate(runs)]; F=[g for P in I for g in poly([V(*p,z) for p in P])]
    free(s,n+' face',F,grad([(0,mat(tone,1.0),al),(48,mat(tone,.86),al),(100,mat(tone,.60 if q else .66),al)],52)); free(s,n+' face light',F,radial([(0,W,80 if q else 34),(60,W,8),(100,W,0)],30,6),ln(W,95 if q else 46,.6))
    e=[V(*p,z) for p in runs[0]]
    free(s,n+' near edge light',lens(low(e),.020*V.k,-.004*V.k),solid(W,100 if q else 72)); return I[0]
def block(s,n,V,P,z0,z1,tone='clear',b=.045,foot=True,al=100,lid=True,see=None,shine=True):
    S3.slab3(n, tone, P, [], z0, z1)
    H=hull([V(*p,z) for p in P for z in(z0,z1)]); q=tone in('clear','quiet'); c=side(tone); N=night(s); h=z1-z0; k=V.k; rnd=len(P)>=60
    free(s,n+' wall',poly(H),walls(V,P,tone),ln('a2',55,.5) if q and not N else ln(W,30,.4)); i=s.id
    if foot and h*k>.12:
        thin_=min(max(p[0] for p in P)-min(p[0] for p in P),max(p[1] for p in P)-min(p[1] for p in P))
        free(s,n+' depth',poly(H),grad([(0,c,0),(42,c,0),(82,c,26 if q else 26),(100,c,58 if q else 60)],90))
        if see is not False and h*k>.3: Q=inset(P,.07); free(s,n+' floor seen through',poly([V(*p,z0+.05) for p in Q]),grad([(0,W,0),(45,W,10 if q else 4),(100,W,52 if q else 16)],90),ln(W,62 if q else 20,.5))
        R=inset(H,min(.030,thin_*.09)*k) if area(H)>0 else inset(H,.030*k); free(s,n+' inner rim',poly(H)+poly(R[::-1]),grad([(0,W,6),(55,W,30 if q else 12),(100,W,88 if q else 46)],90))
        xs,ys=[p[0] for p in P],[p[1] for p in P]; x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys); cx,cy,r=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2; arc=lambda a,b_,m=8:[(cx+r*math.cos(math.radians(a+(b_-a)*j/m)),cy+r*math.sin(math.radians(a+(b_-a)*j/m))) for j in range(m+1)]
        def strip(nm,A,za,zb,g): free(s,n+nm,poly([V(*p,zb) for p in A]+[V(*p,za) for p in A[::-1]]),g)
        if shine and h*k>.25:
            if rnd: strip(' window light',arc(96,112),z0+.10*h,z1-.09*h,grad([(0,W,86 if q else 46),(100,W,14 if q else 4)],90)); strip(' side light',arc(-30,-24),z0+.08*h,z1-.07*h,grad([(0,W,60 if q else 26),(100,W,10)],90))
            else:
                w=x1-x0; u=lambda a,z: V(x0+a*w,y1,z); free(s,n+' reflection',poly([u(.10,z1-.05),u(.40,z1-.05),u(.22,z0+.06),u(.10,z0+.06)]),grad([(0,W,50 if q else 15),(100,W,0)],90))
                j=[p for p in P if p[0]+p[1]>x1+y1-1e-9-.62*max(x1-max(a for a,b_ in P if b_>y1-1e-6),1e-3)]; m=max(P,key=lambda p:p[0]+p[1]); a,b_=V(*m,z1-.03),V(*m,z0+.04); t=.011*k; free(s,n+' corner glint',poly([(a[0]-t,a[1]),(a[0]+t,a[1]),(b_[0]+t*.4,b_[1]),(b_[0]-t*.4,b_[1])]),grad([(0,W,96 if q else 80),(100,W,30 if q else 8)],90))
    if lid: top(s,n,V,[P],z1,tone,b,al)
    return i
def low(E_):
    """The lower half of a closed line on paper, from the far left to the far right."""
    n = len(E_); a, b = min(range(n), key=lambda i: E_[i][0]), max(range(n), key=lambda i: E_[i][0]); r = lambda i, j: [E_[k % n] for k in range(i, j + 1 if j >= i else j + n + 1)]; A, B = r(a, b), r(b, a)[::-1]; return A if sum(p[1] for p in A) / len(A) > sum(p[1] for p in B) / len(B) else B


# ------------------------------------------------------------------ detail on a face
class Face:
    """A flat side of a box with its own u (left to right) and v (top to bottom), in floor units. where: left, right or top."""
    def __init__(f, s, V, where, x, y, z, w, d, h): f.s, f.V, f.o = s, V, where; f.w, f.h = {'left': (w, h), 'right': (d, h), 'top': (w, d)}[where]; f.p = {'left': lambda u, v: V(x + u, y + d, z + h - v), 'right': lambda u, v: V(x + w, y + d - u, z + h - v), 'top': lambda u, v: V(x + u, y + v, z + h)}[where]
    def rect(f, n, u, v, w, h, fill, line=NOLINE, r=.03, eff=''): O = into(parse('M12 0H88C96 0 100 4 100 12V88C100 96 96 100 88 100H12C4 100 0 96 0 88V12C0 4 4 0 12 0Z'), u, v, w, h, False) if r == 'soft' else poly(rrect(u, v, w, h, min(r, w / 2, h / 2), 5)); free(f.s, n, move(O, f.p), fill, line, eff)
    def draw(f, n, O, u, v, w, h, fill, line=NOLINE, eff='', keep=True): free(f.s, n, move(into(O, u, v, w, h, keep), f.p), fill, line, eff)
    def line(f, n, P, c, a, w): free(f.s, n, poly([f.p(*p) for p in P], False), NOFILL, f'<a:ln w="{round(w * 12700)}" cap="rnd">{solid(c, a)}<a:round/></a:ln>')
def sink(s, tone): return (grad([(0, ('a1', ('lumMod', 70000)), 100), (100, ('a1', ('lumMod', 100000), ('lumOff', 6000)), 100)], 90), ln('FFFFFF', 70, .5)) if tone in ('clear', 'quiet') else (grad([(0, '050B18', 62), (100, '050B18', 34)], 90), ln('FFFFFF', 34, .5))
def lamp(f, n, u, v, r, c): f.draw(n + ' glow', oval(), u - r * 2.2, v - r * 2.2, r * 4.4, r * 4.4, radial([(0, c, 60), (100, c, 0)], 50, 50)); f.draw(n, oval(), u - r, v - r, 2 * r, 2 * r, solid((c, ('lumOff', 22000)) if c in SCH else c))
def mark(f, n, ic, tone, k=.62):
    """An icon cut into the face, standing upright for the reader: a light edge below, then the icon."""
    m = min(f.w, f.h) * k; O = into([tuple(g) for g in ICONS[ic]], -m / 2, -m / 2, m, m); q = tone in ('clear', 'quiet'); h = math.sqrt(.5)
    tall = k > .5; at = (lambda du, dv: move(O, lambda a, b: f.p(f.w / 2 + (a * (.84 if tall else 1) + b * (1.30 if tall else 1)) * h + du, f.h / 2 + (b * (1.30 if tall else 1) - a * (.84 if tall else 1)) * h + dv))) if f.o == 'top' else lambda du, dv: move(O, lambda a, b: f.p(f.w / 2 + a + du, f.h / 2 + b + dv))
    free(f.s, n + ' icon light', at(.018, .018), solid('FFFFFF' if q else '000000', 95 if q else 34)); free(f.s, n + ' icon', at(0, 0), grad([(0, ('a1', ('lumOff', 12000)), 100), (100, 'a1', 100)], 60) if q else solid('FFFFFF', 97))
def rack(f, n, tone, rows=3, live='mute'):
    """Drawers of a machine: dark slots with a lamp and vents."""
    g = f.h * .10; h = (f.h - g * 1.6 - g * .7 * (rows - 1)) / rows; m = f.w * .10
    for i in range(rows):
        v = g * .8 + i * (h + g * .7); a, l = sink(f.s, tone); f.rect(f'{n} slot {i + 1}', m, v, f.w - 2 * m, h, a, l, .05); lamp(f, f'{n} lamp {i + 1}', m + h * .55, v + h / 2, h * .13, live if i else 'a3'); x0 = f.w * .42
        for j in range(5): x = x0 + j * (f.w - m - h * .4 - x0) / 4.6; f.line(f'{n} vent {i + 1}.{j + 1}', [(x, v + h * .30), (x, v + h * .70)], 'FFFFFF', 46, .8)
def panes(f, n, tone, rows, cols, lit_=()):
    g = min(f.w / cols, f.h / rows) * .26; w, h = (f.w - g * (cols + 1)) / cols, (f.h - g * (rows + 1)) / rows
    for r in range(rows):
        for c in range(cols): a, l = (grad([(0, ('a3', ('lumMod', 100000), ('lumOff', 16000)), 96), (100, 'a3', 96)], 90), ln('FFFFFF', 60, .4)) if (r, c) in lit_ else sink(f.s, tone); f.rect(f'{n} window {r + 1}.{c + 1}', g + c * (w + g), g + r * (h + g), w, h, a, l, .02)


# ------------------------------------------------------------------ the things. Each takes its place, its size and its tone
def rad(q, w, d, k=.16): return min(q.get('corner', k) * min(w, d) * (1 if 'corner' in q else 1), min(w, d) / 2)
def box(s, n, V, q, x, y, z, w, d, h, tone):
    r = rad(q, w, d); i = block(s, n, V, rrect(x, y, w, d, r), z, z + h, tone); q.get('icon') and mark(Face(s, V, 'top', x, y, z, w, d, h), n, q['icon'], tone); return i
def plate(s, n, V, q, x, y, z, w, d, h, tone):
    r = rad(q, w, d, .14); i = block(s, n, V, rrect(x, y, w, d, r), z, z + h, tone, .06, al=q.get('clear', 100)); q.get('icon') and mark(Face(s, V, 'top', x, y, z, w, d, h), n, q['icon'], tone, .56); return i
def cylinder(s, n, V, q, x, y, z, w, d, h, tone): i = block(s, n, V, round_(x + w / 2, y + d / 2, min(w, d) / 2), z, z + h, tone); q.get('icon') and mark(Face(s, V, 'top', x, y, z, w, d, h), n, q['icon'], tone, .56); return i
def ui(F, n, u, v, w, h):
    """A small screen: a heading, three bars and a card."""
    F.rect(n + ' bar', u + w * .07, v + h * .11, w * .34, h * .07, solid('FFFFFF', 92), NOLINE, .02); F.rect(n + ' tab', u + w * .72, v + h * .11, w * .21, h * .07, solid(('a3', ('lumOff', 8000))), NOLINE, .02); F.rect(n + ' card', u + w * .07, v + h * .28, w * .50, h * .60, solid('FFFFFF', 16), ln('FFFFFF', 40, .4), .03); F.rect(n + ' card 2', u + w * .63, v + h * .28, w * .30, h * .27, solid('FFFFFF', 16), ln('FFFFFF', 40, .4), .03); F.rect(n + ' card 3', u + w * .63, v + h * .61, w * .30, h * .27, solid('FFFFFF', 16), ln('FFFFFF', 40, .4), .03)
    for j, k in enumerate((.42, .70, .55, .88)): F.rect(f'{n} column {j + 1}', u + w * (.125 + j * .105), v + h * (.83 - .46 * k), w * .062, h * .46 * k, solid(('a3', ('lumOff', 8000)) if j == 3 else 'FFFFFF', 100 if j == 3 else 80), NOLINE, .01)
def tube(s, n, V, q, x, y, z, w, d, h, tone):
    """An open vessel. fill 0 to 1 sets how full it is, and with what tone."""
    r = min(w, d) / 2; c = (x + w / 2, y + d / 2); R = round_(*c, r); k = q.get('hole', .82); I = round_(*c, r * k); i = block(s, n, V, R, z, z + h, tone, lid=False); S3.hollow(n, tone, R, I, z, z + h, z + h * max(.05, min(.96, q.get('fill', .15))), q.get('of', 'main' if tone != 'main' else 'clear')); T = poly([V(*p, z + h) for p in R]); hole = [V(*p, z + h) for p in I]; free(s, n + ' mouth', poly(hole), walls(V, I, tone, True), NOLINE); f = q.get('fill', .15); z2 = z + h * max(.05, min(.96, f)); C = cut([V(*p, z2) for p in I], hole); t2 = q.get('of', 'main' if tone != 'main' else 'clear')
    C and free(s, n + ' content', poly(C), grad([(0, mat(t2, 1.0), 100), (100, mat(t2, .62), 100)], 40)); top_ring(s, n, V, R, I, z + h, tone); return i
def top_ring(s, n, V, R, I, z, tone): q = tone in ('clear', 'quiet'); free(s, n + ' rim', poly([V(*p, z) for p in R]) + poly([V(*p, z) for p in I[::-1]]), grad([(0, 'FFFFFF', 100), (55, mat(tone, 1.0), 100), (100, mat(tone, .66), 100)], 32), NOLINE); free(s, n + ' rim light', poly([V(*p, z) for p in inset(R, (math.dist(R[0], I[0])) * .42)]), NOFILL, ln('FFFFFF', 90 if q else 50, .7))
def tray(s, n, V, q, x, y, z, w, d, h, tone):
    """A frosted floor for the others to stand on."""
    i = block(s, n, V, rrect(x, y, w, d, rad(q, w, d, .07)), z, z + h, tone, .07); P = inset(rrect(x, y, w, d, rad(q, w, d, .07)), .22); free(s, n + ' path', poly([V(*p, z + h) for p in P]), NOFILL, ln('a2', 34, .6)); return i
def extrude(s, n, V, q, x, y, z, w, d, h, tone):
    """Any outline pushed up: a gear, a cross, a letter. The cut edge and the face follow the outline."""
    runs = flat(into(outline(q), x, y, w, d), 9); R = [P if (area(P) > 0) == (j == 0) else P[::-1] for j, P in enumerate(runs)]; F = []
    for P in R:
        for a, b in zip(P, P[1:] + P[:1]):
            nx, ny = b[1] - a[1], a[0] - b[0]; m = math.hypot(nx, ny)
            if m > 1e-7 and nx + ny > 1e-9: t = math.degrees(math.atan2(ny, nx)); F.append((sum(a) + sum(b), a, b, lit((nx, ny, 0)) + .30 * math.exp(-((t - 52) / 14) ** 2)))
    S3.slab3(n, tone, R[0], R[1:], z, z + h)
    i = None
    for j, (_, a, b, k) in enumerate(sorted(F, key=lambda f: f[0])): c = [V(*a, z + h), V(*b, z + h), V(*b, z), V(*a, z)]; free(s, f'{n} side {j + 1}', poly(c), grad([(0, mat(tone, k), 100), (62, mat(tone, k * .9), 100), (100, mat(tone, k * .72), 100)], 90), ln(mat(tone, k), 100, .4)); i = i or s.id
    top(s, n, V, R, z + h, tone, min(w, d) * .022); q.get('icon') and q.get('draw') and mark(Face(s, V, 'top', x, y, z, w, d, h), n, q['icon'], tone, .56); return i
def server(s,n,V,q,x,y,z,w,d,h,tone):
    r=rad(q,w,d,.07); ft=h*.045; m=w*.06
    i=block(s,n+' plinth',V,rrect(x+m,y+m,w-2*m,d-2*m,r),z,z+ft,'main',foot=False,lid=False)
    block(s,n,V,rrect(x,y,w,d,r),z+ft,z+h,tone,see=False,shine=False); hh=h-ft; q_=tone in('clear','quiet')
    F=Face(s,V,'left',x,y,z+ft,w,d,hh); R=fr(F); L=fl(F); k=q.get('count',5)
    R(n+' door frame',.07,.045,.86,.91,grad([(0,'050B18',58),(100,'050B18',40)],90),ln(W,40,.5),.05)
    v0,vh=.07,.86/k; g=vh*.14
    for j in range(k):
        v=v0+j*vh; c='a3' if j==0 else 'mute'
        R(f'{n} blade {j+1}',.11,v,.78,vh-g,grad([(0,('a1',('lumMod',90000),('lumOff',17000)),100),(100,('a1',('lumMod',90000),('lumOff',3000)),100)],90),NOLINE,.025)
        L(f'{n} blade light {j+1}',[(.125,v+.006),(.875,v+.006)],W,62,.6)
        R(f'{n} blade handle {j+1}',.14,v+(vh-g)*.26,.035,(vh-g)*.48,SOL(W,72),NOLINE,.015)
        for b in range(2): R(f'{n} bay {j+1}.{b+1}',.21+b*.19,v+(vh-g)*.24,.165,(vh-g)*.52,SOL('050B18',58),ln(W,24,.4),.015)
        R(f'{n} vents {j+1}',.60,v+(vh-g)*.40,.13,(vh-g)*.20,SOL('050B18',58),NOLINE,.008)
        lamp(F,f'{n} lamp {j+1}',.82*F.w,(v+(vh-g)/2)*F.h,.020*F.w,c)
    G=Face(s,V,'right',x,y,z+ft,w,d,hh); R=fr(G); L=fl(G)
    R(n+' side panel',.10,.06,.80,.88,SOL(W,4),ln(W,26,.5),.04)
    for j in range(7): R(f'{n} louvre {j+1}',.20,.13+j*.040,.60,.018,SOL('050B18',56),ln(W,20,.35),.008)
    R(n+' plate',.20,.80,.26,.055,SOL(W,20),ln(W,30,.4),.01); dot_(G,n+' lock',.80,.55,.022*w,SOL(W,46),ln('050B18',60,.6))
    T=Face(s,V,'top',x,y,z,w,d,h)
    for a,b in((.30,.30),(.70,.70)):
        dot_(T,f'{n} fan {a}',a,b,.17*w,grad([(0,'050B18',64),(100,'050B18',34)],60),ln(W,52,.7)); dot_(T,f'{n} fan ring {a}',a,b,.11*w,NOFILL,ln(W,34,.5)); dot_(T,f'{n} fan hub {a}',a,b,.045*w,SOL(W,58),NOLINE)
        for t in range(6): c_,s_=math.cos(t*math.pi/3+.3),math.sin(t*math.pi/3+.3); fl(T)(f'{n} blade {a}.{t}',[(a+.05*c_,b+.05*s_),(a+.155*c_,b+.155*s_)],W,40,.6)
    return i
def building(s,n,V,q,x,y,z,w,d,h,tone):
    pl=h*.035; e=w*.05; i=block(s,n+' plinth',V,rrect(x,y,w,d,.03*w),z,z+pl,tone,.02,foot=False)
    x,y,w,d=x+e,y+e,w-2*e,d-2*e; b0=z+pl; H_=h-pl; block(s,n,V,rrect(x,y,w,d,.04*w),b0,z+h,tone,.03,see=False,shine=False); rows=q.get('rows',5)
    for o in('left','right'):
        F=Face(s,V,o,x,y,b0,w,d,H_); R=fr(F); L=fl(F); g=.83/rows
        for r in range(rows-1 if True else rows):
            v=.075+r*g; R(f'{n} {o} glazing {r+1}',.09,v,.82,g*.62,grad([(0,('a1',('lumMod',84000),('lumOff',10000)),100),(100,('a1',('lumMod',100000),('lumOff',26000 if o=='left' else 12000)),100)],90),ln(W,80,.5),.012)
            for m in(1,2,3): L(f'{n} {o} mullion {r+1}.{m}',[(.09+.82*m/4,v),(.09+.82*m/4,v+g*.62)],W,62,.6)
            R(f'{n} {o} sill {r+1}',.07,v+g*.64,.86,.012,SOL(W,96),NOLINE,.004); L(f'{n} {o} sill shade {r+1}',[(.08,v+g*.64+.018),(.92,v+g*.64+.018)],'a1',26,.6)
        hot=(1,1) if o=='left' else (2,2); o=='left' and R(f'{n} {o} lit',.09+.205*hot[0]+.008,.075+hot[1]*g+.006,.189,g*.62-.012,grad([(0,('a3',('lumOff',26000)),100),(100,'a3',100)],90),NOLINE,.004)
        v=.075+(rows-1)*g
        if o=='left': 
            R(n+' lobby',.09,v,.82,1-v-.02,grad([(0,('a1',('lumMod',70000)),100),(100,('a1',('lumOff',14000)),100)],90),ln(W,80,.5),.01); R(n+' door',.36,v+.03,.28,1-v-.04,grad([(0,('a2',('lumMod',60000),('lumOff',38000)),100),(100,('a2',('lumOff',14000)),100)],90),ln(W,90,.6),.005); L(n+' door split',[(.5,v+.03),(.5,.99)],W,90,.7)
            A=[(.30,v+.012),(.70,v+.012)]; a,b=F.p(.30*F.w,(v+.012)*F.h),F.p(.70*F.w,(v+.012)*F.h); c_=[V(x+u*w,y+d+.10*w,b0+H_*(1-v-.012)) for u in(.70,.30)]; free(s,n+' canopy shade',poly([F.p(u*F.w,(v+k)*F.h) for u,k in((.32,.02),(.72,.02),(.76,.055),(.36,.055))]),SOL('050B18',30)); free(s,n+' canopy',poly([a,b,*c_]),grad([(0,W,100),(100,('a2',('lumMod',30000),('lumOff',68000)),100)],50),ln('a1',40,.4)); free(s,n+' canopy edge',poly([c_[1],c_[0],(c_[0][0],c_[0][1]+.022*V.k),(c_[1][0],c_[1][1]+.022*V.k)]),SOL('a1'))
        else: R(n+' shops',.09,v,.82,1-v-.04,grad([(0,('a1',('lumMod',70000)),100),(100,('a1',('lumOff',8000)),100)],90),ln(W,80,.5),.01); [L(f'{n} shop bar {m}',[(.09+.82*m/3,v),(.09+.82*m/3,.96)],W,62,.6) for m in(1,2)]
    Q=rrect(x+.07*w,y+.07*w,w-.14*w,d-.14*w,.012*w); zt=z+h; dz=.05*w
    free(s,n+' roof well',poly([V(*p,zt) for p in Q]),grad([(0,('a2',('lumMod',42000),('lumOff',50000)),100),(100,('a2',('lumMod',14000),('lumOff',84000)),100)],70),ln('a1',40,.5))
    U=w*.26; free(s,n+' unit shade',poly([V(x+a*w,y+b*d,zt) for a,b in((.24,.18),(.60,.18),(.60,.30),(.24,.50))]),SOL('a1',16)); block(s,n+' unit',V,rrect(x+.22*w,y+.24*d,U,U,.02*w),zt,zt+.13*w,tone,.02,foot=False); T=Face(s,V,'top',x+.22*w,y+.24*d,zt,U,U,.13*w); dot_(T,n+' unit fan',.5,.5,.09*w,grad([(0,('a1',('lumMod',70000)),100),(100,'a1',100)],60),ln(W,90,.6)); fl(T)(n+' f1',[(.28,.28),(.72,.72)],W,70,.7); fl(T)(n+' f2',[(.28,.72),(.72,.28)],W,70,.7)
    T=Face(s,V,'top',x,y,zt,w,d,0.0); T.p=lambda u,v:V(x+u,y+v,zt)
    fr(T)(n+' skylight',.58,.56,.26,.26,grad([(0,('a1',('lumOff',30000)),100),(100,'a1',100)],50),ln(W,95,.8),.01); fl(T)(n+' sky bar',[(.71,.56),(.71,.82)],W,80,.6)
    a=V(x+.84*w,y+.20*d,zt); b=(a[0],a[1]-.30*w*V.k); free(s,n+' mast',poly([a,b],False),NOFILL,ln('a1',80,1.1)); free(s,n+' mast light',oval(*b,.022*V.k,.022*V.k),SOL('a3')); return i
def gleam(F,n,a=.52,b=.78,sl=.30,top=.06,bot=.94,al=13): free(F.s,n+' glass light',poly([F.p(u*F.w,v*F.h) for u,v in((a,top),(b,top),(b-sl,bot),(a-sl,bot))]),grad([(0,W,al),(100,W,2)],90))
def laptop(s,n,V,q,x,y,z,w,d,h,tone):
    t=.055*max(w,d); e=d*.040; Z0,Z1=z+t+.02,z+max(h,.62*d); i=block(s,n,V,rrect(x,y,w,d,w*.07),z,z+t,tone,.022,see=False,shine=False); T=Face(s,V,'top',x,y,z,w,d,t); R=fr(T); L=fl(T)
    E1=Face(s,V,'left',x,y,z,w,d,t); r=fr(E1); [r(f'{n} port {j}',u,.36,ww,.30,SOL(DEEP,88),ln(W,70,.4),.12) for j,(u,ww) in enumerate(((.14,.075),(.25,.075),(.36,.03)),1)]
    E2=Face(s,V,'right',x,y,z,w,d,t); fr(E2)(n+' finger notch',.42,0,.16,.30,SOL('a1',34),NOLINE,.1)
    R(n+' hinge',.030,.10,.050,.80,grad([(0,DEEP,100),(100,('a1',('lumOff',12000)),100)],0),NOLINE,.015); R(n+' screen light',.085,.05,.115,.90,grad([(0,'a2',34),(100,'a2',0)],30),NOLINE,.01)
    a,l=sink(s,tone); R(n+' keys well',.20,.12,.40,.76,a,ln('a1',40,.5),.03)
    for r_ in range(4):
        for c in range(10):
            if r_==3 and 3<=c<=6:
                if c==3: R(n+' space',.225+r_*.092,.14+3*.0725,.072,.0725*4-.012,SOL(W,40),NOLINE,.010)
                continue
            R(f'{n} key {r_+1}.{c+1}',.225+r_*.092,.14+c*.0725,.072,.0605,SOL('a3',95) if (r_,c)==(0,0) else SOL(W,30),NOLINE,.010)
    for v in(.050,.925): [L(f'{n} speaker {v}.{j}',[(.24+j*.045,v),(.24+j*.045,v+.028)],'a1',34,.8) for j in range(8)]
    R(n+' pad',.665,.33,.245,.34,grad([(0,('a2',('lumMod',16000),('lumOff',82000)),100),(100,W,100)],50),ln('a1',46,.6),.025); L(n+' pad light',[(.905,.345),(.905,.655)],W,100,1)
    block(s,n+' lid',V,rrect(x+.012*w,y,e,d,e*.4),Z0,Z1,tone,.012,foot=False); S_=Face(s,V,'right',x+.012*w,y,Z0,e,d,Z1-Z0); R=fr(S_); L=fl(S_)
    R(n+' bezel',.022,.030,.956,.925,grad([(0,'0A1220',100),(100,'111C30',100)],90),ln(W,80,.6),.035); R(n+' screen',.045,.085,.910,.815,grad([(0,('a1',('lumMod',86000)),100),(100,('a1',('lumOff',14000)),100)],90),NOLINE,.012); dot_(S_,n+' camera',.5,.058,.010*d,SOL('a2'),ln(W,60,.4))
    R(n+' side bar',.045,.085,.105,.815,SOL(W,12),NOLINE,.012); [dot_(S_,f'{n} menu {j}',.097,.17+j*.115,.013*d,SOL('a3' if j==0 else W,100 if j==0 else 62)) for j in range(4)]
    R(n+' heading',.19,.145,.26,.045,SOL(W,94),NOLINE,.01); R(n+' sub heading',.19,.215,.17,.024,SOL(W,46),NOLINE,.008); R(n+' action',.80,.145,.12,.055,SOL(('a3',('lumOff',8000))),NOLINE,.014)
    R(n+' chart card',.19,.285,.43,.56,SOL(W,13),ln(W,34,.4),.02); [L(f'{n} grid {j}',[(.215,.40+j*.125),(.595,.40+j*.125)],W,20,.4) for j in range(3)]
    for j,k in enumerate((.36,.58,.46,.72,.92)): R(f'{n} column {j+1}',.222+j*.077,.805-.42*k,.044,.42*k,SOL(('a3',('lumOff',8000)) if j==4 else W,100 if j==4 else 78),NOLINE,.007)
    R(n+' ring card',.65,.285,.27,.265,SOL(W,13),ln(W,34,.4),.02); dot_(S_,n+' ring',.725,.418,.052*d,NOFILL,ln(W,40,2.2)); dot_(S_,n+' ring heart',.725,.418,.018*d,SOL('a3')); [L(f'{n} key line {j}',[(.80,.375+j*.055),(.80+.09-.03*(j%2),.375+j*.055)],W,66,.9) for j in range(3)]
    R(n+' list card',.65,.58,.27,.265,SOL(W,13),ln(W,34,.4),.02); [L(f'{n} list {j}',[(.675,.645+j*.065),(.89-.05*(j%2),.645+j*.065)],W,62,.9) for j in range(3)]
    gleam(S_,n); return i
def phone(s,n,V,q,x,y,z,w,d,h,tone):
    t=max(.07,.058*h); X=x+(w-t)/2; i=block(s,n,V,rrect(X,y,t,d,t*.46),z,z+h,tone,.014,see=False,shine=False); G=Face(s,V,'left',X,y,z,t,d,h); r=fr(G); [r(f'{n} side key {j}',.36,v,.26,hh,grad([(0,W,100),(100,'a2',70)],0),ln('a1',50,.4),.1) for j,(v,hh) in enumerate(((.15,.035),(.215,.075),(.305,.075)),1)]
    S_=Face(s,V,'right',X,y,z,t,d,h); R=fr(S_); L=fl(S_); R(n+' bezel',.045,.022,.91,.956,SOL('0A1220'),ln(W,86,.7),.115); R(n+' screen',.075,.038,.85,.924,grad([(0,('a1',('lumMod',86000)),100),(100,('a1',('lumOff',15000)),100)],90),NOLINE,.09)
    R(n+' island',.38,.055,.24,.024,SOL('050B18'),NOLINE,.022); dot_(S_,n+' lens',.585,.067,.012*d,SOL('a2')); L(n+' clock',[(.16,.068),(.25,.068)],W,90,1.2); R(n+' battery',.76,.060,.09,.016,SOL(W,90),NOLINE,.008)
    R(n+' card',.14,.115,.72,.19,grad([(0,('a2',('lumOff',22000)),100),(100,'a2',100)],50),ln(W,50,.4),.045); L(n+' card name',[(.20,.155),(.42,.155)],W,72,1); R(n+' card sum',.20,.20,.34,.034,SOL(W,96),NOLINE,.012); dot_(S_,n+' card mark a',.735,.265,.040*d,SOL(W,60)); dot_(S_,n+' card mark b',.785,.265,.040*d,SOL('a3',90))
    for j in range(4): v=.345+j*.095; dot_(S_,f'{n} row dot {j}',.205,v+.036,.042*d,SOL(W,24),ln(W,40,.4)); L(f'{n} row {j}',[(.30,v+.026),(.56-.05*(j%2),v+.026)],W,90,1.2); L(f'{n} row sub {j}',[(.30,v+.050),(.46,v+.050)],W,44,.9); L(f'{n} row sum {j}',[(.74,v+.036),(.84,v+.036)],W,80,1.2); j<3 and L(f'{n} rule {j}',[(.30,v+.084),(.86,v+.084)],W,18,.4)
    R(n+' button',.14,.775,.72,.075,grad([(0,('a3',('lumOff',12000)),100),(100,'a3',100)],90),NOLINE,.05); L(n+' button word',[(.41,.8125),(.59,.8125)],W,96,1.5); L(n+' home bar',[(.37,.925),(.63,.925)],W,80,1.3); gleam(S_,n,.60,.86,.34,.04,.62,12); return i
def parcel(s,n,V,q,x,y,z,w,d,h,tone):
    i=block(s,n,V,rrect(x,y,w,d,.035*w),z,z+h,tone,.018,see=False,shine=False); T=Face(s,V,'top',x,y,z,w,d,h); L_=Face(s,V,'left',x,y,z,w,d,h); G=Face(s,V,'right',x,y,z,w,d,h); q_=tone in('clear','quiet'); dk='a1' if q_ else '050B18'
    fl(T)(n+' seam',[(.5,.01),(.5,.99)],dk,60,1); a=(48,34) if not q_ else (100,80); c=W if not q_ else ('a2',('lumOff',30000))
    fr(T)(n+' tape',.415,.004,.17,.994,grad([(0,c,a[0]),(100,c,a[1])],36),NOLINE,.001); [fl(T)(f'{n} tape edge {u}',[(u,.01),(u,.99)],W,60,.5) for u in(.415,.585)]
    m=6; Z=[(.415,0),(.585,0)]+[(.585-.17*j/m,.30+(.022 if j%2 else 0)) for j in range(m+1)]; free(s,n+' tape end',poly([L_.p(u*L_.w,v*L_.h) for u,v in Z]),grad([(0,c,a[0]-6),(100,c,a[1]-8)],90))
    for F,nm in((L_,'left'),(G,'right')): fl(F)(f'{n} {nm} flap line',[(.02,.035),(.98,.035)],dk,26,.6); fl(F)(f'{n} {nm} flap light',[(.02,.050),(.98,.050)],W,26,.5)
    fr(L_)(n+' hand hole',.36,.44,.28,.105,grad([(0,'050B18',78),(100,'050B18',52)],90),NOLINE,.05); fl(L_)(n+' hand hole light',[(.385,.553),(.615,.553)],W,50,.8)
    for j,u in enumerate((.12,.19)): fl(L_)(f'{n} up {j}',[(u,.90),(u,.755)],W,88,1.3); fl(L_)(f'{n} up head {j}',[(u-.026,.80),(u,.75),(u+.026,.80)],W,88,1.3)
    fl(L_)(n+' up base',[(.085,.935),(.225,.935)],W,88,1.3)
    R=fr(G); free(s,n+' label shade',poly([G.p(u*G.w,v*G.h) for u,v in((.36,.40),(.90,.40),(.90,.85),(.36,.85))]),SOL('050B18',26)); R(n+' label',.35,.385,.54,.445,grad([(0,W,100),(100,'EEF2F9',100)],90),ln('a1',30,.4),.012)
    R(n+' label head',.38,.42,.15,.055,SOL('a1'),NOLINE,.005); [fl(G)(f'{n} address {j}',[(.38,.53+j*.05),(.62-.05*(j==2),.53+j*.05)],'a1',66,.9) for j in range(3)]
    for j,(u,ww) in enumerate(((.38,.012),(.402,.006),(.418,.018),(.448,.006),(.464,.012),(.488,.006),(.506,.018),(.536,.006),(.552,.012),(.576,.006),(.594,.014))): R(f'{n} bar {j}',u,.70,ww,.09,SOL('0A1220'),NOLINE,.0005)
    R(n+' code',.70,.45,.15,.15,NOFILL,ln('a1',100,1),.004); [R(f'{n} code {j}',u,v,.04,.04,SOL('a1'),NOLINE,.002) for j,(u,v) in enumerate(((.72,.47),(.79,.47),(.72,.54),(.79,.54)))]; return i
def coin(s,n,V,q,x,y,z,w,d,h,tone):
    r=min(w,d)/2; cx,cy=x+w/2,y+d/2; k=q.get('count',1); g=h/k; q_=tone in('clear','quiet'); i=None; at=lambda a,rr,zz,ox=0,oy=0: V(cx+ox+rr*math.cos(a),cy+oy+rr*math.sin(a),zz)
    for c in range(k):
        i=block(s,f'{n} {c}',V,round_(cx,cy,r),z+c*g,z+(c+1)*g,tone,.016,see=False,shine=False)
        for j in range(25): a=math.radians(-42+j*174/24); free(s,f'{n} reed {c}.{j}',poly([at(a,r,z+c*g+.14*g),at(a,r,z+c*g+.84*g)],False),NOFILL,ln('a1' if q_ else '050B18',26,.9))
    zt=z+h; Rg=lambda A,B,nm,f: free(s,n+nm,poly([V(*p,zt) for p in round_(cx,cy,r*A)])+poly([V(*p,zt) for p in round_(cx,cy,r*B)[::-1]]),f)
    Rg(.965,.845,' rim',grad([(0,W,88 if q_ else 62),(45,W,20),(100,W,46)],50)); free(s,n+' field',poly([V(*p,zt) for p in round_(cx,cy,r*.845)]),grad([(0,mat(tone,.55),100),(60,mat(tone,.86),100),(100,mat(tone,1.05),100)],50),ln('050B18',30,.7))
    for j in range(32): a=2*math.pi*j/32; px,py=at(a,r*.765,zt); free(s,f'{n} bead {j}',oval(px,py,.017*r*V.k,.011*r*V.k),SOL('a1' if q_ else W,64))
    q.get('icon') and mark(Face(s,V,'top',x,y,z,w,d,h),n,q['icon'],tone,.46); return i
def papers(s,n,V,q,x,y,z,w,d,h,tone):
    k=q.get('count',6); h=min(h,.09*k*min(w,d)/2); g=h/k; i=None; O=((0,0),(.022,-.012),(-.012,.016),(.016,.010),(-.018,-.010),(0,0))
    W_,D_=w*.95,d*.95
    for j in range(k):
        a,b=O[(j-k)%6]; zz=z+j*g; X,Y=x+w*.025+a*w,y+d*.025+b*d; f=.17*W_
        P=[(X,Y),(X+W_-(f if j==k-1 else 0),Y)]+([(X+W_,Y+f)] if j==k-1 else [])+[(X+W_,Y+D_),(X,Y+D_)]
        S3.slab3(f'{n} sheet {j+1}', 'clear', P, [], zz, zz+g*.80)
        H=hull([V(*p,u) for p in P for u in(zz,zz+g*.80)]); c=free(s,f'{n} {j+1}' if j else n,poly(H),grad([(0,('a2',('satMod',60000),('lumMod',30000),('lumOff',68000)),100),(100,('a2',('satMod',70000),('lumMod',48000),('lumOff',48000)),100)],0),ln('a2',46,.35)); i=i or s.id
        free(s,f'{n} sheet {j+1}',poly([V(*p,zz+g*.80) for p in P]),SOL('F7F9FD'),ln('a2',40,.35))
    zt=z+h-g*.2; T=Face(s,V,'top',X,Y,z,W_,D_,h-g*.2); R=fr(T); L=fl(T); fx=f/W_; fy=f/D_
    free(s,n+' fold shade',poly([T.p(u*T.w,v*T.h) for u,v in((1-fx-.035,0),(1,fy+.035),(1-fx*.9,fy*.95))]),SOL('a1',18)); free(s,n+' fold',poly([V(X+W_-f,Y,zt),V(X+W_,Y+f,zt),V(X+W_-f*.93,Y+f*.93,zt+.05*w)]),grad([(0,W,100),(100,('a2',('lumMod',34000),('lumOff',64000)),100)],70),ln('a1',44,.45))
    R(n+' mark',.09,.80,.075,.11,SOL('a1'),NOLINE,.01); L(n+' title',[(.105,.74),(.105,.42)],'a1',94,2.2); L(n+' title 2',[(.15,.74),(.15,.54)],'a1',46,1)
    for j in range(4): L(f'{n} line {j}',[(.245+j*.05,.90),(.245+j*.05,.12 if j<3 else .46)],'a1',44,.9)
    R(n+' table head',.475,.10,.055,.80,SOL('a1',22),NOLINE,.003); [L(f'{n} table {j}',[(.475+.055*(j+1),.90),(.475+.055*(j+1),.10)],'a1',28,.5) for j in range(5)]; [L(f'{n} column {j}',[(.475,v),(.75,v)],'a1',22,.5) for j,v in enumerate((.62,.36))]; [L(f'{n} sum {j}',[(.558+j*.055,.28),(.558+j*.055,.14)],'a3' if j==3 else 'a1',95 if j==3 else 66,1.1) for j in range(4)]
    L(n+' sign line',[(.90,.90),(.90,.60)],'a1',50,.6); free(s,n+' signature',poly([T.p(u*T.w,v*T.h) for u,v in((.885,.88),(.835,.85),(.893,.82),(.85,.78),(.885,.75),(.86,.70),(.88,.64))],False),NOFILL,ln('a2',100,1.1)); dot_(T,n+' seal',.865,.22,.062*W_,SOL('a3',16),ln('a3',90,1)); dot_(T,n+' seal ring',.865,.22,.040*W_,NOFILL,ln('a3',70,.6)); return i
def database(s,n,V,q,x,y,z,w,d,h,tone):
    k=q.get('count',3); g=h*.055; t=(h-g*(k-1))/k; r=min(w,d)/2; cx,cy=x+w/2,y+d/2; R0=round_(cx,cy,r); i=None; at=lambda a,rr,zz: V(cx+rr*math.cos(math.radians(a)),cy+rr*math.sin(math.radians(a)),zz); band=lambda a,b,zb,zt,m=10: poly([at(a+(b-a)*j/m,r,zt) for j in range(m+1)]+[at(b-(b-a)*j/m,r,zb) for j in range(m+1)])
    for j in range(k):
        z0=z+j*(t+g); j and block(s,f'{n} neck {j}',V,inset(R0,r*.06),z0-g,z0,'main',foot=False,lid=False); i=block(s,f'{n} {j+1}' if j else n,V,R0,z0,z0+t,tone,see=False)
        free(s,f'{n} groove {j+1}',poly([at(a,r,z0+t*.80) for a in range(-44,136,6)],False),NOFILL,ln('a1',30,.7)); free(s,f'{n} groove light {j+1}',poly([at(a,r,z0+t*.80-.014) for a in range(-44,136,6)],False),NOFILL,ln(W,80,.6))
        free(s,f'{n} bay {j+1}',band(56,92,z0+t*.26,z0+t*.60),grad([(0,DEEP,100),(100,'a1',100)],90),ln(W,80,.5))
        for m,a in enumerate((86,79.5)): p=at(a,r,z0+t*.43); e=.026*V.k; c='a3' if j==k-1 and m==0 else 'mute'; free(s,f'{n} glow {j}.{m}',oval(*p,e*2,e*2.2),radial([(0,c,70),(70,c,0),(100,c,0)],50,50)); free(s,f'{n} lamp {j}.{m}',oval(*p,e*.8,e),SOL((c,('lumOff',26000))))
        for m in range(4): a=61+m*3.6; free(s,f'{n} bay slot {j}.{m}',poly([at(a,r,z0+t*.34),at(a,r,z0+t*.52)],False),NOFILL,ln(W,54,.9))
        for m,a in enumerate((8,-8,-24)): free(s,f'{n} vent {j}.{m}',band(a-5,a+5,z0+t*.40,z0+t*.47,4),SOL('a1',44))
    zt=z+h; el=lambda rr:poly([V(*p,zt) for p in round_(cx,cy,rr)]); free(s,n+' platter',el(r*.80),grad([(0,('a2',('lumMod',36000),('lumOff',60000)),100),(55,('a2',('lumMod',10000),('lumOff',88000)),100),(100,W,100)],50),ln('a1',34,.6))
    for m,(a,b) in enumerate(((200,232),(20,52))): free(s,f'{n} platter light {m}',poly([at(a+(b-a)*j/8,r*.77,zt) for j in range(9)]+[at(b-(b-a)*j/8,r*.26,zt) for j in range(9)]),SOL(W,72 if m==0 else 88))
    [free(s,f'{n} track {rr}',el(r*rr),NOFILL,ln('a1',18,.5)) for rr in(.62,.44)]; free(s,n+' hub shade',el(r*.24),SOL('a1',26)); block(s,n+' hub',V,round_(cx,cy,r*.19),zt,zt+.05*r,'main',.02*r,foot=False)
    for a in(45,135,225,315): p=at(a,r*.90,zt); free(s,f'{n} bolt {a}',oval(*p,.022*V.k,.014*V.k),SOL('a1',60),ln(W,90,.4))
    return i
def outline_(s,n,V,q,x,y,z,w,d,h,tone):
    i=extrude(s,n,V,q,x,y,z,w,d,h,tone)
    if q.get('draw')!='gear': return i
    r=min(w,d)/2; cx,cy=x+w/2,y+d/2; zt=z+h; el=lambda rr:[V(*p,zt) for p in round_(cx,cy,rr)]; ring=lambda A,B:poly(el(r*A))+poly(el(r*B)[::-1])
    free(s,n+' dish',ring(.70,.46),grad([(0,mat(tone,.30),100),(55,mat(tone,.60),100),(100,mat(tone,.95),100)],50),ln('050B18',34,.6)); free(s,n+' dish light',poly(low(el(r*.70)),False),NOFILL,ln(W,60,.8)); free(s,n+' hub light',poly(low(el(r*.46)),False),NOFILL,ln('050B18',40,.8))
    for j in range(6):
        a=math.radians(30+60*j); bx,by=cx+r*.58*math.cos(a),cy+r*.58*math.sin(a); e=lambda rr,zz=zt:poly([V(*p,zz) for p in round_(bx,by,rr,24)]); free(s,f'{n} bolt shade {j}',e(.062*r,zt-.03*r),SOL('050B18',46)); free(s,f'{n} bolt {j}',e(.055*r),grad([(0,W,96),(100,mat(tone,.8),100)],50)); free(s,f'{n} bolt hex {j}',poly([V(*p,zt) for p in round_(bx,by,.026*r,6)]),SOL('050B18',62))
    return i
def cone(s, n, V, q, x, y, z, w, d, h, tone):
    """A cone, or a cut cone when top is above 0. The foot is rounded into the light like the other solids."""
    S3.body(n, tone, [[(*p, z) for p in round_(x + w / 2, y + d / 2, min(w, d) / 2)], [(*p, z + h) for p in round_(x + w / 2, y + d / 2, min(w, d) / 2 * q['top'])] if q.get('top') else [(x + w / 2, y + d / 2, z + h)]])
    r = min(w, d) / 2; c = (x + w / 2, y + d / 2); r1 = r * q.get('top', 0); R = round_(*c, r); H = hull([V(*p, z) for p in R] + [V(*p, z + h) for p in (round_(*c, r1) if r1 else [c])]); u = tone in ('clear', 'quiet'); e = side(tone)
    free(s, n + ' wall', poly(H), walls(V, R, tone), ln(edge(tone), 62, .7) if u and not s.T['dark'] else ln('FFFFFF', 60 if u else 30, .5)); i = s.id; free(s, n + ' depth', poly(H), grad([(0, 'FFFFFF', 26), (30, 'FFFFFF', 0), (45, e, 0), (85, e, 24 if u else 30), (100, e, 46 if u else 62)], 90)); free(s, n + ' lit foot', poly([(a, b - .022 * V.k - .008) for a, b in low([V(*p, z) for p in R])], False), NOFILL, ln('FFFFFF', 72 if u else 34, 1.0)); r1 and top(s, n, V, [round_(*c, r1)], z + h, tone, .03); return i
def sphere(s, n, V, q, x, y, z, w, d, h, tone):
    r0 = min(w, d, h) / 2; S3.body(n, tone, [[(x + w / 2, y + d / 2, z)], *[[(*p, z + r0 - r0 * math.cos(math.pi * j / 18)) for p in round_(x + w / 2, y + d / 2, r0 * math.sin(math.pi * j / 18), 40)] for j in range(1, 18)], [(x + w / 2, y + d / 2, z + 2 * r0)]])
    r = min(w, d, h) / 2; a, b = V(x + w / 2, y + d / 2, z + r); k = r * 1.2247 * V.k; u = tone in ('clear', 'quiet'); e = side(tone)
    free(s, n + ' ball', oval(a, b, k, k), radial([(0, mat(tone, 1.15), 100), (30, mat(tone, .92), 100), (66, mat(tone, .56), 100), (100, mat(tone, .22), 100)], 34, 24), ln(edge(tone), 60, .7) if u and not s.T['dark'] else NOLINE); i = s.id
    free(s, n + ' return light', oval(a, b, k * .985, k * .985), radial([(0, e, 74), (34, e, 30), (62, e, 0), (100, e, 0)], 62, 96)); free(s, n + ' window light', move(into(parse('M12 0H88C96 0 100 4 100 12V88C100 96 96 100 88 100H12C4 100 0 96 0 88V12C0 4 4 0 12 0Z'), -.17, -.12, .34, .24, False), lambda p, v: (a - k * .34 + (p * .92 - v * .30) * k, b - k * .46 + (v + p * -.34) * k)), grad([(0, 'FFFFFF', 92), (100, 'FFFFFF', 34)], 80)); free(s, n + ' rim light', arc_(a, b, k * .93, 28, 112), NOFILL, ln('FFFFFF', 66, 1.1)); return i
def arc_(a, b, r, t0, t1): t0, t1 = math.radians(t0), math.radians(t1); return [('M', a + r * math.cos(t0), b + r * math.sin(t0))] + arc(a, b, r, r, t0, t1)
def pyramid(s, n, V, q, x, y, z, w, d, h, tone):
    S3.body(n, tone, [[(x, y, z), (x + w, y, z), (x + w, y + d, z), (x, y + d, z)], [(x + w / 2, y + d / 2, z + h)]])
    a = V(x + w / 2, y + d / 2, z + h); i = None; u = tone in ('clear', 'quiet'); e = side(tone); F = V(x + w, y + d, z)
    for m, (p, k) in (('left', (V(x, y + d, z), .92)), ('right', (V(x + w, y, z), .50))):
        O = poly([a, F, p]); free(s, f'{n} {m}', O, grad([(0, mat(tone, k + .10), 100), (100, mat(tone, k - .16), 100)], 90), ln(edge(tone), 56, .6) if u and not s.T['dark'] else NOLINE); i = i or s.id; free(s, f'{n} {m} depth', O, grad([(0, 'FFFFFF', 26), (28, 'FFFFFF', 0), (50, e, 0), (100, e, 46)], 90))
    for m, p in (('front', F), ('left', V(x, y + d, z)), ('right', V(x + w, y, z))): free(s, f'{n} {m} edge', poly([a, p], False), NOFILL, ln('FFFFFF', 92 if m == 'front' else 40, 1.3 if m == 'front' else .6))
    return i
def steps(s, n, V, q, x, y, z, w, d, h, tone):
    k = q.get('count', 4); i = None
    for j in range(k): i = block(s, f'{n} step {j + 1}' if i else n, V, rrect(x + w * j / k, y, w / k, d, w / k * .10), z, z + h * (k - j) / k, tone, .025)
    return i
def ramp(s, n, V, q, x, y, z, w, d, h, tone):
    S3.body(n, tone, [[(x, e, z), (x + w, e, z), (x, e, z + h)] for e in (y, y + d)])
    u = tone in ('clear', 'quiet'); l = ln(edge(tone), 60, .7) if u and not s.T['dark'] else NOLINE; O = poly([V(x, y + d, z), V(x + w, y + d, z), V(x, y + d, z + h)]); free(s, n + ' side', O, grad([(0, mat(tone, .74), 100), (100, mat(tone, .50), 100)], 90), l); i = s.id; free(s, n + ' side depth', O, grad([(0, side(tone), 0), (45, side(tone), 0), (100, side(tone), 44)], 90)); S = [V(x, y, z + h), V(x + w, y, z), V(x + w, y + d, z), V(x, y + d, z + h)]
    free(s, n + ' slope', poly(S), grad([(0, mat(tone, 1.05), 100), (60, mat(tone, .88), 100), (100, mat(tone, .70), 100)], 40), l); free(s, n + ' slope light', poly(S), radial([(0, 'FFFFFF', 52 if u else 26), (60, 'FFFFFF', 0), (100, 'FFFFFF', 0)], 20, 8), ln('FFFFFF', 80 if u else 46, .6)); return i
def foot(q, a, b):
    """The outline a solid leaves on the floor, for its shadow."""
    if q['solid'] in ROUND: return round_(a[0] + b[0] / 2, a[1] + b[1] / 2, min(b[0], b[1]) / 2 * (.62 if q['solid'] == 'sphere' else 1))
    if q['solid'] == 'terminal': return rrect(a[0], a[1] + b[1] * .22, b[0], b[1] * .56, .01)
    if q['solid'] == 'cloud': t = b[1] * .30; return rrect(a[0] + b[0] * .14, a[1] + (b[1] - t) / 2, b[0] * .72, t, t * .4)
    if q['solid'] == 'truck': return rrect(a[0] + b[0] * .02, a[1] + b[1] * .06, b[0] * .96, b[1] * .90, .06 * b[1])
    if q['solid'] == 'phone': t = max(.07, .058 * b[2]); return rrect(a[0] + (b[0] - t) / 2, a[1], t, b[1], t * .4)
    if q['solid'] == 'outline':
        P = max(flat(into(outline(q), a[0], a[1], b[0], b[1])), key=lambda r: abs(area(r))); return P
    return rrect(a[0], a[1], b[0], b[1], {'server': .07, 'parcel': .035, 'building': .03, 'laptop': .07, 'papers': .03, 'tray': .07}.get(q['solid'], q.get('corner', .16)) * min(b[0], b[1]))
STAGES = ('plain', 'floor', 'plinths', 'street')
def slab(s, n, V, P, z0, z1, N, road=False):
    """A low stage of glass: frosted white on a light page, smoked blue on a dark one."""
    S3.slab3(n, 'clear', P, [], z0, z1)
    k = V.k; c = '000000' if N else s.T['shadow']; F = poly([V(*p, z0) for p in inset(P, .05)]); H = hull([V(*p, z) for p in P for z in (z0, z1)]); a2 = lambda m, o, t=60: ('a2', ('satMod', t * 1000), ('lumMod', m * 1000), ('lumOff', o * 1000))
    free(s, n + ' glow', F, solid(c, 40), NOLINE, shadow(a2(70, 26, 90) if N else a2(80, 24, 70), 34 if N else 30, min(1.0, .80 * k), 0)); free(s, n + ' far shadow', F, solid(c, 40), NOLINE, shadow(c, 60 if N else 30, min(.42, .34 * k), min(.20, .16 * k))); free(s, n + ' contact', F, solid(c, 40), NOLINE, shadow(c, 70 if N else 40, .07, .03))
    free(s, n + ' wall', poly(H), grad([(0, a2(66, 6), 100), (100, ('a1', ('lumMod', 78000)), 100)] if N else [(0, a2(24, 74), 100), (100, a2(58, 36), 100)], 90), ln(W, 26, .4) if N else ln('a2', 40, .4)); i = s.id
    T = poly([V(*p, z1) for p in P]); G = ([(0, '56657C', 100), (100, '37455C', 100)] if not N else [(0, '3A4A63', 100), (100, '222E43', 100)]) if road else [(0, a2(74, 14), 100), (55, a2(66, 4), 100), (100, ('a1', ('lumMod', 96000), ('lumOff', 8000)), 100)] if N else [(0, a2(17, 80), 100), (50, a2(9, 89), 100), (100, 'FFFFFF', 100)]
    free(s, n + ' top', T, grad(G, 90), ln(W, 46 if N else 100, .7)); e = low([V(*p, z1) for p in P]); free(s, n + ' near edge light', lens(e, .022 * k, -.004 * k), solid(W, 78 if N else 100)); return i
def stage_plan(kind, I, fz, row):
    """The outlines of the stage, one for each thing or one for all, and how thick it is."""
    U = [t for t in I if t[2][2] <= fz + 1e-9 and t[1]['solid'] not in ('tray', 'mesh')]
    if kind not in STAGES[1:] or not U or any(t[1]['solid'] in ('tray', 'mesh') for t in I): return [], 0
    big = max(math.hypot(*(t[3][:2])) for t in U); th = .055 * big; mid = lambda t: (t[2][0] + t[3][0] / 2, t[2][1] + t[3][1] / 2)
    if kind == 'plinths': return [(t[0], round_(*mid(t), disc_of(t, U), 72), False) for t in U], th
    m = .15 * big
    my = lambda t: (2.0 if t[1]['solid'] == 'truck' else 1) * m
    if kind == 'street' and row: return [(t[0], rrect(t[2][0] - m, t[2][1] - my(t), t[3][0] + 2 * m, t[3][1] + 2 * my(t), .10 * big), t[1]['solid'] == 'truck') for t in U], th
    if row:                                                 # one long stage across the page, its ends round
        c = [mid(t) for t in U]; dp = max(t[3][0] + t[3][1] for t in U) / 2 ** 1.5 * 1.10; f = lambda a, b: ((a + b) / 2 ** .5, (b - a) / 2 ** .5); cs = [(p[0] - p[1]) / 2 ** .5 for p in c]; pm = sum((p[0] + p[1]) / 2 ** .5 for p in c) / len(c); hw = [(t[3][0] + t[3][1]) / 2 ** 1.5 for t in U]; a0, a1 = min(a - b for a, b in zip(cs, hw)) - .16 * big, max(a + b for a, b in zip(cs, hw)) + .16 * big
        return [('Stage', [f(*p) for p in rrect(a0, pm - dp, a1 - a0, 2 * dp, dp * .62, 14)], False)], th
    x0, y0, x1, y1 = min(t[2][0] for t in U) - m * 1.4, min(t[2][1] for t in U) - m * 1.4, max(t[2][0] + t[3][0] for t in U) + m * 1.4, max(t[2][1] + t[3][1] for t in U) + m * 1.4; return [('Stage', rrect(x0, y0, x1 - x0, y1 - y0, .22 * big), False)], th
def disc_of(t, U):
    need = lambda t: (min(t[3][:2]) / 2 * 1.24 if t[1]['solid'] in ROUND else math.hypot(*t[3][:2]) / 2 * 1.10); return max(need(t), .74 * max(map(need, U)))
def stage(s, V, kind, plan, th, I, z, N, row):
    """Paints the stage: slabs, what lies on them, and the faint mirror image of each thing."""
    k = V.k; tint = lambda a: ('a2', ('satMod', 60000), ('lumOff', 24000)) if N else 'a2'
    for n, P, road in plan:
        n += ' stage' if n != 'Stage' else ''; slab(s, n, V, P, z - th, z, N, road); xs, ys = [p[0] for p in P], [p[1] for p in P]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); w, d = x1 - x0, y1 - y0; ln_ = lambda nm, L, c, a, wd: free(s, n + nm, [g for l in L for g in poly([V(*p, z) for p in l], False)], NOFILL, ln(c, a, wd))
        if kind == 'plinths': free(s, n + ' line', poly([V(*p, z) for p in inset(P, .055 * w)]), NOFILL, ln(W if N else 'a2', 34, .6))
        elif kind == 'floor': free(s, n + ' line', poly([V(*p, z) for p in inset(P, .13 * min(1, w))]), NOFILL, ln(W if N else 'a2', 26, .6))
        elif road or any(t[1]['solid'] == 'truck' for t in I) and not row:
            if not road: t = next(t for t in I if t[1]['solid'] == 'truck'); y0, y1 = max(y0, t[2][1] - .22 * t[3][1]), min(y1, t[2][1] + t[3][1] * 1.22); d = y1 - y0; free(s, n + ' road', poly([V(*p, z) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]), grad([(0, '56657C', 100), (100, '37455C', 100)], 60), ln(W, 90, .8)); pave(ln_, x0, x1, min(ys), y0, N) if y0 > min(ys) + .2 else None; pave(ln_, x0, x1, y1, max(ys), N) if y1 < max(ys) - .2 else None
            e = .05 * w; m = 7; g = (w - 2 * e) / (m * 1.7 - .7); ln_(' lane', [[(x0 + e, y1 - .065 * d), (x1 - e, y1 - .065 * d)]], W, 80, 1.1); ln_(' dashes', [[(x0 + e + j * 1.7 * g, y0 + .10 * d), (x0 + e + (j * 1.7 + 1) * g, y0 + .10 * d)] for j in range(m)], W, 74, 1.3)
        else: pave(ln_, x0, x1, y0, y1, N)
    for n, q, a, b in I:                                    # the mirror image: only the lowest part, soft, and never past the edge
        if a[2] > z + 1e-9 or q['solid'] in ('tray', 'mesh', 'cloud', 'truck'): continue
        F = [V(*p, z) for p in foot(q, a, b)]; r = .26 * min(b[2], .8 * max(b[:2])) * k; C = next((P for m, P, _ in plan if m in (n, 'Stage')), None)
        if not C or any(m == n and rd for m, _, rd in plan): continue
        M = cut(hull(F + [(u, v + r) for u, v in F]), [V(*p, z) for p in C]); c = {'main': 'a1', 'highlight': 'a3', 'good': 'mute', 'decision': 'a5'}.get(q.get('tone', 'clear')); hi = min(v for _, v in F); lo_ = max(v for _, v in F) + r; p = lambda v: 100 * (v - hi) / (lo_ - hi)
        M and free(s, n + ' mirror image', poly(M), grad([(0, c or (W if N else 'a2'), 26 if c else 20 if N else 18), (50, c or (W if N else 'a2'), 20 if c else 13 if N else 12), (100, c or (W if N else 'a2'), 0)], 90))
def pave(ln_, x0, x1, y0, y1, N):
    """Paving: a kerb line and wide joints, hardly there."""
    g = max(.42, min(x1 - x0, y1 - y0) / 5); e = .10 * g * 2; nx, ny = max(1, round((x1 - x0) / g)), max(1, round((y1 - y0) / g)); c = W if N else 'a2'; ln_(' joints', [[(x0 + (x1 - x0) * i / nx, y0 + e), (x0 + (x1 - x0) * i / nx, y1 - e)] for i in range(1, nx)] + [[(x0 + e, y0 + (y1 - y0) * i / ny), (x1 - e, y0 + (y1 - y0) * i / ny)] for i in range(1, ny)], c, 20 if N else 24, .5)
def rest(s, n, V, P, z, N):
    """The shadow of a thing on a stage: closer and lighter than on the open page, so it stays on the glass."""
    k = V.k; c = '000000' if N else s.T['shadow']; F = poly([V(*p, z + .01) for p in inset(P, .07 * min(1, max(p[0] for p in P) - min(p[0] for p in P)))]); free(s, n + ' far shadow', F, solid(c, 60), NOLINE, shadow(c, 56 if N else 40, min(.24, .20 * k), min(.10, .08 * k))); free(s, n + ' contact', F, solid(c, 60), NOLINE, shadow(c, 80 if N else 66, min(.08, .065 * k), min(.03, .026 * k)))
def row_ends(V, A, B, z):
    """A line between two things in a row runs from the side of one to the side of the other, with a little air, never under them."""
    out = lambda t: (min(t[3][:2]) / 2 ** 1.5 if t[1]['solid'] in ROUND else min(t[3][:2]) / 2) + .12; m = lambda t: (t[2][0] + t[3][0] / 2, t[2][1] + t[3][1] / 2); (ax, ay), (bx, by) = m(A), m(B); s_ = 1 if bx - by > ax - ay else -1; p, q = out(A) * s_, out(B) * s_; return [V(ax + p, ay - p, z), V(bx - q, by + q, z)]
# ---- things for business pages
def terminal(s, n, V, q, x, y, z, w, d, h, tone):
    """A card terminal: a sloping face with a screen and keys, a paper slip and a card in its foot."""
    Y = y + d * .22; D_ = d * .56; lo, hi = h * .62, h; K = [(x, Y, z), (x + w, Y, z), (x + w, Y + D_, z), (x, Y + D_, z)]; top_ = [V(x, Y, z + hi), V(x + w, Y, z + lo), V(x + w, Y + D_, z + lo), V(x, Y + D_, z + hi)]; q_ = tone in ('clear', 'quiet'); g = lambda u, v, up=0: V(x + w * (1 - v), Y + D_ * (1 - u) if False else Y + D_ * u, z + hi + (lo - hi) * (1 - v) + up)
    p = lambda u, v, up=0: V(x + w * v, Y + D_ * (1 - u), z + hi + (lo - hi) * v + up)                        # u across, v from the back to the front, along the slope
    def on(nm, u, v, a, b, f, l=NOLINE, r=.02): free(s, n + nm, move(into(parse('M12 0H88C96 0 100 4 100 12V88C100 96 96 100 88 100H12C4 100 0 96 0 88V12C0 4 4 0 12 0Z') if r else poly([(0, 0), (1, 0), (1, 1), (0, 1)]), u, v, a, b, False), lambda c, e: p(c, e)), f, l)
    slip = [p(.24, .02), p(.76, .02), p(.76, .02, h * .95), p(.24, .02, h * .95)]; Z = [(a[0] + (b[0] - a[0]) * j / 8, a[1] + (b[1] - a[1]) * j / 8 + (.035 * V.k if j % 2 else 0)) for a, b in ((slip[2], slip[3]),) for j in range(9)]; free(s, n + ' slip', poly([slip[0], slip[1], *Z]), grad([(0, W, 100), (100, 'E9EEF8', 100)], 90), ln('a1', 36, .5)); [free(s, f'{n} slip line {j}', poly([p(.34, .02, h * (.82 - j * .15)), p(.66 - .10 * (j % 2), .02, h * (.82 - j * .15))], False), NOFILL, ln('a1', 62, 1.0)) for j in range(4)]
    S3.body(n, tone, [K, [getattr(p, 'at', (0, 0, 0)) for p in top_]])
    H = hull([V(*k) for k in K] + top_); free(s, n + ' wall', poly(H), walls(V, [k[:2] for k in K], tone), ln('a2', 55, .5) if q_ and not night(s) else ln(W, 30, .4)); i = s.id; free(s, n + ' depth', poly(H), grad([(0, side(tone), 0), (55, side(tone), 0), (100, side(tone), 52)], 90))
    free(s, n + ' cut edge', poly(top_), grad([(0, W, 100), (100, mat(tone, .9), 100)], 32)); on(' face', .03, .03, .94, .94, grad([(0, mat(tone, 1.0), 100), (100, mat(tone, .74), 100)], 52), ln(W, 90, .6)); on(' bezel', .09, .07, .82, .34, SOL('0A1220'), ln(W, 80, .6)); on(' screen', .13, .10, .74, .28, grad([(0, ('a1', ('lumMod', 86000)), 100), (100, ('a1', ('lumOff', 14000)), 100)], 90)); on(' amount', .24, .17, .52, .055, SOL(W, 96)); on(' amount sub', .34, .275, .32, .030, SOL(W, 56))
    for r in range(4):
        for c in range(3): t = ('a3', 'a2', 'mute')[c] if r == 3 else None; on(f' key {r + 1}.{c + 1}', .13 + c * .26, .48 + r * .115, .22, .085, SOL(t) if t else grad([(0, W, 100), (100, ('a2', ('lumMod', 20000), ('lumOff', 76000)), 100)], 90), ln('a1' if q_ and not t else W, 44, .5))
    a = [V(x + w, Y + D_ * .22, z + lo * .42), V(x + w, Y + D_ * .78, z + lo * .42)]; b = [V(x + w * 1.36, Y + D_ * .78, z + lo * .42), V(x + w * 1.36, Y + D_ * .22, z + lo * .42)]; free(s, n + ' slot', poly([V(x + w, Y + D_ * .14, z + lo * .50), V(x + w, Y + D_ * .86, z + lo * .50), V(x + w, Y + D_ * .86, z + lo * .34), V(x + w, Y + D_ * .14, z + lo * .34)]), SOL('050B18', 78)); free(s, n + ' card', poly([*a, *b]), grad([(0, ('a3', ('lumOff', 12000)), 100), (100, 'a3', 100)], 40), ln(W, 70, .5), shadow(s.T['shadow'], 46, .08, .06)); return i
def bankcard(s, n, V, q, x, y, z, w, d, h, tone):
    """A payment card lying just above the floor."""
    t = .035 * max(w, d); u = .02; i = block(s, n, V, rrect(x, y, w, d, .08 * min(w, d)), z + u, z + u + t, tone, .012, see=False, shine=False); T = Face(s, V, 'top', x, y, z, w, d, u + t); q_ = tone in ('clear', 'quiet'); c = 'a1' if q_ else W; g = lambda a, b, e, f, nm, fi, l=NOLINE, r=.02: fr(T)(nm, b, 1 - a - e, f, e, fi, l, r)      # reads from the lower left to the upper right
    g(.09, .24, .15, .20, n + ' chip', grad([(0, ('a3', ('satMod', 70000), ('lumOff', 26000)), 100), (100, ('a3', ('satMod', 60000), ('lumOff', 6000)), 100)], 50), ln(W, 80, .5), .03); [fl(T)(f'{n} chip line {j}', [(.24 + .20 * (j + 1) / 4, 1 - .10), (.24 + .20 * (j + 1) / 4, 1 - .23)], '050B18', 40, .6) for j in range(3)]
    for j in range(3): R_ = (.045 + j * .03) * w; free(s, f'{n} wave {j}', move([('M', *(lambda t0: (R_ * math.cos(t0), R_ * math.sin(t0)))(math.radians(-128)))] + arc(0, 0, R_, R_, math.radians(-128), math.radians(-52)), lambda a, b: T.p(T.w * .34 + a, T.h * .70 + b)), NOFILL, ln(c, 80, 1.1))
    [g(.09 + j * .165, .56, .13, .055, f'{n} number {j}', SOL(c, 88), NOLINE, .012) for j in range(4)]; g(.09, .78, .30, .045, n + ' holder', SOL(c, 60), NOLINE, .01); dot_(T, n + ' mark a', .80, .17, .085 * d, SOL('a3', 92)); dot_(T, n + ' mark b', .80, .17 + .075, .085 * d, SOL(c if q_ else W, 58))
    free(s, n + ' band of light', poly([T.p(a * T.w, b * T.h) for a, b in ((.02, .62), (.02, .42), (.98, .22), (.98, .50))]), grad([(0, W, 34 if q_ else 20), (100, W, 0)], 20)); return i
def shop(s, n, V, q, x, y, z, w, d, h, tone):
    """A storefront: awning, window with goods, door, sign and a roof."""
    i = block(s, n, V, rrect(x, y, w, d, .035 * w), z, z + h, tone, .03, see=False, shine=False); F = Face(s, V, 'left', x, y, z, w, d, h); R = fr(F); L = fl(F); G = Face(s, V, 'right', x, y, z, w, d, h); g = SOL(DEEP); glas = grad([(0, ('a1', ('lumMod', 76000)), 100), (100, ('a1', ('lumOff', 18000)), 100)], 90)
    R(n + ' sign', .10, .07, .80, .13, grad([(0, ('a1', ('lumOff', 10000)), 100), (100, 'a1', 100)], 90), ln(W, 80, .5), .02); L(n + ' sign word', [(.34, .135), (.66, .135)], W, 96, 2.0); R(n + ' window', .07, .40, .52, .46, glas, ln(W, 92, .8), .02); R(n + ' window sill', .05, .875, .56, .025, SOL(W, 96), NOLINE, .005); L(n + ' shelf', [(.08, .63), (.58, .63)], W, 70, .8)
    for j, (u, v, a, b, c) in enumerate(((.12, .52, .07, .11, W), (.23, .49, .09, .14, 'a3'), (.37, .53, .06, .10, W), (.48, .50, .06, .13, ('a2', ('lumOff', 22000))), (.13, .72, .10, .13, ('a2', ('lumOff', 22000))), (.29, .70, .07, .15, W), (.42, .74, .11, .11, W))): R(f'{n} goods {j}', u, v, a, b, SOL(c, 92 if c == 'a3' else 80), NOLINE, .008)
    R(n + ' door', .67, .40, .23, .575, glas, ln(W, 92, .8), .02); L(n + ' door split', [(.785, .41), (.785, .97)], W, 70, .6); L(n + ' handle', [(.755, .66), (.755, .76)], 'a3', 100, 1.6); R(n + ' step', .63, .965, .31, .035, SOL(W, 96), ln('a1', 30, .4), .004)
    R2 = fr(G); [R2(f'{n} side window {j}', .14 + j * .40, .40, .30, .34, glas, ln(W, 86, .6), .02) or fl(G)(f'{n} side sill {j}', [(.12 + j * .40, .77), (.46 + j * .40, .77)], W, 92, 1.2) for j in range(2)]
    o = .24 * d; m = 8; a, b = z + h * .74, z + h * .60; U = lambda u, k: V(x + w * u, y + d + o * k, a + (b - a) * k); free(s, n + ' awning shade', poly([F.p(.04 * F.w, .27 * F.h), F.p(.96 * F.w, .27 * F.h), F.p(.99 * F.w, .47 * F.h), F.p(.07 * F.w, .47 * F.h)]), SOL('050B18', 26))
    for j in range(m):
        u0, u1 = .02 + .96 * j / m, .02 + .96 * (j + 1) / m; c = ('a1', ('lumOff', 6000)) if j % 2 == 0 else W; free(s, f'{n} awning {j + 1}', poly([U(u0, 0), U(u1, 0), U(u1, 1), U(u0, 1)]), grad([(0, c, 100), (100, 'a1' if j % 2 == 0 else ('a2', ('lumMod', 18000), ('lumOff', 80000)), 100)], 90)); p0, p1 = U(u0, 1), U(u1, 1); e = .085 * h * V.k; mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2; free(s, f'{n} valance {j + 1}', [('M', *p0), ('L', *p1), ('L', p1[0], p1[1] + e * .5), ('C', p1[0], p1[1] + e * 1.15, p0[0], p0[1] + e * 1.15, p0[0], p0[1] + e * .5), ('Z',)], SOL(('a1', ('lumMod', 80000)) if j % 2 == 0 else ('a2', ('lumMod', 14000), ('lumOff', 84000))))
    free(s, n + ' awning light', poly([U(.02, 1), U(.98, 1)], False), NOFILL, ln(W, 80, .8)); roof(s, n, V, x, y, z + h, w, d, tone); return i
def roof(s, n, V, x, y, z, w, d, tone):
    """A sunken roof with one unit on it."""
    free(s, n + ' roof well', poly([V(*p, z) for p in rrect(x + .06 * w, y + .06 * w, w - .12 * w, d - .12 * w, .012 * w)]), grad([(0, ('a2', ('lumMod', 42000), ('lumOff', 50000)), 100), (100, ('a2', ('lumMod', 14000), ('lumOff', 84000)), 100)], 70), ln('a1', 40, .5)); u = .22 * w; free(s, n + ' unit shade', poly([V(x + a * w, y + b * d, z) for a, b in ((.20, .20), (.54, .20), (.54, .32), (.20, .48))]), SOL('a1', 16)); block(s, n + ' unit', V, rrect(x + .18 * w, y + .22 * d, u, u, .02 * w), z, z + .10 * w, tone, .02, foot=False); T = Face(s, V, 'top', x + .18 * w, y + .22 * d, z, u, u, .10 * w); dot_(T, n + ' unit fan', .5, .5, .078 * w, SOL(DEEP), ln(W, 90, .6)); fl(T)(n + ' f1', [(.28, .28), (.72, .72)], W, 70, .7); fl(T)(n + ' f2', [(.28, .72), (.72, .28)], W, 70, .7)
def bank(s, n, V, q, x, y, z, w, d, h, tone):
    """Steps, five columns, a deep recess with a door, a pediment with a coin."""
    i = None; st = h * .045; e = w * .05
    for j in range(3): i = block(s, f'{n} step {j + 1}' if i else n, V, rrect(x + j * e, y + j * e, w - 2 * j * e, d - 2 * j * e, .02 * w), z + j * st, z + (j + 1) * st, tone, .012, foot=False)
    X, Y, B, D_ = x + 3 * e, y + 3 * e, w - 6 * e, d - 6 * e; z0 = z + 3 * st; hb = h * .60; dk = .16 * D_
    block(s, n + ' hall', V, rrect(X, Y, B, D_ - dk, .015 * w), z0, z0 + hb, tone, .01, see=False, shine=False, lid=False); F = Face(s, V, 'left', X, Y, z0, B, D_ - dk, hb); fr(F)(n + ' recess', .0, .0, 1, 1, grad([(0, DEEP, 100), (100, ('a1', ('lumOff', 10000)), 100)], 90), NOLINE, .001); fr(F)(n + ' door', .39, .26, .22, .74, grad([(0, ('a3', ('lumOff', 12000)), 100), (100, 'a3', 100)], 90), ln(W, 80, .6), .01); fl(F)(n + ' door split', [(.5, .27), (.5, .99)], W, 80, .6)
    G = Face(s, V, 'right', X, Y, z0, B, D_ - dk, hb); [fr(G)(f'{n} tall window {j}', .12 + j * .29, .20, .17, .56, grad([(0, ('a1', ('lumMod', 80000)), 100), (100, ('a1', ('lumOff', 16000)), 100)], 90), ln(W, 86, .6), .02) for j in range(3)]
    cw = B * .085
    for j in range(5): cx = X + B * (.07 + j * .215); C = round_(cx, Y + D_ - cw * .6, cw / 2, 28); block(s, f'{n} base {j + 1}', V, rrect(cx - cw * .72, Y + D_ - cw * 1.32, cw * 1.44, cw * 1.44, .01), z0, z0 + hb * .045, tone, .008, foot=False); block(s, f'{n} column {j + 1}', V, C, z0 + hb * .045, z0 + hb * .94, tone, .01, see=False, lid=False); block(s, f'{n} cap {j + 1}', V, rrect(cx - cw * .72, Y + D_ - cw * 1.32, cw * 1.44, cw * 1.44, .01), z0 + hb * .94, z0 + hb, tone, .008, foot=False)
    z1 = z0 + hb; eh = h * .075; block(s, n + ' beam', V, rrect(X - e * .4, Y - e * .4, B + e * .8, D_ + e * .8, .012 * w), z1, z1 + eh, tone, .02, foot=False); z2 = z1 + eh; ph = h * .19; a, b, c = (X - e * .4, Y + D_ + e * .4), (X + B + e * .4, Y + D_ + e * .4), (X + B / 2, Y + D_ + e * .4); y0 = Y - e * .4
    free(s, n + ' roof right', poly([V(*c, z2 + ph), V(*b, z2), V(b[0], y0, z2), V(c[0], y0, z2 + ph)]), grad([(0, mat(tone, .92), 100), (100, mat(tone, .52), 100)], 40), ln(W, 80, .5)); S3.body(n + ' roof body', tone, [[(a[0], e_, z2), (b[0], e_, z2), (c[0], e_, z2 + ph)] for e_ in (y0, a[1])]); P_ = lambda k: [V(a[0] + (b[0] - a[0]) * k, a[1], z2 + ph * k * .55), V(b[0] - (b[0] - a[0]) * k, b[1], z2 + ph * k * .55), V(c[0], c[1], z2 + ph * (1 - k * .62))]; free(s, n + ' pediment', poly(P_(0)), grad([(0, W, 100), (100, mat(tone, .74), 100)], 70), ln('a2', 50, .5)); free(s, n + ' pediment field', poly(P_(.13)), grad([(0, mat(tone, .62), 100), (100, mat(tone, .92), 100)], 70), ln('a1', 26, .5))
    m = lambda r: poly([V(c[0] + r * math.cos(t), c[1], z2 + ph * .40 + r * math.sin(t)) for t in [2 * math.pi * j / 32 for j in range(32)]]); free(s, n + ' coin', m(ph * .20), grad([(0, ('a3', ('lumOff', 14000)), 100), (100, 'a3', 100)], 60), ln(W, 80, .6)); free(s, n + ' coin ring', m(ph * .13), NOFILL, ln(W, 70, .5)); return i
def truck(s, n, V, q, x, y, z, w, d, h, tone):
    """A delivery truck from its near side, driving to the lower right: chassis, wheels under the body, load box, cab with a real wheel arch, wind deflector."""
    ct = 'main' if tone in ('clear', 'quiet') else tone; c = 'a1' if tone in ('clear', 'quiet') else W; INK = '0A1220'; GL = ('a1', ('lumMod', 70000)); GH = ('a2', ('lumMod', 78000), ('lumOff', 20000)); PALE = ('a2', ('satMod', 60000), ('lumMod', 26000), ('lumOff', 72000))
    r = min(.158 * h, .098 * w); X1 = x + .695 * w; c0, c1 = X1 + .020 * w, x + w; L = c1 - c0; zb = z + 2.22 * r; Yn, Yf = y + d, y; yn, yf = y + .985 * d, y + .015 * d; zs = z + .78 * r; belt = z + .485 * h; zr = z + .79 * h; ax = c0 + .50 * L; bx = x + .175 * w
    S_ = lambda a, b, yy=yn: V(c0 + a * L, yy, b)                                          # the cab from the side: a along it, b the height
    path = lambda P, cl=True: poly(P, cl); many = lambda PP: [g for P in PP for g in poly(P)]; lines = lambda PP: [g for P in PP for g in poly(P, False)]
    disc = lambda cx, rr, yy, m=44: [V(cx + rr * math.cos(2 * PI_ * j / m), yy, z + r + rr * math.sin(2 * PI_ * j / m)) for j in range(m)]
    def wheel(nm, cx):
        S3.body(n + nm + ' tyre body', '141C2C', [[(cx + r * math.cos(2 * PI_ * j / 40), e, z + r + r * math.sin(2 * PI_ * j / 40)) for j in range(40)] for e in (y + .74 * d, y + .955 * d)]); S3.body(n + nm + ' far tyre body', '141C2C', [[(cx + r * math.cos(2 * PI_ * j / 40), e, z + r + r * math.sin(2 * PI_ * j / 40)) for j in range(40)] for e in (y + .045 * d, y + .26 * d)])
        a, b = y + .955 * d, y + .74 * d; free(s, n + nm + ' tyre', path(hull(disc(cx, r, a) + disc(cx, r, b))), grad([(0, '1B2436', 100), (45, '070C16', 100), (100, '141C2C', 100)], 20)); free(s, n + nm + ' wall', path(disc(cx, r, a)), grad([(0, '36415A', 100), (55, '182032', 100), (100, '0A1220', 100)], 55), ln(W, 30, .5)); free(s, n + nm + ' tread', path(disc(cx, r * .84, a)), NOFILL, ln('000000', 60, .6))
        free(s, n + nm + ' rim', path(disc(cx, r * .64, a)), grad([(0, W, 100), (100, PALE, 100)], 60), ln(INK, 80, .7)); free(s, n + nm + ' dish', path(disc(cx, r * .52, a)), grad([(0, ('a2', ('satMod', 60000), ('lumMod', 62000), ('lumOff', 22000)), 100), (100, W, 100)], 55)); free(s, n + nm + ' holes', many([[V(cx + r * (.375 * math.cos(t) + .062 * math.cos(v)), a, z + r + r * (.375 * math.sin(t) + .062 * math.sin(v))) for v in [2 * PI_ * i / 10 for i in range(10)]] for t in [2 * PI_ * j / 8 for j in range(8)]]), SOL(INK, 84)); free(s, n + nm + ' hub', path(disc(cx, r * .20, a)), grad([(0, W, 100), (100, ('a2', ('lumMod', 70000)), 100)], 60), ln(INK, 50, .5)); free(s, n + nm + ' cap', path(disc(cx, r * .085, a)), SOL('a1'))
    # ---- below the floor
    free(s, n + ' underside', path(hull([V(a, b, e) for a in (x + .02 * w, x + .98 * w) for b in (y + .12 * d, y + .86 * d) for e in (z + r * .72, z + r * 2.1)])), grad([(0, '141D30', 100), (100, '060A14', 100)], 90)); i = s.id
    free(s, n + ' frame', path([V(x + .01 * w, y + .88 * d, z + r * 2.12), V(c0 + .2 * L, y + .88 * d, z + r * 2.12), V(c0 + .2 * L, y + .88 * d, z + r * 1.62), V(x + .01 * w, y + .88 * d, z + r * 1.62)]), grad([(0, ('a1', ('lumMod', 90000), ('lumOff', 14000)), 100), (100, DEEP, 100)], 90), ln(W, 26, .4))
    wheel(' rear', bx)
    g = lambda a, b: V(x + a * w, y + .97 * d, z + b * r); t0, t1 = .505, .640
    free(s, n + ' guard posts', lines([[g(a, 2.15), g(a, .74)] for a in (.325, .460)]), NOFILL, ln(('a2', ('lumMod', 60000)), 100, 1.2)); [free(s, f'{n} guard {j}', path([g(.300, b + .30), g(.485, b + .30), g(.485, b), g(.300, b)]), grad([(0, W, 100), (100, PALE, 100)], 90), ln('a1', 44, .4)) for j, b in enumerate((1.28, .72))]
    free(s, n + ' tank', path([g(t0 + .012, 1.90), g(t1 - .012, 1.90), g(t1, 1.76), g(t1, .84), g(t1 - .012, .70), g(t0 + .012, .70), g(t0, .84), g(t0, 1.76)]), grad([(0, ('a2', ('lumMod', 60000), ('lumOff', 30000)), 100), (26, W, 100), (60, ('a2', ('satMod', 60000), ('lumMod', 60000), ('lumOff', 26000)), 100), (100, ('a1', ('lumMod', 90000)), 100)], 90), ln('a1', 50, .4)); free(s, n + ' tank straps', lines([[g(a, 1.90), g(a, .70)] for a in (t0 + .034, t1 - .034)]), NOFILL, ln(INK, 60, 1.1))
    m0 = [V(bx + r * 1.20 * math.cos(t), y + .975 * d, z + r + r * 1.13 * math.sin(t)) for t in [PI_ * (.10 + .80 * j / 14) for j in range(15)]]; m1 = [V(bx + r * 1.06 * math.cos(t), y + .975 * d, z + r + r * 1.03 * math.sin(t)) for t in [PI_ * (.90 - .80 * j / 14) for j in range(15)]]; free(s, n + ' mudguard', path(m0 + m1), SOL(INK), ln(W, 34, .4))
    free(s, n + ' flap back', path([V(bx - r * 1.22, y + .97 * d, z + 1.55 * r), V(bx - r * 1.08, y + .97 * d, z + 1.55 * r), V(bx - r * 1.08, y + .97 * d, z + .34 * r), V(bx - r * 1.22, y + .97 * d, z + .34 * r)]), SOL(INK), ln(W, 24, .4))
    # ---- the load box
    lw = X1 - x; H_ = z + h - zb; block(s, n, V, rrect(x, y, lw, d, .018 * w), zb, z + h, tone, .022, see=False, shine=False); F = Face(s, V, 'left', x, y, zb, lw, d, H_); R = fr(F); Q = fl(F); G = Face(s, V, 'right', x, y, zb, lw, d, H_)
    R(n + ' skin', .050, .085, .914, .800, grad([(0, W, 78 if c == 'a1' else 16), (100, W, 20 if c == 'a1' else 4)], 70), ln(c, 30, .5), .012)
    ribs = [.050 + .914 * j / 7 for j in range(1, 7)]; free(s, n + ' ribs', lines([[F.p(u * F.w, .09 * F.h), F.p(u * F.w, .88 * F.h)] for u in ribs]), NOFILL, ln(c, 22, .5)); free(s, n + ' rib light', lines([[F.p((u + .006) * F.w, .09 * F.h), F.p((u + .006) * F.w, .88 * F.h)] for u in ribs]), NOFILL, ln(W, 80, .5))
    R(n + ' stripe', .050, .640, .914, .105, grad([(0, 'a3' if c == 'a1' else W, 100), (100, 'a3' if c == 'a1' else W, 88)], 0), NOLINE, .001); R(n + ' stripe low', .050, .765, .914, .030, SOL(c, 82), NOLINE, .001)
    ic = q.get('icon', 'package'); ic and F.draw(n + ' badge', [tuple(e) for e in ICONS[ic]], F.w * .345, F.h * .155, F.w * .31, F.h * .42, SOL(c))
    R(n + ' top rail', .026, .010, .948, .056, grad([(0, W, 96), (100, PALE, 96)], 90) if c == 'a1' else SOL(W, 26), ln(c, 26, .4), .001); R(n + ' foot rail', .026, .910, .948, .078, grad([(0, PALE, 100), (100, ('a2', ('satMod', 60000), ('lumMod', 58000), ('lumOff', 32000)), 100)], 90) if c == 'a1' else SOL('050B18', 30), ln(c, 34, .4), .001)
    ro = .0085 * F.w; free(s, n + ' rivets', [e for u in [.062 + .888 * j / 12 for j in range(13)] for v in (.038, .930) for e in poly([F.p(u * F.w + ro * math.cos(t), v * F.h + ro * math.sin(t)) for t in [2 * PI_ * i / 8 for i in range(8)]])], SOL(c, 46))
    R(n + ' rear post', .012, .012, .026, .972, grad([(0, W, 90), (100, PALE, 90)], 90) if c == 'a1' else SOL(W, 30), ln(c, 34, .4), .001); free(s, n + ' hinges', many([[F.p(u * F.w, v * F.h) for u, v in ((.010, a), (.044, a), (.044, a + .050), (.010, a + .050))] for a in (.16, .46, .76)]), SOL(c, 72)); [R(f'{n} marker {j}', u, .948, .030, .026, SOL(('a3', ('lumOff', 14000))), NOLINE, .004) for j, u in enumerate((.085, .50, .885))]
    free(s, n + ' box light', path([F.p(u * F.w, v * F.h) for u, v in ((.10, .085), (.34, .085), (.20, .885), (.050, .885), (.050, .40))]), grad([(0, W, 46 if c == 'a1' else 16), (100, W, 0)], 90))
    T = Face(s, V, 'top', x, y, zb, lw, d, H_); free(s, n + ' roof ribs', lines([[T.p(u * T.w, .06 * T.h), T.p(u * T.w, .94 * T.h)] for u in (.2, .4, .6, .8)]), NOFILL, ln(c, 16, .6)); free(s, n + ' roof rib light', lines([[T.p((u + .008) * T.w, .06 * T.h), T.p((u + .008) * T.w, .94 * T.h)] for u in (.2, .4, .6, .8)]), NOFILL, ln(W, 70, .6))
    fr(G)(n + ' bulkhead', .05, .06, .90, .90, SOL('a1', 8), ln('a1', 24, .5), .02)
    # ---- the cab: the gap, the far wheel arch, the wheel, then the skin with the arch cut out of it
    free(s, n + ' gap', path([V(X1, yn - .05 * d, zr - .07 * h), S_(.10, zr - .07 * h, yn - .05 * d), S_(.10, zs + .3 * r, yn - .05 * d), V(X1, yn - .05 * d, zs + .3 * r)]), SOL(INK, 94))
    Ra = 1.17 * r; well = [V(ax + Ra * 1.05 * math.cos(t), yn - .01 * d, z + r + Ra * 1.05 * math.sin(t)) for t in [PI_ * (-.12 + 1.24 * j / 24) for j in range(25)]]; free(s, n + ' wheel well', path(well), SOL('050912')); wheel(' front', ax)
    prof = [(1.0, zs), (1.0, z + .40 * h), (.985, belt), (.835, z + .755 * h), (.800, z + .782 * h), (.745, zr)]                     # up the front, over the brow, on to the roof
    lit_ = (.46, .56, .78, 1.0, 1.08); nms = ('nose', 'belt', 'screen frame', 'brow', 'brow top')
    free(s, n + ' cab roof', path([S_(.745, zr), S_(.745, zr, yf), S_(0, zr, yf), S_(0, zr)]), grad([(0, mat(ct, 1.12), 100), (100, mat(ct, .86), 100)], 40), ln(W, 40, .4))
    for (a, b), (a2, b2), k, nm in list(zip(prof, prof[1:], lit_, nms))[::-1]: free(s, f'{n} {nm}', path([S_(a, b), S_(a2, b2), S_(a2, b2, yf), S_(a, b, yf)]), grad([(0, mat(ct, k + .10), 100), (100, mat(ct, k - .16), 100)], 30), ln(mat(ct, k), 100, .4))
    half = lambda t: (ax - c0 + t) / L; dz = z + r - zs; e = math.asin(max(-.9, min(.9, -dz / Ra))); arch = [(half(Ra * math.cos(t)), z + r + Ra * math.sin(t)) for t in [e + (PI_ - 2 * e) * j / 26 for j in range(27)]]
    skin_ = [(0, zs), (0, zr)] + prof[::-1] + arch; S3.body(n + ' cab body', ct, [[(c0 + a * L, e, b) for a, b in skin_] for e in (yf, yn)]); S3.slab3(n + ' chassis body', '0A1220', [(x + .02 * w, y + .12 * d), (x + .98 * w, y + .12 * d), (x + .98 * w, y + .80 * d), (x + .02 * w, y + .80 * d)], [], z + r * .72, z + r * 2.2); free(s, n + ' cab flank', path([S_(a, b) for a, b in skin_]), grad([(0, mat(ct, 1.08), 100), (45, mat(ct, .84), 100), (100, mat(ct, .56), 100)], 82), ln(W, 44, .5))
    free(s, n + ' arch lip', path([S_(a, b) for a, b in arch], False), NOFILL, ln(W, 62, 1.0)); free(s, n + ' sill light', lines([[S_(.02, zs + .10 * r), S_(arch[-1][0] - .01, zs + .10 * r)], [S_(arch[0][0] + .01, zs + .10 * r), S_(.985, zs + .10 * r)]]), NOFILL, ln(W, 40, .6))
    free(s, n + ' cab depth', path([S_(a, b) for a, b in [(0, zs), (0, belt - .03 * h), (.99, belt - .03 * h), (1, zs)] + arch]), grad([(0, side(ct), 0), (100, side(ct), 34)], 90))
    # the side: step, glass, door, handle
    sp = [S_(a, b) for a, b in ((-.13, z + 1.02 * r), (half(-1.20 * r), z + 1.02 * r), (half(-1.20 * r), z + .60 * r), (-.13, z + .60 * r))]; free(s, n + ' step', path(sp), SOL(INK), ln(W, 34, .4)); free(s, n + ' step treads', lines([[S_(-.11, z + b * r), S_(half(-1.24 * r), z + b * r)] for b in (.96, .74)]), NOFILL, ln(W, 84, 1.1))
    w0, w1 = belt + .012 * h, z + .742 * h; sl = lambda b: .985 - (b - belt) / (.27 * h) * .150
    glass_ = [(.150, w0), (.150, w1), (sl(w1) - .075, w1), (sl(w0) - .075, w0)]; free(s, n + ' side glass', path([S_(a, b) for a, b in glass_]), grad([(0, GH, 100), (52, ('a1', ('lumOff', 12000)), 100), (100, GL, 100)], 68), ln(INK, 90, 1.3)); free(s, n + ' side glass edge', path([S_(a, b) for a, b in glass_]), NOFILL, ln(W, 70, .45))
    free(s, n + ' window light', path([S_(a, b) for a, b in ((.30, w1 - .006 * h), (.47, w1 - .006 * h), (.33, w0 + .006 * h), (.165, w0 + .006 * h))]), grad([(0, W, 44), (100, W, 6)], 90)); free(s, n + ' quarter post', path([S_(.700, w0), S_(.700, w1)], False), NOFILL, ln(INK, 90, 1.5))
    door = [(.105, zs + .55 * r), (.105, z + .765 * h), (sl(w1) - .030, z + .765 * h), (sl(w0) - .032, belt), (.945, z + .40 * h), (.945, z + r + .55 * r)]; free(s, n + ' door gap', path([S_(a, b) for a, b in door], False), NOFILL, ln('050B18', 58, .8)); free(s, n + ' door light', path([S_(a + .010, b - .004 * h) for a, b in door], False), NOFILL, ln(W, 30, .5))
    free(s, n + ' waist', path([S_(.02, belt - .030 * h), S_(.985, belt - .030 * h)], False), NOFILL, ln(W, 34, .6)); hz = belt - .075 * h; free(s, n + ' grip well', path([S_(a, b) for a, b in ((.150, hz + .018 * h), (.300, hz + .018 * h), (.300, hz - .020 * h), (.150, hz - .020 * h))]), SOL('050B18', 52)); free(s, n + ' grip', path([S_(.160, hz + .006 * h), S_(.290, hz + .006 * h)], False), NOFILL, ln(W, 96, 1.5))
    free(s, n + ' indicator', path([S_(a, b) for a, b in ((.955, z + .385 * h), (1.0, z + .385 * h), (1.0, z + .335 * h), (.955, z + .335 * h))]), SOL(('a3', ('lumOff', 10000))), ln(W, 60, .4))
    # the front: windscreen, name bar, grille, lamps, bumper
    a0, b0, a1_, b1 = prof[2][0], prof[2][1], prof[3][0], prof[3][1]; ws = lambda u, v: V(c0 + (a1_ + (a0 - a1_) * v) * L, yn - u * (yn - yf), b1 + (b0 - b1) * v); fq = lambda u, v: V(c1, yn - u * (yn - yf), z + .40 * h + (zs - z - .40 * h) * v); quad = lambda f, u, v, a, b: [f(u, v), f(u + a, v), f(u + a, v + b), f(u, v + b)]
    pane_ = [ws(.075, .05), ws(.925, .05), ws(.955, .93), ws(.045, .93)]; free(s, n + ' windscreen', path(pane_), grad([(0, GH, 100), (48, ('a1', ('lumOff', 14000)), 100), (100, GL, 100)], 66), ln(INK, 92, 1.4)); free(s, n + ' windscreen edge', path(pane_), NOFILL, ln(W, 76, .45)); free(s, n + ' visor', path([ws(.078, .06), ws(.922, .06), ws(.927, .19), ws(.073, .19)]), SOL('050B18', 40))
    free(s, n + ' screen light', path([ws(.56, .08), ws(.80, .08), ws(.62, .91), ws(.36, .91)]), grad([(0, W, 40), (100, W, 5)], 90)); free(s, n + ' wipers', lines([[ws(.16, .93), ws(.42, .62)], [ws(.52, .93), ws(.78, .62)]]), NOFILL, ln(INK, 92, 1.0))
    free(s, n + ' name bar', path(quad(fq, .30, .03, .40, .11)), SOL(W, 88)); free(s, n + ' grille', path(quad(fq, .245, .21, .51, .30)), SOL('050B18', 86), ln(W, 60, .6)); free(s, n + ' grille slats', lines([[fq(.265, v), fq(.735, v)] for v in (.285, .36, .435)]), NOFILL, ln(W, 58, .8))
    for j, u in enumerate((.035, .775)): free(s, f'{n} lamp house {j}', path(quad(fq, u, .22, .19, .27)), SOL('050B18', 80), ln(W, 80, .6)); free(s, f'{n} headlamp {j}', path(quad(fq, u + .022, .255, .146, .20)), grad([(0, W, 100), (100, 'FFF1D2', 100)], 70)); free(s, f'{n} lamp lens {j}', path([fq(u + .095, .255), fq(u + .095, .455)], False), NOFILL, ln('a2', 60, .5))
    Bp = [V(c1 + .012 * w, b, e) for b, e in ((yn + .004 * d, z + 1.42 * r), (yf, z + 1.42 * r), (yf, zs - .06 * r), (yn + .004 * d, zs - .06 * r))]; Bt = [V(c1, yn + .004 * d, z + 1.42 * r), V(c1, yf, z + 1.42 * r), Bp[1], Bp[0]]
    free(s, n + ' bumper end', path([V(c1 - .055 * L, yn + .004 * d, z + 1.42 * r), Bp[0], Bp[3], V(c1 - .055 * L, yn + .004 * d, zs - .06 * r)]), grad([(0, PALE, 100), (100, ('a2', ('satMod', 60000), ('lumMod', 62000), ('lumOff', 24000)), 100)], 90)); free(s, n + ' bumper', path(Bp), grad([(0, ('a2', ('satMod', 60000), ('lumMod', 40000), ('lumOff', 54000)), 100), (100, ('a2', ('satMod', 60000), ('lumMod', 74000), ('lumOff', 12000)), 100)], 90), ln('a1', 50, .4)); free(s, n + ' bumper top', path(Bt), SOL(W), ln('a1', 24, .3))
    bq = lambda u, v: V(c1 + .012 * w, yn - u * (yn - yf), z + 1.42 * r + (zs - .06 * r - z - 1.42 * r) * v); [free(s, f'{n} fog lamp {j}', path(quad(bq, u, .32, .10, .36)), SOL('FFF1D2'), ln(INK, 80, .7)) for j, u in enumerate((.09, .81))]; free(s, n + ' number plate', path(quad(bq, .36, .24, .28, .50)), SOL(W), ln(INK, 60, .5))
    # the deflector closes the step between cab and box
    zt = z + .965 * h; dy = .07 * d; D = [(.70, zr), (.52, zr + (zt - zr) * .52), (.27, zr + (zt - zr) * .88), (.02, zt)]; free(s, n + ' deflector shade', path([S_(.74, zr, yn - dy * .4), S_(.0, zr, yn - dy * .4), S_(.0, zr, yf + dy * .4), S_(.74, zr, yf + dy * .4)]), SOL('050B18', 26))
    for j, ((a, b), (a2, b2)) in enumerate(zip(D, D[1:])): free(s, f'{n} deflector {j}', path([S_(a, b, yn - dy), S_(a2, b2, yn - dy), S_(a2, b2, yf + dy), S_(a, b, yf + dy)]), SOL(mat(ct, (.84, .98, 1.10)[j])), ln(mat(ct, (.84, .98, 1.10)[j]), 100, .5))
    free(s, n + ' deflector flank', path([S_(a, b, yn - dy) for a, b in [(.0, zr)] + D]), grad([(0, mat(ct, .98), 100), (100, mat(ct, .62), 100)], 80), ln(W, 40, .5)); free(s, n + ' deflector edge', path([S_(a, b, yn - dy) for a, b in D], False), NOFILL, ln(W, 84, .9)); free(s, n + ' brow light', path([S_(a, b) for a, b in prof[2:]], False), NOFILL, ln(W, 80, .9)); free(s, n + ' front edge', path([S_(.998, zs + .75 * r), S_(1.0, z + .40 * h), S_(.985, belt)], False), NOFILL, ln(W, 66, .8))
    # mirrors, on arms, both sides
    for j, (yy, o) in enumerate(((yn, 1), (yf, -1))):
        P = [V(c0 + .93 * L, yy + o * u * d, b) for u, b in ((.045, z + .735 * h), (.130, z + .735 * h), (.130, z + .555 * h), (.045, z + .555 * h))]; B = [V(c0 + .87 * L, yy + o * u * d, b) for u, b in ((.045, z + .735 * h), (.130, z + .735 * h), (.130, z + .555 * h), (.045, z + .555 * h))]
        free(s, f'{n} mirror arm {j}', lines([[V(c0 + .90 * L, yy, b), V(c0 + .90 * L, yy + o * .09 * d, b)] for b in (z + .715 * h, z + .580 * h)]), NOFILL, ln(INK, 100, 1.3)); free(s, f'{n} mirror body {j}', path(hull(P + B)), SOL(INK), ln(W, 40, .4)); free(s, f'{n} mirror {j}', path(P), grad([(0, mat(ct, 1.1), 100), (100, mat(ct, .6), 100)], 80), ln(W, 56, .5))
    return i
def cloud(s, n, V, q, x, y, z, w, d, h, tone):
    """A cloud of glass, standing: a front face with its thickness going back."""
    O = outline(dict(draw='cloud')); t = d * .30; Y = y + (d + t) / 2; R = flat(into(O, x, 0, w, h, False), 16)[0]; f = [V(a, Y, z + h - b) for a, b in R]; b_ = [V(a, Y - t, z + h - b) for a, b in R]; q_ = tone in ('clear', 'quiet'); m = len(f)
    S3.body(n, tone, [[(a, e, z + h - b) for a, b in R] for e in (Y - t, Y)])
    for j in range(m): free(s, f'{n} edge {j}', poly([f[j], f[(j + 1) % m], b_[(j + 1) % m], b_[j]]), *(lambda k: (SOL(mat(tone, k)), ln(mat(tone, k), 100, .5)))(.36 + .74 * max(0, min(1, .5 + .5 * math.sin(math.atan2(R[(j + 1) % m][1] - R[j][1], R[(j + 1) % m][0] - R[j][0]) * 1.0 + 0) * -1)))) if (f[(j + 1) % m][0] - f[j][0]) * (b_[j][1] - f[j][1]) - (f[(j + 1) % m][1] - f[j][1]) * (b_[j][0] - f[j][0]) < 0 else None
    free(s, n, poly(f), grad([(0, W, 100), (55, mat(tone, .94), 100), (100, mat(tone, .62), 100)], 74), ln('a2' if q_ else W, 60, .6)); i = s.id; F = inset(f, .030 * V.k * 2); free(s, n + ' depth', poly(f), grad([(0, side(tone), 0), (50, side(tone), 0), (100, side(tone), 46)], 90)); free(s, n + ' inner rim', poly(f) + poly(F[::-1]), grad([(0, W, 96), (50, W, 46), (100, W, 86)], 70)); free(s, n + ' light', poly(F), radial([(0, W, 80 if q_ else 34), (55, W, 0), (100, W, 0)], 30, 10))
    if q.get('icon'): P_ = move(into([tuple(g) for g in ICONS[q['icon']]], x + w * .33, h * .34, w * .34, h * .44), lambda a, b: V(a, Y, z + h - b)); free(s, n + ' icon', P_, SOL('a1' if q_ else W))
    return i
FINE = re.compile(r'bead|bolt|speaker|port \d|code|sub|grid|mullion|fan ring|lens|clock|battery|chip line|wave|rivets|spoke|slip line|blade light|bay slot|vent|groove light|track|column \d$|flap|list \d|key line|row sub|rule|f[12]$|address|handle|sign word|key \d|lamp glow|glow'); PLAIN = re.compile(r'blade \d\.|bay \d|reed|louvre|bar \d|table|line \d|sum|goods|side|menu|row|ring|heading|action|card|up|seam|hand|unit|mast|sky|sill|shade|fold|sign|seal|tape edge|groove|fan|plate$|lock|tick|gleam|glass light|notch|island|home')
def thin_out(s, g, n, size):
    """Detail that would close up into grey is left out when a thing is drawn small, and lines get lighter with it. size is its width on the page in inches."""
    if size >= 1.5: return
    k = max(.5, size / 1.7); P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'; A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
    for e in list(g.iter(P + 'sp')):
        t = e.find('.//' + P + 'cNvPr').get('name'); t = t[len(n):] if t.startswith(n) else t
        if size < .9 and FINE.search(t) or size < .5 and PLAIN.search(t): e.getparent().remove(e); continue
        l = e.find(f'{P}spPr/{A}ln'); l is not None and l.get('w') and l.set('w', str(max(3800, round(int(l.get('w')) * k))))
THINGS = dict(box=box, plate=plate, tray=tray, cylinder=cylinder, tube=tube, coin=coin, server=server, database=database, parcel=parcel, building=building, laptop=laptop, phone=phone, papers=papers, outline=outline_, cone=cone, sphere=sphere, pyramid=pyramid, steps=steps, ramp=ramp, terminal=terminal, bankcard=bankcard, shop=shop, bank=bank, truck=truck, cloud=cloud)
ROUND = ('cylinder', 'tube', 'coin', 'database', 'cone', 'sphere', 'ring')
