"""Light and palette: the topic, or the user's own words, become a seed, a harmony, a background and an Office colour scheme."""
import random, re, zlib
import numpy as np
from pixels import BOX, blur, jpeg, resize
from color import C as COLS, MOOD, WORDS, lch, ok, ratio
seed_of = lambda t: zlib.crc32(str(t).strip().lower().encode())
hexs = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


from texture import lay


def mix(seed, light=False, hues=None, q=1.0):
    """Four lights that belong together: key, fill, accent and deep. A new harmony for every seed; pink is left out unless asked for."""
    r = random.Random(seed); H = list(hues or [])
    warm = lambda: r.choice([r.uniform(56, 72), r.uniform(72, 94), r.uniform(50, 62)]); cool = lambda: r.choice([r.uniform(188, 222), r.uniform(222, 258), r.uniform(232, 264), r.uniform(258, 290), r.uniform(166, 188)])
    f = H[0] if H else cool(); k = H[1] if len(H) > 1 else (warm() if not H or not 25 < H[0] < 110 else (H[0] + r.uniform(-18, 18)) % 360)
    a = H[2] if len(H) > 2 else (f + r.choice([-1, 1]) * r.uniform(26, 48)) % 360
    if not H and (300 < a or a < 22): a = (2 * f - a) % 360
    if not H and (300 < a or a < 22): a = 200
    if not H and 95 < a < 160: a = r.choice([a + 62, r.uniform(66, 84)])
    if light and 225 < f < 300: a, k = (f - r.uniform(22, 44)) % 360, (f - r.uniform(4, 26)) % 360   # blue pages stay cool, never mauve
    d = (f + r.uniform(-24, 24)) % 360
    ok = lambda L, C, h_, _ok=globals()['ok']: _ok(L, C * q, h_)
    return dict(q=q, key=ok(.78, r.uniform(.030, .046), k), fill=ok(.58 if not light else .86, r.uniform(.055, .085) * (.45 if light else 1), f), accent=ok(.62, r.uniform(.060, .090), a), deep=ok(.30 if not light else .80, r.uniform(.03, .05) * (.4 if light else 1), d), hue=dict(k=k, f=f, a=a, d=d))


def aura_(P, light, nq, power, seen):
    """Clear colour for the light itself: one leading hue, a neighbour, and a warm or cool answer to it. Also the three line colours."""
    h = P['hue']; f, a = h['f'], h['a']; a = f - 30 if 225 < f < 300 and (a - f) % 360 < 180 else a       # a blue leans to sea, never to violet
    k = 62 if 150 < f < 285 else 252 if f < 110 or f > 335 else 95 if f < 150 else (f - 62) % 360; q = max(nq, .30) if nq < 1 else 1; k = f if nq < .5 and P.get('ah') is None else P['ah'] if P.get('ah') is not None else k; qk = 1 if P.get('ah') is not None else q
    if light: P.update(key=ok(.915, .050 * qk, k), fill=ok(.69, .115 * q, f), accent=ok(.78, .085 * q, a), deep=ok(.965, .012 * q, f), base=.985, page=.86, power=.86 * min(1.15, max(.7, power))); P['lines'] = [ok(.55, .155 * q, f), ok(.38, .105 * q, f), ok(.70, .140 * qk, k)]; clay = 9 < f < 58 and q > .5 and 'rose' not in seen and 'pink' not in seen; clay and P.update(key=ok(.935, .028, 82), fill=ok(.80, .070, 66), accent=ok(.86, .055, 78), deep=ok(.972, .010, 80))
    else: b = .55 if 'onyx' in seen[:1] else .8 if 'charcoal' in seen[:1] else 1; P.update(key=ok(.66, .085 * qk, k) if P.get('ah') is not None else ok(.70, .115 * q, a), fill=ok(.55, .140 * q, f), accent=ok(.58, .120 * q, a), deep=ok(.27, .080 * q, f), power=.92 * b * min(1.2, max(.7, power))); P['lines'] = ['FFFFFF', ok(.86, .070 * q, f), ok(.86, .085 * qk, k)]


