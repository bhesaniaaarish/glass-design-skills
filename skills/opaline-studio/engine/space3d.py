"""The things of a scene as real 3D: STL to print, OBJ for modelling tools, GLB for viewers, phones and PowerPoint's own 3D models.

While the slides are drawn, every solid also leaves its body here, and every painted face its place in space. STL holds the closed bodies.
OBJ and GLB hold the bodies and the coloured faces, so screens, windows and labels are there too. One unit of a scene is 20 mm.
"""
import json, math, os, re, struct
ON = [None]                                                 # the list being filled, or None
WANT = [False]; SCENES = []
def begin(name):
    if WANT[0]: ON[0] = []; SCENES.append((name, ON[0]))
def end(): ON[0] = None
MM = 20


class P3(tuple):
    """A point on paper that remembers where it is in space."""
class Runs(list):
    """An outline on paper that remembers its runs in space."""
    runs = None
    def __add__(s, o): r = Runs(list.__add__(s, o)); r.runs = s.runs + o.runs if s.runs and getattr(o, 'runs', None) else None; return r
def body(name, tone, rings):
    """A closed body between rings of points, from the bottom ring to the top one. A ring of one point closes to a tip."""
    ON[0] is not None and ON[0].append(('body', name, tone, rings))
def slab3(name, tone, outer, holes, z0, z1): ON[0] is not None and ON[0].append(('slab', name, tone, [outer, *holes], z0, z1))
def hollow(name, tone, R, I, z0, z1, zf, of):
    """An open vessel: the full body just noted is replaced by a wall, a floor and what is inside."""
    if ON[0] is None: return
    ON[0].pop(next(i for i in range(len(ON[0]) - 1, -1, -1) if ON[0][i][0] == 'slab')); slab3(name, tone, R, [I[::-1]], z0, z1); slab3(name + ' content', of, I, [], z0, zf)
def raw(name, tone, tris): ON[0] is not None and ON[0].append(('raw', name, tone, tris))
SKIP = re.compile(r'light|shade|shadow|glow|depth|rim$|reflection|glint|contact|seen through|gleam|corner|pin|tag|cut edge|face$|wall$|mirror| line$')
def face(name, runs, fill): ON[0] is not None and 'noFill' not in fill and not SKIP.search(name) and ON[0].append(('face', name, fill, runs))


# ------------------------------------------------------------------ flat outlines to triangles
def area2(P): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) / 2
def cut_up(R):
    """Triangles for one outline with holes, as numbers into the list of all its points. Ears are cut one by one."""
    pts = [p for r in R for p in r]; at = 0; I = []
    for r in R: I.append(list(range(at, at + len(r)))); at += len(r)
    if area2(R[0]) < 0: I[0].reverse()
    for k in range(1, len(R)):
        if area2(R[k]) > 0: I[k].reverse()
    L = I[0]
    for h in sorted(I[1:], key=lambda h: -max(pts[i][0] for i in h)):                      # join each hole to the outer line by the shortest clear bridge
        m = max(range(len(h)), key=lambda j: pts[h[j]][0]); a = pts[h[m]]; clear = lambda b: not any(_cross(a, b, pts[L[j]], pts[L[(j + 1) % len(L)]]) for j in range(len(L))); j = min((j for j in range(len(L)) if clear(pts[L[j]])), key=lambda j: math.dist(a, pts[L[j]]), default=0); L = L[:j + 1] + h[m:] + h[:m + 1] + L[j:]
    T = []; guard = 0
    while len(L) > 3 and guard < 4 * len(pts) + 50:
        n = len(L); hit = False
        for i in range(n):
            a, b, c = pts[L[i - 1]], pts[L[i]], pts[L[(i + 1) % n]]; q = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if q <= 1e-12: continue
            if any(_in(pts[j], a, b, c) for j in L if j not in (L[i - 1], L[i], L[(i + 1) % n]) and pts[j] not in (a, b, c)): continue
            T.append((L[i - 1], L[i], L[(i + 1) % n])); L.pop(i); hit = True; break
        if not hit: L.pop(min(range(n), key=lambda i: abs((pts[L[i]][0] - pts[L[i - 1]][0]) * (pts[L[(i + 1) % n]][1] - pts[L[i - 1]][1]) - (pts[L[i]][1] - pts[L[i - 1]][1]) * (pts[L[(i + 1) % n]][0] - pts[L[i - 1]][0]))))
        guard += 1
    if len(L) == 3: T.append(tuple(L))
    return pts, T
