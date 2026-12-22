"""Turned parts: whatever a lathe can make, lying along any of the three directions, with bolts, nuts, holes, spokes and blades round its axis.

{"solid": "turned", "axis": "x", "profile": [[0, 1.4], [0.2, 1.4], [0.2, 1.0], [1, 1.0]], "bore": 0.6, "around": [{"kind": "bolts", "n": 8, "at": 1.2, "r": 0.08}]}
profile holds [place along the axis, radius], from the far end to the end that faces the reader. Every surface is a native shape with the
light that a round piece of metal catches, and the closed body goes to STL, OBJ and GLB.
"""
import math
import space3d as S3
from kit import *
from forms import free, poly, lit, SOLIDS
from solids import cut, hull, mat, area
PI = math.pi; W = 'FFFFFF'
CAM = (.5774, .5774, .5774)
METAL = lambda n: (lambda d: .12 + .62 * max(0, d) + .42 * max(0, d) ** 14)(sum(a * b for a, b in zip(n, (.30, .56, .77))))          # broad light, and a narrow streak where the lamp is mirrored


class Lathe:
    """Places a point by its distance along the axis, its radius and its angle."""
    def __init__(o, V, axis, x, y, z, w, d, h, units):
        i = 'xyz'.index(axis); o.V, o.i = V, i; size = (w, d, h); lo = (x, y, z); L, R = units; o.k = min(size[i] / max(L, 1e-9), min(size[j] for j in range(3) if j != i) / 2 / max(R, 1e-9)); o.c = [lo[j] + size[j] / 2 for j in range(3)]; o.c[i] = lo[i]; o.u = [(0, 1, 0), (1, 0, 0), (1, 0, 0)][i]; o.v = [(0, 0, 1), (0, 0, 1), (0, 1, 0)][i]
        a, b = o.flat(0, 0, 0), o.flat(1, 0, 0); q = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; o.d = ((b[0] - a[0]) / q, (b[1] - a[1]) / q); o.e = (-o.d[1], o.d[0]) if -o.d[1] * -.5 + o.d[0] * -.86 > 0 else (o.d[1], -o.d[0])      # across the axis, towards the light
    def space(o, p, r, t): c, s = r * math.cos(t) * o.k, r * math.sin(t) * o.k; q = [o.c[j] + c * o.u[j] + s * o.v[j] for j in range(3)]; q[o.i] += p * o.k; return tuple(q)
    def flat(o, p, r, t): q = o.V(*o.space(p, r, t)); return (q[0], q[1])
    def ring(o, p, r, n=60): return [o.flat(p, r, 2 * PI * i / n) for i in range(n)]
    def out(o, t): c, s = math.cos(t), math.sin(t); return tuple(c * o.u[j] + s * o.v[j] for j in range(3))
    def ahead(o): return tuple(float(j == o.i) for j in range(3))