def direction(text, words=None, seed=None, light=None):
    """What the content asks for. Colour words from the user win; otherwise the topic's own words make the seed, so each subject has its own look."""
    t = (words or '').lower(); s = seed if seed is not None else seed_of(text + '|' + t); hues = []
    for w in re.findall(r'#[0-9a-f]{6}|[a-z]+', t):
        c = w if w in COLS else WORDS.get(w)
        if w[0] == '#': hues.append(lch(w[1:])[2])
        elif c and c not in ('pearl', 'onyx', 'silver'): hues.append(COLS[c][0])
    NEU = dict(graphite=250, slate=245, silver=240, pearl=85, onyx=260, ivory=88, stone=70, mist=225, charcoal=255, smoke=80); nq = 1.0
    seen = [w for w in re.findall(r'#[0-9a-f]{6}|[a-z]+', t) if w[0] == '#' or w in NEU or w in COLS or w in WORDS]; ah = None
    if seen and seen[0] in NEU:                              # a quiet ground; a second colour, if named, leads the content
        nq = {'slate': .48, 'mist': .42, 'onyx': .14, 'ivory': .34, 'stone': .30}.get(seen[0], .26); two = next((w for w in seen[1:] if w not in NEU), None); ah = lch(two[1:])[2] if two and two[0] == '#' else COLS[two if two in COLS else WORDS[two]][0] if two else None; hues = [NEU[seen[0]]]
    power = 1.5 if any(w in t.split() for w in ('rich', 'deep', 'vivid')) else .5 if any(w in t.split() for w in ('quiet', 'plain', 'calm', 'soft')) else 1.0; light = any(w in t.split() for w in ('light', 'white', 'bright', 'daylight')) if light is None else light; P = dict(mix(s, light, hues[:3], nq), ah=ah, power=power * (.42 if 'onyx' in seen[:1] else .8 if 'charcoal' in seen[:1] else 1)); aura_(P, light, nq, power, seen); return dict(seed=s, light=light, pal=P, smoked='smoked' in t.split())


def aurora(u, v, seed, cols, side, front):
    """Soft curtains of light: each hangs from a slow wave, falls away downwards and is combed by fine vertical folds."""
    r = np.random.default_rng(seed + 31); out = np.zeros((*u.shape, 3), np.float32); U = u if side > 0 else 1 - u
    for i, c in enumerate(cols):
        f, p, q = r.uniform(.8, 1.25), r.uniform(0, 6.283), r.uniform(0, 6.283); top = (.14 + .07 * i) * (1 if front else .55) + .10 * np.sin(6.283 * f * u + p) + .03 * np.sin(6.283 * f * 2.3 * u + q); d = v - top
        body = np.where(d < 0, np.exp(-(d / .030) ** 2), np.exp(-d / (.20 if front else .15))); fold = 1 + .20 * np.sin(6.283 * (46 + 9 * i) * u + 4 * np.sin(5 * u + p)) * np.clip(1 - d / .4, 0, 1) + .12 * np.sin(6.283 * (17 + 5 * i) * u + q)
        out += c * (body * fold * (.35 + .65 * np.clip((U - .10) / .5, 0, 1)) * (.62, .50, .34)[i % 3])[..., None]
    return out