def _in(p, a, b, c): s = lambda u, v: (v[0] - u[0]) * (p[1] - u[1]) - (v[1] - u[1]) * (p[0] - u[0]); return s(a, b) >= 0 and s(b, c) >= 0 and s(c, a) >= 0
def _cross(a, b, c, d):
    if a in (c, d) or b in (c, d): return False
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0
def normal(P):
    n = [0., 0., 0.]
    for a, b in zip(P, P[1:] + P[:1]): n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
    m = math.sqrt(sum(v * v for v in n)); return [v / m for v in n] if m > 1e-12 else None
def planar(R):
    """A flat face in space, cut into triangles."""
    n = normal(R[0])
    if not n: return []
    k = max(range(3), key=lambda i: abs(n[i])); u, v = [(1, 2), (2, 0), (0, 1)][k]; pts, T = cut_up([[(p[u], p[v]) for p in r] for r in R]); q = [p for r in R for p in r]; return [(q[a], q[b], q[c]) if n[k] > 0 else (q[a], q[c], q[b]) for a, b, c in T]


# ------------------------------------------------------------------ parts to triangles, bodies always closed and facing outwards
def solid_tris(P):
    k = P[0]
    if k == 'raw': return [tuple(t[:3]) for t in P[3] if len(t) == 3] + [(t[0], t[i], t[i + 1]) for t in P[3] if len(t) > 3 for i in range(1, len(t) - 1)]
    if k == 'slab':
        R = [r if (area2(r) > 0) == (i == 0) else r[::-1] for i, r in enumerate(P[3])]; z0, z1 = P[4], P[5]; pts, T = cut_up(R); o = [tuple((*pts[i], z1) for i in t) for t in T] + [tuple((*pts[i], z0) for i in t[::-1]) for t in T]
        for r in R:
            for a, b in zip(r, r[1:] + r[:1]): o += [((*a, z0), (*b, z0), (*b, z1)), ((*a, z0), (*b, z1), (*a, z1))]
        return o
    R = P[3]; o = []; cap = lambda r, f: [(c, b, a) if f else (a, b, c) for a, b, c in planar([r])] if len(r) > 2 else []
    for A, B in zip(R, R[1:]):
        n = max(len(A), len(B))
        for i in range(n):
            j = (i + 1) % n; a, b = A[i % len(A)], A[j % len(A)]; c, d = B[j % len(B)], B[i % len(B)]
            if len(A) > 1: o.append((a, b, c if len(B) > 1 else B[0]))
            if len(B) > 1: o.append((a if len(A) > 1 else A[0], c, d))
    o += cap(R[0], False) + cap(R[-1], False); return outward(o)
def outward(T):
    """Turn every triangle the same way round and point them all outwards."""
    key = lambda p: tuple(round(v, 6) for v in p); T = [t for t in T if len({key(p) for p in t}) == 3]; E = {}
    for i, t in enumerate(T):
        for a, b in zip(t, t[1:] + t[:1]): E.setdefault(frozenset((key(a), key(b))), []).append(i)
    done, T = set(), list(T)
    for s in range(len(T)):
        if s in done: continue
        st = [s]; done.add(s)
        while st:
            i = st.pop(); t = T[i]; D = [(key(a), key(b)) for a, b in zip(t, t[1:] + t[:1])]
            for a, b in D:
                for j in E[frozenset((a, b))]:
                    if j in done: continue
                    u = T[j]; T[j] = u[::-1] if (a, b) in [(key(p), key(q)) for p, q in zip(u, u[1:] + u[:1])] else u; done.add(j); st.append(j)
    v = sum(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]) for a, b, c in T); return [t[::-1] for t in T] if v < 0 else T
def closed(T):
    """True when every edge is shared by two triangles that run the opposite way."""
    key = lambda p: tuple(round(v, 6) for v in p); E = {}
    for t in T:
        for a, b in zip(t, t[1:] + t[:1]): E[(key(a), key(b))] = E.get((key(a), key(b)), 0) + 1
    return bool(E) and all(E.get((b, a)) == n for (a, b), n in E.items())


# ------------------------------------------------------------------ files. The page looks along x and y from the front, so the two are swapped to keep things from turning into their mirror image
RH = lambda t, k=1.: tuple((p[1] * k, p[0] * k, p[2] * k) for p in t[::-1])
def colours(scene, T, mat):
    """Triangles by colour: {(hex, alpha): [triangles]}"""
    from lxml import etree; from scene import Reader; from base import solid; rd = Reader(T); G = {}; NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'; up = 0
    def pick(x):
        f = rd.paint(etree.fromstring(f'<r {NS}>{x}</r>'))
        if not f: return None
        if f[0] == 'solid': return f[1], round(f[2], 2)
        S = f[1]; n = len(S); return '%02X%02X%02X' % tuple(round(sum(int(q[1][i:i + 2], 16) for q in S) / n) for i in (0, 2, 4)), round(sum(q[2] for q in S) / n, 2)
    for P in scene:
        if P[0] != 'face': c = pick(solid(P[2] if re.fullmatch('[0-9A-F]{6}', P[2]) else mat(P[2], .92))); G.setdefault(c, []).extend(RH(t) for t in solid_tris(P)); continue
        c = pick(P[2])
        if not c or c[1] < .12: continue
        up += 1; e = .004 + up * .00006; G.setdefault(c, []).extend(RH([tuple(v + e for v in p) for p in t]) for t in planar(P[3]))      # paint stands a hair in front of its wall
    return G
