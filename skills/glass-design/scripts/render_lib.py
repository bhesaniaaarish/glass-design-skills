"""High-resolution illustration engine.
Everything renders at SS x supersampling then downsamples with LANCZOS,
which is what makes edges, shadows and small type look crisp instead of jagged.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os

SS = 3  # supersample factor
FDIR = '/usr/share/fonts/truetype/dejavu/'
LDIR = '/usr/share/fonts/truetype/liberation/'

def F(name, size):
    paths = {
        'sans':      LDIR+'LiberationSans-Regular.ttf',
        'sans-b':    LDIR+'LiberationSans-Bold.ttf',
        'serif':     FDIR+'DejaVuSerif.ttf',
        'serif-b':   FDIR+'DejaVuSerif-Bold.ttf',
        'mono':      FDIR+'DejaVuSansMono.ttf',
        'mono-b':    FDIR+'DejaVuSansMono-Bold.ttf',
        'cond':      FDIR+'DejaVuSansCondensed.ttf',
        'cond-b':    FDIR+'DejaVuSansCondensed-Bold.ttf',
    }
    return ImageFont.truetype(paths[name], int(size*SS))

# ---------- palette ----------
NAVY   = (30, 39, 97)
NAVY2  = (42, 53, 118)
NAVY3  = (24, 32, 84)
ICE    = (202, 220, 252)
INK    = (29, 29, 31)
MUTE   = (134, 134, 139)
HAIR   = (214, 214, 219)
WHITE  = (255, 255, 255)
OFFW   = (245, 245, 247)
GOLD_D = (107, 78, 30)
GOLD_M = (156, 122, 52)
GOLD_L = (233, 186, 103)
CREAM  = (251, 243, 231)
PEACH  = (252, 231, 214)
GREEN  = (27, 122, 61)
AMBER  = (181, 115, 42)
SAFF   = (217, 123, 58)

def canvas(w, h, bg=None):
    """w,h in final pixels. Returns (img, draw) at supersampled size."""
    im = Image.new('RGBA', (int(w*SS), int(h*SS)), (bg or (0,0,0,0)))
    return im, ImageDraw.Draw(im)

def finish(im, w, h):
    return im.resize((int(w), int(h)), Image.LANCZOS)

def S(v):
    return int(round(v*SS))

# ---------- gradients ----------
def lerp(a, b, t):
    return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(len(a)))

def vgrad(size, c1, c2):
    w, h = size
    im = Image.new('RGB', (1, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        d.point((0, y), lerp(c1, c2, y/max(1, h-1)))
    return im.resize((w, h), Image.BILINEAR).convert('RGBA')

def dgrad(size, c1, c2, bias=0.5):
    """diagonal gradient"""
    w, h = size
    small = Image.new('RGB', (64, 64))
    px = small.load()
    for y in range(64):
        for x in range(64):
            t = (x/63)*bias + (y/63)*(1-bias)
            px[x, y] = lerp(c1, c2, min(1, max(0, t)))
    return small.resize((w, h), Image.BICUBIC).convert('RGBA')

def rgrad(size, c1, c2, cx=0.5, cy=0.35):
    w, h = size
    small = Image.new('RGB', (96, 96))
    px = small.load()
    maxd = math.hypot(max(cx, 1-cx), max(cy, 1-cy))
    for y in range(96):
        for x in range(96):
            d = math.hypot(x/95-cx, y/95-cy)/maxd
            px[x, y] = lerp(c1, c2, min(1, d))
    return small.resize((w, h), Image.BICUBIC).convert('RGBA')

# ---------- shapes with real soft shadows ----------
def rr_mask(size, radius):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0]-1, size[1]-1], radius=radius, fill=255)
    return m

def shadow(im, box, radius, blur=18, offset=(0, 8), opacity=60, color=(15, 20, 45)):
    """Paint a soft drop shadow for a rounded rect onto im (supersampled coords)."""
    x0, y0, x1, y1 = box
    w, h = int(x1-x0), int(y1-y0)
    pad = blur*3
    lay = Image.new('RGBA', (w+pad*2, h+pad*2), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(
        [pad, pad, pad+w, pad+h], radius=radius, fill=color+(opacity,))
    lay = lay.filter(ImageFilter.GaussianBlur(blur))
    im.alpha_composite(lay, (int(x0)-pad+offset[0], int(y0)-pad+offset[1]))

def paste_rr(im, src, box, radius):
    """Paste src image into a rounded-rect region of im."""
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1-x0, y1-y0
    s = src.resize((w, h), Image.LANCZOS).convert('RGBA')
    s.putalpha(rr_mask((w, h), radius))
    im.alpha_composite(s, (x0, y0))

def card(im, box, radius, fill=None, grad=None, border=None, bw=2,
         sh=True, blur=18, offset=(0, 8), opacity=55):
    x0, y0, x1, y1 = [int(v) for v in box]
    if sh:
        shadow(im, box, radius, blur, offset, opacity)
    w, h = x1-x0, y1-y0
    if grad is not None:
        paste_rr(im, grad, box, radius)
    elif fill is not None:
        lay = Image.new('RGBA', (w, h), fill+(255,) if len(fill) == 3 else fill)
        lay.putalpha(rr_mask((w, h), radius))
        im.alpha_composite(lay, (x0, y0))
    if border:
        ImageDraw.Draw(im).rounded_rectangle([x0, y0, x1-1, y1-1], radius=radius,
                                             outline=border, width=bw)

# ---------- text ----------
def text(d, xy, s, font, fill, anchor='la', spacing=None, max_w=None, line_h=None):
    if max_w is None:
        d.text(xy, s, font=font, fill=fill, anchor=anchor)
        return xy[1] + (line_h or font.size*1.3)
    lines = wrap(s, font, max_w)
    y = xy[1]
    lh = line_h or font.size*1.35
    for ln in lines:
        d.text((xy[0], y), ln, font=font, fill=fill, anchor=anchor)
        y += lh
    return y

def wrap(s, font, max_w):
    out = []
    for para in s.split('\n'):
        words, cur = para.split(' '), ''
        for w in words:
            t = (cur+' '+w).strip()
            if font.getlength(t) <= max_w or not cur:
                cur = t
            else:
                out.append(cur); cur = w
        out.append(cur)
    return out

def tw(d, font, s):
    return font.getlength(s)

# ---------- device frames ----------
def smartphone(w, h, screen_render):
    """Returns a final-size RGBA image of a phone with screen_render(img,draw,box) drawn in."""
    im, d = canvas(w, h)
    W, H = S(w), S(h)
    pad = S(w*0.055)
    # outer body with soft shadow
    body = [pad*0.4, pad*0.4, W-pad*0.4, H-pad*0.4]
    shadow(im, body, radius=S(w*0.115), blur=S(6), offset=(0, S(5)), opacity=70)
    # metallic frame gradient
    frame = dgrad((int(body[2]-body[0]), int(body[3]-body[1])), (58, 58, 64), (22, 22, 26), 0.7)
    paste_rr(im, frame, body, S(w*0.115))
    # inner bezel
    bz = S(w*0.022)
    inner = [body[0]+bz, body[1]+bz, body[2]-bz, body[3]-bz]
    ImageDraw.Draw(im).rounded_rectangle(inner, radius=S(w*0.098), fill=(8, 8, 10, 255))
    # screen
    sp = S(w*0.012)
    scr = [inner[0]+sp, inner[1]+sp, inner[2]-sp, inner[3]-sp]
    sw_, sh_ = int(scr[2]-scr[0]), int(scr[3]-scr[1])
    sim = Image.new('RGBA', (sw_, sh_), (255, 255, 255, 255))
    sd = ImageDraw.Draw(sim)
    screen_render(sim, sd, (sw_, sh_))
    sim.putalpha(rr_mask((sw_, sh_), S(w*0.088)))
    im.alpha_composite(sim, (int(scr[0]), int(scr[1])))
    # notch / speaker
    nw, nh = S(w*0.30), S(w*0.028)
    nx = (W-nw)//2
    ImageDraw.Draw(im).rounded_rectangle([nx, scr[1]+S(w*0.022), nx+nw, scr[1]+S(w*0.022)+nh],
                                         radius=nh//2, fill=(18, 18, 22, 255))
    # screen glass highlight
    gl = Image.new('RGBA', (sw_, sh_), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    gd.polygon([(0, 0), (sw_*0.62, 0), (0, sh_*0.5)], fill=(255, 255, 255, 16))
    gl.putalpha(ImageChops_mul(gl.split()[3], rr_mask((sw_, sh_), S(w*0.088))))
    im.alpha_composite(gl, (int(scr[0]), int(scr[1])))
    # side buttons
    bx = body[2]
    ImageDraw.Draw(im).rounded_rectangle([bx-S(1), H*0.30, bx+S(2), H*0.30+S(h*0.055)],
                                         radius=S(2), fill=(70, 70, 76, 255))
    return finish(im, w, h)

def ImageChops_mul(a, b):
    from PIL import ImageChops
    return ImageChops.multiply(a, b)

def feature_phone(w, h, screen_render):
    """Realistic candybar phone: LCD + physical keypad."""
    im, d = canvas(w, h)
    W, H = S(w), S(h)
    body = [S(w*0.03), S(w*0.02), W-S(w*0.03), H-S(w*0.02)]
    shadow(im, body, radius=S(w*0.13), blur=S(6), offset=(0, S(5)), opacity=70)
    frame = dgrad((int(body[2]-body[0]), int(body[3]-body[1])), (62, 62, 70), (26, 26, 32), 0.65)
    paste_rr(im, frame, body, S(w*0.13))
    dd = ImageDraw.Draw(im)
    # earpiece
    ew = S(w*0.30)
    dd.rounded_rectangle([(W-ew)//2, body[1]+S(w*0.055), (W+ew)//2, body[1]+S(w*0.055)+S(w*0.022)],
                         radius=S(w*0.011), fill=(16, 16, 18, 255))
    # LCD
    lx0, lx1 = body[0]+S(w*0.085), body[2]-S(w*0.085)
    ly0 = body[1]+S(w*0.115)
    ly1 = ly0 + int((body[3]-body[1])*0.40)
    dd.rounded_rectangle([lx0-S(3), ly0-S(3), lx1+S(3), ly1+S(3)], radius=S(w*0.02), fill=(14, 18, 12, 255))
    lw, lh = int(lx1-lx0), int(ly1-ly0)
    lcd = vgrad((lw, lh), (216, 226, 208), (196, 208, 187))
    ld = ImageDraw.Draw(lcd)
    screen_render(lcd, ld, (lw, lh))
    im.alpha_composite(lcd, (int(lx0), int(ly0)))
    # soft keys + d-pad
    sky = ly1 + S(w*0.07)
    kwid = int((lx1-lx0)*0.30)
    for sx in (lx0, lx1-kwid):
        dd.rounded_rectangle([sx, sky, sx+kwid, sky+S(w*0.05)], radius=S(w*0.02), fill=(74, 74, 82, 255))
    cxm = (lx0+lx1)//2
    dd.ellipse([cxm-S(w*0.075), sky-S(w*0.012), cxm+S(w*0.075), sky+S(w*0.062)], fill=(84, 84, 92, 255))
    dd.ellipse([cxm-S(w*0.035), sky+S(w*0.005), cxm+S(w*0.035), sky+S(w*0.045)], fill=(56, 56, 64, 255))
    # keypad
    kt = sky + S(w*0.105)
    kb = body[3] - S(w*0.055)
    cols, rows = 3, 4
    gx, gy = S(w*0.030), S(w*0.022)
    kw = (lx1-lx0-(cols-1)*gx)/cols
    kh = (kb-kt-(rows-1)*gy)/rows
    labels = [('1', ''), ('2', 'ABC'), ('3', 'DEF'), ('4', 'GHI'), ('5', 'JKL'), ('6', 'MNO'),
              ('7', 'PQRS'), ('8', 'TUV'), ('9', 'WXYZ'), ('\u2731', ''), ('0', '+'), ('#', '')]
    fd = F('sans-b', w*0.052)
    fs = F('sans', w*0.026)
    i = 0
    for r in range(rows):
        for c in range(cols):
            kx = lx0 + c*(kw+gx)
            ky = kt + r*(kh+gy)
            key = dgrad((int(kw), int(kh)), (78, 78, 86), (44, 44, 52), 0.4)
            paste_rr(im, key, [kx, ky, kx+kw, ky+kh], int(kh*0.30))
            ImageDraw.Draw(im).rounded_rectangle([kx, ky, kx+kw, ky+kh], radius=int(kh*0.30),
                                                 outline=(96, 96, 104, 120), width=S(1))
            dg, sg = labels[i]; i += 1
            ddd = ImageDraw.Draw(im)
            if sg:
                ddd.text((kx+kw/2, ky+kh*0.34), dg, font=fd, fill=(242, 242, 245), anchor='mm')
                ddd.text((kx+kw/2, ky+kh*0.72), sg, font=fs, fill=(176, 176, 184), anchor='mm')
            else:
                ddd.text((kx+kw/2, ky+kh*0.50), dg, font=fd, fill=(242, 242, 245), anchor='mm')
    return finish(im, w, h)

def tablet(w, h, screen_render):
    """Merchant POS tablet, landscape."""
    im, d = canvas(w, h)
    W, H = S(w), S(h)
    body = [S(w*0.012), S(w*0.012), W-S(w*0.012), H-S(w*0.012)]
    shadow(im, body, radius=S(w*0.035), blur=S(6), offset=(0, S(5)), opacity=70)
    frame = dgrad((int(body[2]-body[0]), int(body[3]-body[1])), (54, 54, 62), (24, 24, 30), 0.7)
    paste_rr(im, frame, body, S(w*0.035))
    bz = S(w*0.016)
    scr = [body[0]+bz, body[1]+bz, body[2]-bz, body[3]-bz]
    sw_, sh_ = int(scr[2]-scr[0]), int(scr[3]-scr[1])
    sim = Image.new('RGBA', (sw_, sh_), (255, 255, 255, 255))
    sd = ImageDraw.Draw(sim)
    screen_render(sim, sd, (sw_, sh_))
    sim.putalpha(rr_mask((sw_, sh_), S(w*0.022)))
    im.alpha_composite(sim, (int(scr[0]), int(scr[1])))
    gl = Image.new('RGBA', (sw_, sh_), (0, 0, 0, 0))
    ImageDraw.Draw(gl).polygon([(0, 0), (sw_*0.5, 0), (0, sh_*0.62)], fill=(255, 255, 255, 14))
    gl.putalpha(ImageChops_mul(gl.split()[3], rr_mask((sw_, sh_), S(w*0.022))))
    im.alpha_composite(gl, (int(scr[0]), int(scr[1])))
    return finish(im, w, h)
