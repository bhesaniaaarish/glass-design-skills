"""Fine line work over the light. One family, many patterns: silk is the first choice, flute (in light.py) the second."""
import numpy as np
from pixels import Sheet, blur, resize

ALL = ('silk', 'weave', 'flute', 'rings', 'panes', 'tides', 'dots', 'contour', 'rosette', 'rays', 'arcs', 'plain')


def _hex(c): return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def _sheet(W, H, S=2): return Sheet(W * S, H * S)


def _draw(m, x, y, a, th=1):
    """One fine line, anti-aliased, at strength a."""
    m.line(x, y, a, th)


def _ribbon(W, H, S, r, cy, amp, n, asp, bold=False):
    """A twisting band: n lines between two slow curves that cross, so it closes and opens like silk.
    Gives three masks: the hair lines, the sheer body between them, and the bright rim."""
    m = _sheet(W, H, S); w, h = W * S, H * S; N = 420; x = np.linspace(-.02, 1.02, N); f1 = r.uniform(.72, 1.05) * max(.62, asp / 1.78) * (.86 if bold else 1); f2 = f1 * r.uniform(1.18, 1.52); p1, p2, p3 = r.uniform(0, 6.283, 3); lean = r.uniform(-.10, .10)
    mid = cy + lean * (x - .5) + amp * .62 * np.sin(6.283 * f1 * x + p1); half = amp * (.42 * np.sin(6.283 * f2 * .62 * x + p2) + .22 * np.sin(6.283 * f1 * 1.6 * x + p3)) * (1.45 if bold else 1)
    for i in range(n): t = i / (n - 1); e = abs(2 * t - 1); _draw(m, x * w, (mid + half * (2 * t - 1)) * h, .34 + .52 * e ** 6, S if i in (0, n - 1) else max(1, S - 1))
    b = Sheet(W, H); q = np.abs(half) * H; den = np.clip(H * .020 / np.maximum(q, H * .004), .10, 1)
    for i in range(N - 1): b.poly([(x[i] * W, (mid[i] - half[i]) * H), (x[i + 1] * W, (mid[i + 1] - half[i + 1]) * H), (x[i + 1] * W, (mid[i + 1] + half[i + 1]) * H), (x[i] * W, (mid[i] + half[i]) * H)], den[i])
    b = blur(b.small(W, H), max(1, H / 500)); e = _sheet(W, H, S); [_draw(e, x * w, (mid + half * k) * h, 1, S + 1) for k in (-1, 1)]
    return m.small(W, H), b, e.small(W, H)