def stl(scene, f, name):
    T = [t for P in scene if P[0] != 'face' for t in solid_tris(P)]
    with open(f, 'wb') as o:
        o.write(name.encode('ascii', 'replace')[:79].ljust(80, b' ') + struct.pack('<I', len(T)))
        for t in T: t = RH(t, MM); n = normal(list(t)) or (0, 0, 0); o.write(struct.pack('<12fH', *n, *t[0], *t[1], *t[2], 0))
def obj(G, f, name):
    m = os.path.basename(f)[:-4] + '.mtl'; o = [f'# {name}', f'mtllib {m}']; k = [f'# {name}']; n = 0
    for i, ((c, a), T) in enumerate(G.items()):
        k += [f'newmtl m{i}', 'Kd ' + ' '.join(f'{int(c[j:j + 2], 16) / 255:.4f}' for j in (0, 2, 4)), f'd {a:g}', 'Ns 60']; o.append(f'usemtl m{i}'); seen = {}
        for t in T:
            q = []
            for p in t:
                p = tuple(round(v * MM, 4) for v in p)
                if p not in seen: n += 1; seen[p] = n; o.append('v %g %g %g' % p)
                q.append(seen[p])
            o.append('f %d %d %d' % tuple(q))
    open(f, 'w').write('\n'.join(o) + '\n'); open(os.path.join(os.path.dirname(f), m), 'w').write('\n'.join(k) + '\n')
def glb(G, f, name):
    b = bytearray(); acc, views, prims, mats = [], [], [], []; lin = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    for (c, a), T in G.items():
        P = [(p[1] * .1, p[2] * .1, p[0] * .1) for t in T for p in t]; N = [normal([P[i], P[i + 1], P[i + 2]]) or (0, 1, 0) for i in range(0, len(P), 3) for _ in range(3)]
        for D, lo in ((P, True), (N, False)): views.append(dict(buffer=0, byteOffset=len(b), byteLength=12 * len(D), target=34962)); acc.append(dict(bufferView=len(views) - 1, componentType=5126, count=len(D), type='VEC3', **(dict(min=[min(p[i] for p in D) for i in range(3)], max=[max(p[i] for p in D) for i in range(3)]) if lo else {}))); b += b''.join(struct.pack('<3f', *p) for p in D)
        mats.append(dict(pbrMetallicRoughness=dict(baseColorFactor=[lin(int(c[j:j + 2], 16) / 255) for j in (0, 2, 4)] + [a], metallicFactor=.05, roughnessFactor=.32), doubleSided=True, **(dict(alphaMode='BLEND') if a < .98 else {}))); prims.append(dict(attributes=dict(POSITION=len(acc) - 2, NORMAL=len(acc) - 1), material=len(mats) - 1))
    # the smallest and largest corner must match the stored single precision
    for q in acc:
        if 'min' in q: q['min'], q['max'] = ([struct.unpack('<f', struct.pack('<f', v))[0] for v in q[k]] for k in ('min', 'max'))
    j = json.dumps(dict(asset=dict(version='2.0', generator='Opaline'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], meshes=[dict(name=name, primitives=prims)], materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(b))]), separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b += b'\0' * (-len(b) % 4)
    open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(b), b'BIN\0') + bytes(b))
def save(scenes, T, folder, to):
    """One file for each scene and format."""
    from solids import mat; out = []; os.makedirs(folder, exist_ok=True)
    for i, (name, S) in enumerate(scenes, 1):
        if not any(p[0] != 'face' for p in S): continue
        base = os.path.join(folder, f'{i:02d}-' + (re.sub(r'[^\w]+', '-', name).strip('-').lower()[:40] or 'scene')); n = re.match(r'page (\d+)', name); G = colours(S, __import__('base').at_page(T, int(n[1])) if n else T, mat) if {'obj', 'glb'} & set(to) else {}
        for k in ('stl', 'obj', 'glb'):
            if k in to: f = f'{base}.{k}'; stl(S, f, name) if k == 'stl' else (obj if k == 'obj' else glb)(G, f, name); out.append(f)
    return out