def across(o, P, p, r, tone, dim=1.0, inside=False, al=100):
    """The light over a round wall, laid exactly over the band that the wall takes in its frame."""
    xs, ys = zip(*P); w, h = max(xs) - min(xs), max(ys) - min(ys); cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2; a = (-o.e[0], -o.e[1]); L = abs(w * a[0]) + abs(h * a[1]) or 1; S = []
    for i in range(48):
        t = 2 * PI * i / 48; n = o.out(t); f = sum(u * v for u, v in zip(n, CAM)) * (-1 if inside else 1)
        if f < -.03: continue
        q = o.flat(p, r, t); pos = 50 + 100 * ((q[0] - cx) * a[0] + (q[1] - cy) * a[1]) / L; m = tuple(-v for v in n) if inside else n; S.append((max(0, min(100, pos)), (METAL(m) * (.62 if inside else 1) + .10 * (1 - max(0, f)) ** 3) * dim))
    S.sort(); keep = [S[0]]
    for q in S[1:]:
        if q[0] - keep[-1][0] > 2.2: keep.append(q)
    keep = keep[:: max(1, len(keep) // 13)]; return grad([(q, mat(tone, k), al) for q, k in keep], math.degrees(math.atan2(a[1], a[0])) % 360)
def brushed(o, tone, dim=1.0): return grad([(p, mat(tone, k * dim), 100) for p, k in ((0, .86), (26, .70), (48, .92), (70, .60), (100, .44))], 62)
def fan(s, n, o, p, r0, r1, big):
    """The two bright and two dark sectors that a turned face shows."""
    if big < .55: return
    for t, w, c, a in ((PI * .30, .46, W, 9), (PI * 1.30, .42, W, 7), (PI * .80, .50, 'a2', 3.2), (PI * 1.80, .48, 'a2', 3.6)):
        for k in (1, .80, .60, .40, .20): g = [t + w * k * (2 * i / 10 - 1) for i in range(11)]; free(s, n + ' light', poly([o.flat(p, r1, q) for q in g] + [o.flat(p, r0, q) for q in g[::-1]]), solid(c, a))
def hexa(s, n, o, p0, p1, at, t, r, tone, tris, cap=True):
    """A hexagon bar beside the axis: the head of a bolt, or a nut."""
    cu, cv = at * math.cos(t), at * math.sin(t); pt = lambda p, g: (p, math.hypot(cu + r * math.cos(g), cv + r * math.sin(g)), math.atan2(cv + r * math.sin(g), cu + r * math.cos(g))); A = [PI / 6 + PI / 3 * i for i in range(6)]
    for i in range(6):
        g = A[i] + PI / 6; m = o.out(g)
        if sum(a * b for a, b in zip(m, CAM)) > .02: free(s, f'{n} side {i + 1}', poly([o.flat(*pt(p, q)) for p, q in ((p0, A[i]), (p1, A[i]), (p1, A[(i + 1) % 6]), (p0, A[(i + 1) % 6]))]), solid(mat(tone, METAL(m) * .95)), line_(mat(tone, METAL(m) * .95), 100, .4))
    if cap: free(s, n + ' face', poly([o.flat(*pt(p1, g)) for g in A]), brushed(o, tone), line_(W, 40, .5)); free(s, n + ' chamfer', poly([o.flat(*pt(p1, 2 * PI * i / 24)[:1], *(lambda g: (math.hypot(cu + r * .78 * math.cos(g), cv + r * .78 * math.sin(g)), math.atan2(cv + r * .78 * math.sin(g), cu + r * .78 * math.cos(g))))(2 * PI * i / 24)) for i in range(24)]), NOFILL, line_(W, 34, .5))
    B, C = [o.space(*pt(p0, g)) for g in A], [o.space(*pt(p1, g)) for g in A]; tris += [(B[0], B[i + 1], B[i]) for i in range(1, 5)] + [(C[0], C[i], C[i + 1]) for i in range(1, 5)] + [q for i in range(6) for j in [(i + 1) % 6] for q in ((B[i], B[j], C[j]), (B[i], C[j], C[i]))]
def rod(s, n, o, p0, p1, at, t, r, tone, tris, cap=True, thread=False):
    cu, cv = at * math.cos(t), at * math.sin(t); pt = lambda p, g, q=r: (p, math.hypot(cu + q * math.cos(g), cv + q * math.sin(g)), math.atan2(cv + q * math.sin(g), cu + q * math.cos(g))); N = 20; G = [2 * PI * i / N for i in range(N)]; A, B = [o.flat(*pt(p0, g)) for g in G], [o.flat(*pt(p1, g)) for g in G]; H = hull(A + B)
    class Q: pass
    z = Q(); z.e, z.out = o.e, o.out; z.flat = lambda p, r_, g: o.flat(*pt(p, g)); free(s, n + ' shank', poly(H), across(z, H, p1, r, tone))
    if thread:
        for i in range(1, 6): q = p0 + (p1 - p0) * (.40 + .60 * i / 6); free(s, f'{n} thread light {i}', poly([o.flat(*pt(q, g)) for g in [PI * (-.25 + i_ / 10) for i_ in range(11)]], False), NOFILL, line_('05080F', 42, .5))
    cap and free(s, n + ' end', poly(B), brushed(o, tone), line_(W, 36, .4)); X, Y = [o.space(*pt(p0, g)) for g in G], [o.space(*pt(p1, g)) for g in G]; tris += [(X[0], X[i + 1], X[i]) for i in range(1, N - 1)] + [(Y[0], Y[i], Y[i + 1]) for i in range(1, N - 1)] + [q for i in range(N) for j in [(i + 1) % N] for q in ((X[i], X[j], Y[j]), (X[i], Y[j], Y[i]))]
def near(t, o): return sum(a * b for a, b in zip(o.out(t), CAM))


def turned(s, n, V, q, x, y, z, w, d, h, tone):
    P = [(float(a), max(0, float(b))) for a, b in q['profile']]; p0 = P[0][0]; P = [(a - p0, b) for a, b in P]; bore = float(q.get('bore', 0)); Lh = P[-1][0]; out = q.get('around', []); out = [out] if isinstance(out, dict) else out
    reach = max([b for _, b in P] + [float(e.get('to', e.get('at', 0) + e.get('r', 0) * (1.9 if e['kind'] == 'bolts' else 1))) for e in out]); lead = max([0] + [-float(e.get('from', 0)) for e in out if e['kind'] == 'bolts']); long = max([Lh] + [float(e.get('from', 0)) + float(e.get('long', 0)) for e in out]) + float(q.get('nose', 0)); o = Lathe(V, q.get('axis', 'x'), x, y, z, w, d, h, (long + lead, reach)); o.c[o.i] += lead * o.k; big = 2 * reach * o.k * V.k; tris = []; rim = line_(W, 46, .6)
    F, B = o.ring(Lh, bore) if bore else [], o.ring(0, bore) if bore else []; see = cut(F, B) if bore else []; hole = lambda H: poly(H) + (poly(c) if (c := cut(see, H)) and len(c) > 2 else [])
    def extras(front):
        for e in out:
            k = e['kind']; m = int(e.get('n', 6)); r = float(e.get('r', .08)); at = float(e.get('at', 1)); tn = e.get('tone', tone); a0 = float(e.get('from', Lh if k in ('nuts', 'holes', 'studs') else 0)); T = sorted((2 * PI * (i + float(e.get('turn', .3))) / m for i in range(m)), key=lambda t: near(t, o)); own = []
            if k == 'bolts' and not front:                    # heads behind the part, shanks towards it
                for i, t in enumerate(T, 1): hd = r * 1.5; hexa(s, f'{n} bolt {i} head', o, a0, a0 + hd, at, t, r * 1.9, tn, own); rod(s, f'{n} bolt {i}', o, a0 + hd, a0 + hd + float(e.get('long', .5)), at, t, r, tn, own, True, True)
            if k == 'nuts' and front: [hexa(s, f'{n} nut {i}', o, a0, a0 + r * 1.2, at, t, r * 1.5, tn, own) for i, t in enumerate(T, 1)]
            if k == 'studs' and front: [rod(s, f'{n} stud {i}', o, a0, a0 + float(e.get('long', .3)), at, t, r, tn, own, True, True) for i, t in enumerate(T, 1)]
            if k == 'holes' and front:
                for i, t in enumerate(T, 1): cu, cv = at * math.cos(t), at * math.sin(t); C = [o.flat(a0, math.hypot(cu + r * math.cos(g), cv + r * math.sin(g)), math.atan2(cv + r * math.sin(g), cu + r * math.cos(g))) for g in [2 * PI * j / 20 for j in range(20)]]; free(s, f'{n} hole {i}', poly(C), grad([(0, mat(tn, .04), 100), (100, mat(tn, .42), 100)], 60), line_(W, 40, .5))
            if k == 'spokes' and front is None:
                b = float(e.get('to', 1)); a = float(e.get('at', .2)); th = float(e.get('thick', .1))
                for i, t in enumerate(T, 1):
                    t0 = r / a if a else 0; t1 = r / b; f = o.ahead(); C = [(a, t - t0), (b, t - t1), (b, t + t1), (a, t + t0)]; sd = 1 if near(t + PI / 2, o) > 0 else -1; j = (2, 3) if sd > 0 else (0, 1); free(s, f'{n} spoke {i} side', poly([o.flat(a0, *C[j[0]]), o.flat(a0 + th, *C[j[0]]), o.flat(a0 + th, *C[j[1]]), o.flat(a0, *C[j[1]])]), solid(mat(tn, METAL(o.out(t + sd * PI / 2)) * .8))); free(s, f'{n} spoke {i}', poly([o.flat(a0 + th, *c) for c in C]), brushed(o, tn), line_(W, 40, .5))
                    X, Y = [o.space(a0, *c) for c in C], [o.space(a0 + th, *c) for c in C]; own += [(X[0], X[2], X[1]), (X[0], X[3], X[2]), (Y[0], Y[1], Y[2]), (Y[0], Y[2], Y[3])] + [g for u in range(4) for v in [(u + 1) % 4] for g in ((X[u], X[v], Y[v]), (X[u], Y[v], Y[u]))]
            if k == 'hub' and front is None:
                b0, b1 = float(e.get('from', 0)), float(e.get('from', 0)) + float(e.get('long', .12)); K = hull(o.ring(b0, at, 40) + o.ring(b1, at, 40)); free(s, f'{n} hub wall', poly(K), across(o, K, b1, at, tn)); free(s, f'{n} hub face', poly(o.ring(b1, at)), brushed(o, tn), rim); fan(s, f'{n} hub face', o, b1, .01, at, max(big * .3, .56)); r > .001 and free(s, f'{n} hub bore', poly(o.ring(b1, r)), grad([(0, mat(tn, .04), 100), (100, mat(tn, .42), 100)], 60), line_(W, 40, .5)); G = [2 * PI * j / 40 for j in range(40)]; X, Y = [o.space(b0, at, g) for g in G], [o.space(b1, at, g) for g in G]; own += [(X[0], X[i + 1], X[i]) for i in range(1, 39)] + [(Y[0], Y[i], Y[i + 1]) for i in range(1, 39)] + [g for i in range(40) for j in [(i + 1) % 40] for g in ((X[i], X[j], Y[j]), (X[i], Y[j], Y[i]))]
            own and S3.raw(f'{n} {k}', tn, S3.outward(own))
    def blades(e, front):
        k = int(e.get('n', 7)); a = float(e.get('at', .3)); b = float(e.get('to', 1)); mid = float(e.get('from', Lh / 2)); ch = float(e.get('wide', .5)); tn = e.get('tone', tone); tw0, tw1 = math.radians(e.get('root', 30)), math.radians(e.get('tip', 66)); N = 20; own = []
        T = sorted((2 * PI * (i + float(e.get('turn', .1))) / k for i in range(k)), key=lambda t: near(t, o))
        for i, t in enumerate(T, 1):
            if (near(t, o) > -.05) != front: continue
            E = []
            for sg in (-1, 1):
                L = []
                for j in range(N + 1): u = j / N; r = a + (b - a) * u; g = tw0 + (tw1 - tw0) * u; c = ch * (.62 + .50 * u) / 2 * (1 if u < .70 else math.sqrt(max(.10, 1 - ((u - .70) / .315) ** 2))); L.append((mid + sg * c * math.cos(g), r, t + sg * c * math.sin(g) / r + .16 * u * u))
                E.append(L)
            O_ = [o.flat(*c) for c in E[0]] + [o.flat(*c) for c in E[1][::-1]]; m0, m1 = o.space(*E[0][N // 2]), o.space(*E[1][N // 2]); r0, r1 = (o.space(mid, a, t), o.space(mid, b, t)); u_ = [m1[i_] - m0[i_] for i_ in range(3)]; v_ = [r1[i_] - r0[i_] for i_ in range(3)]; nn = [u_[1] * v_[2] - u_[2] * v_[1], u_[2] * v_[0] - u_[0] * v_[2], u_[0] * v_[1] - u_[1] * v_[0]]; f = 1 if sum(p * c for p, c in zip(nn, CAM)) > 0 else -1; k_ = lit([f * c for c in nn]); a_, b_ = O_[N // 2], O_[-1 - N // 2]; ang = math.degrees(math.atan2(b_[1] - a_[1], b_[0] - a_[0])) % 360
            free(s, f'{n} blade {i} edge', poly([(px, py + .030 * min(1, big / 3)) for px, py in O_]), solid(mat(tn, .10))); free(s, f'{n} blade {i}', poly(O_), grad([(0, mat(tn, k_ * .52 + .06), 100), (30, mat(tn, k_ * .80 + .10), 100), (56, mat(tn, k_ * 1.06 + .22), 100), (78, mat(tn, k_ * .86 + .10), 100), (100, mat(tn, k_ * .60), 100)], ang), line_(W, 52, .7), shadow('05080F', 46, .08, .03)); r_ = [o.flat(*c) for c in E[0]][:7]; rr = [o.flat(*c) for c in E[1]][:7]; free(s, f'{n} blade {i} root shade', poly(r_ + rr[::-1]), grad([(0, '05080F', 40), (100, '05080F', 0)], math.degrees(math.atan2(r_[-1][1] - r_[0][1], r_[-1][0] - r_[0][0])) % 360))
        if front:
            for t in T:
                X = []
                for sg in (-1, 1):
                    for th in (-.012, .012): X.append([(lambda u, r, g, c: o.space(mid + sg * c * math.cos(g) + th * math.sin(g), r, t + (sg * c * math.sin(g) - th * math.cos(g)) / r + .16 * u * u))(j / N, a + (b - a) * j / N, tw0 + (tw1 - tw0) * j / N, ch * (.62 + .50 * j / N) / 2) for j in range(N + 1)])
                R = [X[0], X[2], X[3], X[1]]
                for j in range(N): own += [g for i_ in range(4) for v in [(i_ + 1) % 4] for g in ((R[i_][j], R[v][j], R[v][j + 1]), (R[i_][j], R[v][j + 1], R[i_][j + 1]))]
                own += [(R[0][0], R[2][0], R[1][0]), (R[0][0], R[3][0], R[2][0]), (R[0][N], R[1][N], R[2][N]), (R[0][N], R[2][N], R[3][N])]
            S3.raw(f'{n} blades', tn, S3.outward(own))
    H = hull([p for a, b in P for p in o.ring(a, b, 40)]); q.get('shadow', True) is not None and P[-1][1] > .01 and not (bore > .6 * max(r for _, r in P) and len(see) > 2) and o.i == 0 and free(s, n + ' far shadow', poly([(cx_ + (u - cx_) * .94, cy_ + (v - cy_) * .94 + .07 * big ** .5) for cx_, cy_ in [(sum(p[0] for p in H) / len(H), sum(p[1] for p in H) / len(H))] for u, v in H]), solid(s.T['shadow'], 34), NOLINE, f'<a:softEdge rad="{E(min(.30, .09 * big))}"/>')
    extras(False); [blades(e, False) for e in out if e['kind'] == 'blades']
    if bore:                                                # the inner wall, seen through the opening
        I = o.ring(Lh, bore); free(s, n + ' inner wall', poly(I) + (poly(see) if len(see) > 2 else []), across(o, I, Lh, bore, tone, .9, True))
    seg = [(P[i], P[i + 1]) for i in range(len(P) - 1)]; count = 0
    for i, ((a, ra), (b, rb)) in enumerate(seg):
        if max(ra, rb) < .01 and len(P) == 2: continue
        if b - a > 1e-6:                                    # a wall
            A, C = o.ring(a, ra), o.ring(b, rb); K = hull(A + C); after = max([r for p, r in P[i + 2:i + 4]] or [0]); before = max([r for p, r in P[max(0, i - 1):i + 1]] or [0]); deep = after > rb * 1.06 and (b - a) < .5 * rb; count += 1; g = across(o, K, b, rb if rb > 1e-6 else ra, tone, .46 if deep else 1); free(s, f'{n} wall {count}', hole(K) if bore else poly(K), g)
            if not deep and big > .8: E_ = [o.flat(b, rb, t) for t in [PI * v / 24 for v in range(-6 if o.i != 2 else -6, 19)]]; free(s, f'{n} cut edge {count}', poly(E_, False), NOFILL, line_(W, 62, .8))
        nxt = P[i + 2][1] if i + 2 < len(P) and abs(P[i + 2][0] - b) < 1e-6 else None; inner = bore if i + 2 >= len(P) else nxt
        if b - a > 1e-6 and inner is not None and inner < rb - 1e-6: free(s, f'{n} face {count}', poly(o.ring(b, rb)) + (poly(o.ring(b, inner)) if inner > 1e-6 else []), brushed(o, tone), rim); fan(s, f'{n} face {count}', o, b, max(inner, .02), rb * .985, big)
        if i == 0 and False: pass
    extras(None); extras(True); [blades(e, True) for e in out if e['kind'] == 'blades']
    if q.get('nose'):                                       # a rounded cap over the front
        r = P[-1][1]; m = float(q['nose']); N = 7; M = [(Lh + m * math.sin(PI / 2 * j / N), r * math.cos(PI / 2 * j / N)) for j in range(N + 1)]
        for j in range(N): K = hull(o.ring(*M[j]) + o.ring(*M[j + 1])); free(s, f'{n} nose {j + 1}', poly(K), across(o, K, *M[j], tone, 1 + .10 * j / N))
        P = P + M[1:]
    if S3.ON[0] is not None and P[-1][1] > .01 or len(P) > 2 and S3.ON[0] is not None:
        NN = 48; R = [p for p in P if p[1] > 1e-6]; R = ([(R[0][0], bore)] if bore else [(R[0][0], 0)]) + R + ([(R[-1][0], bore)] if bore else [(R[-1][0], 0)]); ang = [2 * PI * i / NN for i in range(NN)]; pt = lambda p, r, i: o.space(p, r, ang[i % NN]); C = list(zip(R, R[1:] + (R[:1] if bore else [])))
        for (a, ra), (b, rb) in C:
            if abs(a - b) < 1e-9 and abs(ra - rb) < 1e-9: continue
            for i in range(NN): A, B_, C_, D_ = pt(a, ra, i), pt(a, ra, i + 1), pt(b, rb, i + 1), pt(b, rb, i); ra > 1e-9 and tris.append((A, B_, C_)); rb > 1e-9 and tris.append((A, C_, D_))
        S3.raw(n, tone, S3.outward(tris))
    return s.id
SOLIDS['turned'] = turned
def room(q, a, b):
    """The box a turned part fills. Its "at" is the middle of its far end; without "size" one unit of the profile is one unit of the scene."""
    P = q['profile']; out = q.get('around', []); out = [out] if isinstance(out, dict) else out; L = P[-1][0] - P[0][0]; R = max([p[1] for p in P] + [float(e.get('to', e.get('at', 0) + e.get('r', 0) * (1.9 if e['kind'] == 'bolts' else 1))) for e in out]); lead = max([0] + [-float(e.get('from', 0)) for e in out if e['kind'] == 'bolts']); long = max([L] + [float(e.get('from', 0)) + float(e.get('long', 0)) for e in out]) + float(q.get('nose', 0)); i = 'xyz'.index(q.get('axis', 'x')); e = [2 * R] * 3; e[i] = long + lead
    if 'size' in q: k = min(v / u for v, u in zip(b, e)); e = [v * k for v in e]; R *= k; lead *= k
    return [a[j] - (lead if j == i else R) for j in range(3)], e