def _loops(W, H, r):
    """Soft rings of light that hang behind the ribbons."""
    m = Sheet(W, H); cx, cy = r.uniform(.52, .66) * W, r.uniform(.26, .40) * H; a = np.radians(r.uniform(-14, 14)); t = np.linspace(0, 6.2832, 500)
    for i in range(3): q = a + .052 * i; A, B = W * (.30 - .025 * i) * np.cos(t), H * (.24 - .035 * i) * np.sin(t); m.line(cx + A * np.cos(q) - B * np.sin(q), cy + A * np.sin(q) + B * np.cos(q), (150 - 30 * i) / 255, max(1, H // 420))
    m = m.small(W, H).astype(np.float32); return np.clip(blur(m, H / 160) * 1.6 + m * .5, 0, 255).astype(np.uint8)


def _contour(W, H, S, r):
    """Lines of equal height over a slow landscape. The width of a line comes from its distance to the exact height, so it is always smooth."""
    z = blur(resize(r.normal(0, 1, (7, 11)).astype(np.float32), (W // 2, H // 2)), H / 90); z = resize(z, (W, H)); gy, gx = np.gradient(z); g = np.hypot(gx, gy); flat = np.clip(g / (np.median(g) * .22) - .35, 0, 1); g = np.maximum(g, 1e-9); m = np.zeros((H, W), np.float32)
    for k, q in enumerate(np.linspace(z.min(), z.max(), 34)[1:-1]): m = np.maximum(m, np.clip((1.05 if k % 5 == 0 else .75) - np.abs(z - q) / g, 0, 1) * (.8 if k % 5 == 0 else .5))
    return (m * flat * 255).astype(np.uint8)


def _rosette(W, H, S, r):
    m = _sheet(W, H, S); w, h = m.w, m.h; cx, cy = .80 * w, r.uniform(.34, .60) * h; t = np.linspace(0, 6.2832, 1100); k = int(r.integers(7, 12)); R = h * .60
    for i in range(46): a = .30 + .70 * i / 45; q = R * a * (1 + .085 * np.sin(k * t + i * .115) + .035 * np.sin(2 * k * t - i * .21)); _draw(m, cx + q * np.cos(t), cy + q * np.sin(t), .46, max(1, S - 1))
    return m.small(W, H)


def _rays(W, H, S, r):
    m = _sheet(W, H, S); w, h = m.w, m.h; cx, cy = 1.04 * w, r.uniform(-.10, .10) * h; n = 120
    for i in range(n): a = 1.48 + 1.78 * i / n; L = 1.55 * w; b = L * r.uniform(.12, .18); _draw(m, np.array([cx + b * np.cos(a), cx + L * np.cos(a)]), np.array([cy + b * np.sin(a), cy + L * np.sin(a)]), .34 + .30 * (i % 6 == 0), S if i % 6 == 0 else max(1, S - 1))
    return m.small(W, H)


def _arcs(W, H, S, r):
    m = _sheet(W, H, S); w, h = m.w, m.h; t = np.linspace(0, 6.2832, 900)
    for cx, cy, n, q in ((1.02 * w, r.uniform(-.05, .15) * h, 44, .030), (.66 * w, 1.22 * h, 34, .034)):
        for i in range(n): R = h * (.14 + q * i); _draw(m, cx + R * np.cos(t), cy + R * np.sin(t), .42 + .28 * (i % 7 == 0), max(1, S - 1))
    return m.small(W, H)


def _rings(W, H, S, r):
    """Quiet circles around one centre."""
    m = _sheet(W, H, S); w, h = m.w, m.h; cx, cy = .80 * w, r.uniform(.36, .58) * h; t = np.linspace(0, 6.2832, 900)
    for i in range(11): R = h * (.12 + .085 * i * (1 + i * .018)); _draw(m, cx + R * np.cos(t), cy + R * np.sin(t), max(.20, .78 - .055 * i), S if i % 3 == 0 else max(1, S - 1))
    return m.small(W, H)


def _tides(W, H, S, r, k):
    """One of three slow parallel lines, each a little further from the last."""
    m = _sheet(W, H, S); w, h = m.w, m.h; x = np.linspace(-.02, 1.02, 420); q = np.random.default_rng(int(r)); f, p, a = q.uniform(.55, .85), q.uniform(0, 6.283), q.uniform(.12, .17)
    for j in range(5): y = q.uniform(.40, .42) + (k * 5 + j) * .0145 + a * np.sin(6.283 * f * x + p + (k * 5 + j) * .055) + .05 * np.sin(6.283 * f * 2.1 * x + p * 1.7); _draw(m, x * w, y * h, .85 if j == 0 else .42, S * 2 if j == 0 else max(1, S - 1))
    return m.small(W, H)


def _dots(W, H, r):
    """A field of fine points that swell along a slow wave."""
    S = 2; m = _sheet(W, H, S); w, h = m.w, m.h; g = h / 46; p, f = r.uniform(0, 6.283), r.uniform(.9, 1.5); ox = (w % g) / 2
    for j in range(47):
        for i in range(int(w / g) + 1): x, y = ox + i * g, j * g + g / 2; z = .5 + .5 * np.sin(6.283 * f * x / w + p + 3.2 * y / h + 1.1 * np.sin(5.2 * y / h)); m.disc(x, y, (.05 + .15 * z ** 2.2) * g, (90 + 165 * z) / 255)
    return m.small(W, H)


def _box(m, x, y, s, a, rad, v, th=-1):
    """A turned square with soft corners."""
    t = np.concatenate([np.linspace(k * 1.5708, (k + 1) * 1.5708, 24) for k in range(4)]); sx = np.sign(np.cos(np.repeat(np.arange(4) * 1.5708 + .785, 24))); sy = np.sign(np.sin(np.repeat(np.arange(4) * 1.5708 + .785, 24))); q = s / 2 - rad; px, py = sx * q + rad * np.cos(t), sy * q + rad * np.sin(t); c, d = np.cos(a), np.sin(a); P = np.stack([x + px * c - py * d, y + px * d + py * c], 1)
    m.poly(P, v) if th < 0 else m.line(np.append(P[:, 0], P[:2, 0]), np.append(P[:, 1], P[:2, 1]), v, th)


def _panes(out, W, H, r, light, tint, U, k, front):
    """Sheets of frosted glass leaning on each other: each one blurs what is behind it and keeps one bright edge."""
    s0 = H * (.62 if front else .25); at = [(.70, .34, 1.0, .20), (.90, .66, .82, -.13), (.62, .84, .58, .09)] if front else [(.86, .02, 1.0, .20), (.965, .13, .74, -.10)]
    for i, (x, y, z, a) in enumerate(at):
        m = Sheet(W, H); q = s0 * z; X, Y, A = (x + r.uniform(-.015, .015)) * W, (y + r.uniform(-.03, .03)) * H, a + r.uniform(-.05, .05); _box(m, X, Y, q, A, q * .16, 1); f = m.small(W, H).astype(np.float32) / 255; e = Sheet(W, H); _box(e, X, Y, q, A, q * .16, 1, max(1, int(H / 620))); e = e.small(W, H)
        sh = blur(np.roll(f, int(H * .02), 0), H * .022) * (1 - f); out = out * (1 - sh[..., None] * (.13 if light else .42) * k); g = blur(out, H * .035); u = np.clip((np.linspace(0, 1, H)[:, None] - (Y - q / 2) / H) / (q / H), 0, 1).astype(np.float32); c = _hex(tint[i % len(tint)])
        g = g * (1 - (.52 - .34 * u) * (1 if light else .20))[..., None] + 255 * ((.52 - .34 * u) * (1 if light else .20))[..., None]; g = g * (1 - .055) + c * .055; out = out * (1 - f[..., None] * k) + g * f[..., None] * k; w_ = (e.astype(np.float32) / 255 * (.95 - .60 * u) * k)[..., None] * (1 if light else .55); out = out * (1 - w_) + 255 * w_
    return out


def lay(im, kind, seed, light, level, tint, side=1, inner=1.0):
    """Lay the lines on a finished picture (uint8 RGB). They fade towards the words and stay a whisper on content pages."""
    if kind in ('flute', 'plain'): return im
    H, W = im.shape[:2]; tint = list(tint); r = np.random.default_rng(seed + 77); asp = W / H; clr = [float(q) for q in level.split(':')[1:]]; level = 'front' if level != 'page' else level; u = np.linspace(0, 1, W, dtype=np.float32)[None, :]; v = np.linspace(0, 1, H, dtype=np.float32)[:, None]; tall = asp < 1; band = H < W * .30; U = u if side > 0 else 1 - u
    if kind == 'panes': return np.clip(_panes(im.astype(np.float32), W, H, r, light, tint, U, 1.0 if not band else .6, level == 'front') + .5, 0, 255).astype(np.uint8)
    if kind == 'tides': z = seed + 5; M = [(_tides(W, H, 2, z, i), i) for i in range(3)]
    elif kind == 'dots': M = [(_dots(W, H, r), 0)]
    elif kind in ('silk', 'weave'):
        B = kind == 'weave'; n = (30 if B else 26) if not band else 16; at = ((.34, .13), (.42, .155), (.38, .10)) if tall else ((.19, .17), (.27, .20), (.23, .13)) if level == 'front' else ((.09, .11), (.15, .13), (.12, .08)); at = at if not band else ((.5, .34), (.55, .28))
        if B: at = [(c + (.05 if level == 'front' else .01), a * 1.35) for c, a in at]
        G = [_ribbon(W, H, 2, r, c, a, n + 6 * (i == 1), asp, B) for i, (c, a) in enumerate(at)]; M = [(g[0], i) for i, g in enumerate(G)]
    else: M = [(dict(contour=_contour, rosette=_rosette, rings=_rings, rays=_rays, arcs=_arcs)[kind](W, H, 2, r), 0)]
    q = np.clip((U - .06) / .62, 0, 1); q = q * q * (3 - 2 * q); fade = (.30 + .70 * q) if tall or kind in ('silk', 'weave', 'tides') else (.06 + .94 * q); out = im.astype(np.float32)
    if level != 'front': g = np.clip((U - .34) / .46, 0, 1); fade = g * g * (3 - 2 * g) * np.clip(1.25 - v * 1.7, .12, 1) if not band else fade
    if clr:                                                  # nothing runs behind the title
        a, b = clr; e = lambda q, at, w: np.clip((q - at) / w, 0, 1); p = np.maximum(e(U, a, .10), e(v, b, .09)); fade = fade * p * p * (3 - 2 * p)
    k = (1.0 if level == 'front' else .50 if band else .62) * (.62 if light else .60) * inner
    if kind in ('silk', 'weave'):                            # sheer colour in the band, light on its rim
        if kind == 'weave' and level == 'front': a = (_loops(W, H, r).astype(np.float32) / 255 * fade * (.85 if light else .34))[..., None]; out = out * (1 - a) + 255 * a
        for i, (_, b, e) in enumerate(G):
            c = _hex(tint[i % len(tint)])[None, None]; a = (b.astype(np.float32) / 255 * fade * k * (.62 if kind == 'weave' else .40))[..., None]; out = out * (1 - a) + c * a
            a = (e.astype(np.float32) / 255 * fade * k * (.95 if light else .50))[..., None]; out = out * (1 - a) + 255 * a
    for m, i in M: a = (m.astype(np.float32) / 255 * fade * k)[..., None]; c = _hex(tint[i % len(tint)])[None, None]; out = out * (1 - a) + c * a
    return np.clip(out + .5, 0, 255).astype(np.uint8)