INNER = dict(light=.62, lines=0)                              # inner pages: softer light, and no lines unless asked for
def field(W, H, pal, seed=1, light=False, level='page', clear=None):
    """Mixed light in one deep colour family. The front is seen through fluted glass; pages keep only the soft light.
    Where the lights sit, their size, the bend of the field, the flute width and the clear side all come from the seed."""
    seed = seed_of(seed) if not isinstance(seed, int) else seed; rng = np.random.default_rng(seed + 11); tex = pal.get('tex', 'silk'); front = level != 'page'; flute = front and tex == 'flute'; S = 2; w, h = W // S, H // S; asp = w / h; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u = x / w; v = y / h
    li = lambda c: (np.array(hexs(c), np.float32) / 255) ** 2.2; K, F, A, D = (li(pal[k]) for k in ('key', 'fill', 'accent', 'deep')); side = 1 if rng.random() < .72 else -1; side = {'left': 1, 'right': -1}.get(clear, side)
    def paint(u, v):
        p = rng2.uniform(0, 6.28, 4); a = rng2.uniform(.10, .17); uu = u + a * np.sin(3.1 * v + p[0]) + a * .5 * np.sin(5.3 * v + 2.2 * u + p[1]); vv = v + a * .8 * np.sin(2.6 * u + p[2]) + a * .4 * np.sin(4.7 * u + 1.9 * v + p[3])
        if light: im = np.ones(3, np.float32) * pal.get('base', .90) + (D - .5) * .05
        else: g = np.clip(v + .12 * (u - .5) * side, 0, 1)[..., None]; im = (D * .78 + F * .05) * (1 - g) + (D * .34 + A * .015) * g
        X = lambda q: .5 + side * q; c = X(rng2.uniform(.14, .30))
        for col, cx, cy, rx, ry, e in ((F, c, rng2.uniform(-.08, .10), .46, .44, .62), (A, c + side * rng2.uniform(.12, .24), rng2.uniform(.26, .44), .36, .42, .66), (F * .55 + A * .45, X(rng2.uniform(-.12, .04)), rng2.uniform(-.18, -.04), .42, .34, .34), (K, c + side * rng2.uniform(.02, .20), rng2.uniform(.60, .80), .30, .30, .26), (F, X(-.52), 1.10, .40, .34, .13)):
            e *= pal.get('power', 1); m = np.exp(-(((uu - cx) / rx) ** 2 + ((vv - cy) / ry) ** 2))[..., None]; e *= .62 if front else .25 * pal.get('page', 1) * (INNER['light'] if light else 1)
            im = im + col * m * e if not light else im * (1 - m * min(1, e * (1.9 if front else 3.2)) * (1 - col) * .82)
        return im
    st = int(rng.integers(1 << 30))
    if front and not flute: rng2 = np.random.default_rng(st); im = paint(u, v); im = im if light else im * (.72 + .28 * np.clip((side * (u - .5) + .5 - .20) / .5, 0, 1))[..., None]
    elif front:
        n = float(rng.integers(20, 30)) * max(.55, asp / 1.78); t = u * n; k = t - np.floor(t) - .5; edge = np.clip((side * (u - .5) + .5 - .42) / .16, 0, 1); edge = edge * edge * (3 - 2 * edge); lens = np.sin(np.pi * k) * .5
        rng2 = np.random.default_rng(st); im = paint(u - edge * lens * .13, v + edge * .02 * lens); shade = 1 + edge * (.15 * np.sin(np.pi * k) * side + .10 * np.exp(-((k + .40 * side) / .045) ** 2) - .16 * np.exp(-((np.abs(k) - .5) / .035) ** 2)); im = im * ((.72 + .28 * edge)[..., None] if not light else 1); im = im * (shade[..., None] if not light else (1 + (shade - 1) * .35)[..., None])
    else: rng2 = np.random.default_rng(st); im = paint(u, v)
    if not light and pal.get('aurora'): im = im + aurora(u, v, seed, [li(c) for c in pal['aurora']], side, front) * (1 if front else .30)
    im = np.maximum(im, 0).astype(np.float32); im = blur(im, h * (.0011 if flute else .012)); im = resize(im, (W, H)); im = np.maximum(im, 0)
    if not light: q = np.clip(np.hypot(np.linspace(-1, 1, W)[None, :] * .9, np.linspace(-1, 1, H)[:, None]) - .55, 0, 1)[..., None]; im = im * (1 - .34 * q)
    g = np.random.default_rng(9).normal(0, 1, (H, W, 1)).astype(np.float32) * .0045; o = np.clip(im / (1 + np.maximum(im - .7, 0) * (.9 if not light else 0)), 0, 1) ** (1 / 2.2) + g; o = (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)
    if not front and not INNER['lines'] and tex != 'flute': return o
    return lay(o, tex, seed, light, level, pal.get('lines') or ([pal['ink'], pal['ink'], pal['ink']] if light and pal.get('ink') else ['4A68A8', '5B7FC4', '4A68A8'] if light else ['FFFFFF', 'FFFFFF', 'FFFFFF']), side, 1.0 if front else INNER['lines'])


