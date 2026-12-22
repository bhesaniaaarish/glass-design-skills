"""Pictures with Pillow and numpy only, so the engine runs the same on Windows, macOS and Linux."""
import io, math
import numpy as np
from PIL import Image, ImageDraw

BOX, CUBIC, LINEAR = Image.Resampling.BOX, Image.Resampling.BICUBIC, Image.Resampling.BILINEAR


def resize(a, size, how=CUBIC):
    """An array of any kind to (width, height). Floats keep their range."""
    if a.dtype == np.uint8: return np.asarray(Image.fromarray(a).resize(size, how))
    f = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize(size, how)); return f(a) if a.ndim == 2 else np.stack([f(a[..., i]) for i in range(a.shape[2])], 2)


def blur(a, sigma):
    """Gaussian blur, edges mirrored. A wide blur is done on a smaller picture: the eye cannot tell and it is quick."""
    kind = a.dtype; b = a.astype(np.float32); H, W = b.shape[:2]; k = 1
    while sigma / k > 7 and min(H, W) / k > 48: k *= 2
    if k > 1: b = resize(b, (max(1, round(W / k)), max(1, round(H / k))), BOX)
    s = sigma / k; r = max(1, math.ceil(3 * s)); t = np.arange(-r, r + 1); g = np.exp(-t * t / (2 * s * s)); g = (g / g.sum()).astype(np.float32)
    for ax in (0, 1):
        n = b.shape[ax]; pad = [(0, 0)] * b.ndim; pad[ax] = (r, r); p = np.pad(b, pad, mode='symmetric' if n >= r else 'edge'); o = np.zeros_like(b); cut = [slice(None)] * b.ndim
        for i, w in enumerate(g): cut[ax] = slice(i, i + n); o += w * p[tuple(cut)]
        b = o
    if k > 1: b = resize(b, (W, H), CUBIC)
    return np.clip(b + .5, 0, 255).astype(np.uint8) if kind == np.uint8 else b


def jpeg(a, q=90):
    """An RGB array to JPEG bytes."""
    f = io.BytesIO(); Image.fromarray(a).save(f, 'JPEG', quality=q, subsampling=0 if q > 91 else 2, optimize=True); return f.getvalue()
def picture(blob): return np.asarray(Image.open(io.BytesIO(blob)).convert('RGB'))


class Sheet:
    """A mask to draw fine lines on. It is drawn several times larger and brought down, which makes the lines smooth."""
    F = 2
    def __init__(s, w, h): s.w, s.h = int(w), int(h); s.im = Image.new('L', (s.w * s.F, s.h * s.F), 0); s.d = ImageDraw.Draw(s.im)
    def line(s, x, y, a, th=1): p = np.stack([np.asarray(x, np.float64), np.asarray(y, np.float64)], 1) * s.F; s.d.line([tuple(q) for q in p.tolist()], int(np.clip(a, 0, 1) * 255), max(1, round(th * s.F)), joint='curve' if th > 1 else None)
    def disc(s, x, y, r, a, th=0):
        b = [(x - r) * s.F, (y - r) * s.F, (x + r) * s.F, (y + r) * s.F]
        if th: s.d.ellipse(b, outline=int(a * 255), width=max(1, round(th * s.F)))
        else: s.d.ellipse(b, fill=int(a * 255))
    def poly(s, p, a): s.d.polygon([(float(x) * s.F, float(y) * s.F) for x, y in p], fill=int(np.clip(a, 0, 1) * 255))
    def small(s, W, H): return np.asarray(s.im.resize((W, H), BOX))