def frost(im, sigma, sat=1.35, lift=0.0, tint=None, ta=0.0, cap=None):
    """The blurred twin that live glass shows: saturated like a real backdrop material."""
    h, w = im.shape[:2]; q = resize(im, (w // 4, h // 4), BOX).astype(np.float32)
    q = blur(q, sigma / 4)
    g = (q @ np.array([.299, .587, .114], np.float32))[..., None]; q = g + (q - g) * sat; q = q + (255 - q) * lift if lift >= 0 else q * (1 + lift)
    if lift < 0 and cap is None: cap = 84
    if cap:                                                  # adaptive floor: bright folds are held back so white text always reads
        g = (q @ np.array([.25, .62, .13], np.float32)); k = cap * .62; n = np.where(g > k, k + (cap - k) * np.tanh((g - k) / (cap - k)), g); q = q * (n / np.maximum(g, 1))[..., None]
    if tint: q = q * (1 - ta) + hexs(tint) * 255 * ta
    return np.clip(resize(q, (w, h)), 0, 255).astype(np.uint8)


def save(im, p, q=92):
    with open(p, 'wb') as f: f.write(jpeg(im, q))
    return p


def palette(dr, brand=None):
    """One colour family, a second hue for categories, one highlight, green for a good end. Contrast is checked by the deck audit."""
    p, L = dr['pal'], dr['light']; h = p['hue']; H = h['f']; S = {}; T = dict(dark=not L, scheme=S); nq = p.get('q', 1); H, nq = (p['ah'], 1) if p.get('ah') is not None else (H, nq); o = lambda L_, C, h_: ok(L_, C * (nq if h_ in (H, h['a']) else 1), h_); warm = 45 < H < 118; hk = 76 + (h['k'] % 18); a5 = min(((H - 56) % 360, (H + 56) % 360), key=lambda q: (285 < q or q < 30, 60 < q < 120, abs(q - 185)))
    shade = not L; night = shade and not dr.get('smoked'); L = L or night; T.update(dark=not L, shade=shade, night=night)
    if L: S.update(accent1=o(.38, .118, H), accent2=o(.545, .150, H), accent3=ok(.585, .165, 48) if not warm and not 0 < H < 45 else ok(.42, .12, 256), accent4=o(.36, .045, H), accent5=o(.56, .095, a5), accent6=o(.47, .075, 157), dk1=o(.205, .020, H), dk2=o(.34, .026, H), lt1='FFFFFF', lt2=o(.955, .008, H))
    else: S.update(accent1=o(.80, .105, H), accent2=o(.635, .125, H), accent3=o(.88, .115, hk) if not warm else 'F4F1EA', accent4=o(.93, .016, H), accent5=o(.76, .105, a5), accent6=o(.82, .13, 155), dk1=o(.165, .016, H), dk2=o(.195, .024, H), lt1='FFFFFF', lt2=o(.945, .010, H))
    T['shadow'] = '000000' if not L else o(.33, .045, H); T['brand'] = brand; T['direction'] = dr; S['hlink'] = S['accent1']; S['folHlink'] = S['accent2']
    if brand: S.update(brand.get('light' if L else 'dark', {}))
    if L:                                      # deep parts are near midnight, the second tone is a quiet steel of the same hue
        gold = 45 < H < 118; red = not gold and (H <= 45 or H > 340); S.update(accent1=ok(.275, .014, H) if gold else o(.315, .078, H), accent2=ok(.605, .112, 78) if gold else o(.515, .100, H)); gold and S.update(accent3=ok(.475, .082, 205), accent4=ok(.46, .02, H), accent5=ok(.50, .085, 160)); red and S.update(accent3=ok(.555, .118, 68), accent5=ok(.45, .06, 250)); brand and S.update(brand.get('day', {})); S['hlink'] = S['accent1']; S['folHlink'] = S['accent2']
    if night: S['folHlink'] = S['accent2']; S['hlink'] = S['accent1']
    return T
