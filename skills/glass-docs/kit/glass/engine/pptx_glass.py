#!/usr/bin/env python3
"""Glass Family native PowerPoint engine (native glass deck type).

Only the soft colour glow is a picture (one generated background per slide, no stock imagery).
Every glass card, sheen, sphere, link, glyph, chevron orb, table and text box is a native,
named PowerPoint shape that can be moved, recoloured and edited by hand.

Usage:
  python3 pptx_glass.py spec.json out.pptx [--theme pearl] [--brand neutral|<your brand key>]
  python3 pptx_glass.py --demo out.pptx --theme saffron-dawn

Spec: {"theme": "pearl", "brand": "neutral", "footer": "Presented by ...", "slides": [ {"layout": "cover", ...}, ... ]}
Layouts: cover, section, cards, compare, bento, metrics, process, timeline, table, statement, closing.
"""
import json, math, os, sys, random
from xml.sax.saxutils import escape
from PIL import Image
import numpy as np
from pptx import Presentation
from pptx.util import Emu
from pptx.oxml import parse_xml
from pptx.dml.color import RGBColor
from pptx.util import Pt

HERE = os.path.dirname(os.path.abspath(__file__))
EMU = 914400
SW, SH = int(13.333 * EMU), int(7.5 * EMU)
NS = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
X = lambda s: escape(str(s), {'"': '&quot;'})
IN = lambda v: int(v * EMU)


def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def shade(h, f):
    r, g, b = hx(h)
    m = (lambda v: max(0, min(255, round(v * (1 + f))))) if f < 0 else (lambda v: max(0, min(255, round(v + (255 - v) * f))))
    return '%02X%02X%02X' % (m(r), m(g), m(b))
def mix(a, b, t):
    A, B = hx(a), hx(b); return '%02X%02X%02X' % tuple(round(A[i] + (B[i] - A[i]) * t) for i in range(3))


def lum(h):
    c = [v / 255 for v in hx(h)]; c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def contrast(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True); return (x + 0.05) / (y + 0.05)
def readable(c, bg='F2F4F9', need=5.0):
    """Darken an accent until small text in it reads on a light tinted glass background."""
    k = 0.0
    while contrast(shade(c, -k) if k else c, bg) < need and k < 0.9: k += 0.05
    return shade(c, -k) if k else c

def load_theme(tid, path=None):
    db = json.load(open(path or os.path.join(HERE, '..', 'themes.json')))
    for t in db['themes']:
        if t['id'] == tid: return t, db
    raise SystemExit('unknown theme %s; one of %s' % (tid, ', '.join(t['id'] for t in db['themes'])))


class Tokens:
    """Deck tokens derived from a Glass Family theme."""
    def __init__(self, t, brand):
        self.t, self.brand, self.dark = t, brand, t['mode'] == 'dark'
        P = t['pal']; self.a1, self.a2, self.a3 = P['a1'], P['a2'], P['a3']
        if self.dark:
            tx = t['text']; self.title, self.second, self.body, self.muted, self.kicker = tx['title'], tx['second'], tx['body'], tx['label'], tx['accent']
            self.ink = tx['title']; self.base = t['canvas'][2]
        else:
            d = t['doc']; self.title, self.second, self.body, self.muted, self.kicker = d['title1'], readable(d['title2'], 'E6EAF2', 5.2), '3D4656', '4A5266', readable(d['num'], 'EAEEF5', 5.0)
            self.ink = '17213A'; self.base = P['base']
        self.shadow = t['glass'].get('shadow', '1B2A5E')
        self.font = 'Calibri'
        # glass tints: (top colour, bottom colour)
        if self.dark:
            g = t['glass']['tint']
            self.tints = {'white': (shade(g, 0.18), g), 'a1': (mix(g, self.a1, 0.35), g), 'a2': (mix(g, self.a2, 0.35), g), 'a3': (mix(g, self.a3, 0.35), g), 'navy': (shade(g, -0.2), shade(g, -0.45)), 'light': ('FFFFFF', 'F2F5FB')}
        else:
            self.tints = {'white': ('FFFFFF', 'FFFFFF'), 'a1': (mix('FFFFFF', self.a1, 0.05), mix('FFFFFF', self.a1, 0.16)), 'a2': (mix('FFFFFF', self.a2, 0.05), mix('FFFFFF', self.a2, 0.16)), 'a3': (mix('FFFFFF', self.a3, 0.05), mix('FFFFFF', self.a3, 0.18)), 'navy': ('34509E', '1B2A5E'), 'light': ('FFFFFF', 'F2F5FB')}
        self.note_line = {k: mix('FFFFFF', c, 0.3) for k, c in (('a1', self.a1), ('a2', self.a2), ('a3', self.a3))}


# ---------------- background: soft colour glow only ----------------
def glow_bg(T, out, orbs, size=(2667, 1500)):
    W, H = size; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if T.dark:
        c = T.t['canvas']; base = np.zeros((H, W, 3), np.float32)
        tt = np.clip((xx / W * 0.3 + yy / H * 0.7), 0, 1)[..., None]
        stops = [np.array(hx(s), np.float32) for s in c]
        seg = np.clip(tt * 3, 0, 2.999); i = seg.astype(int); f = seg - i
        lo = np.stack([stops[k] for k in range(3)])[i[..., 0]]; hi = np.stack([stops[k + 1] for k in range(3)])[i[..., 0]]
        a = lo + (hi - lo) * f
    else:
        a = np.ones((H, W, 3), np.float32) * np.array(hx(T.base), np.float32)
    for cx, cy, r, col, s in orbs:
        cx, cy, r = cx * W, cy * H, r * W
        m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)) * 2.2)[..., None] * s
        a = a * (1 - m) + np.array(hx(col), np.float32) * m
    if T.dark:  # vignette
        v = np.clip(((xx / W - 0.5) ** 2 + (yy / H - 0.45) ** 2) * 1.6, 0, 1)[..., None] * 0.45
        a = a * (1 - v) + np.array(hx(T.t['field']['vignette']), np.float32) * v
    a = a + np.random.default_rng(7).normal(0, 1.6, a.shape[:2])[..., None]  # fine grain against banding
    Image.fromarray(a.clip(0, 255).astype('uint8')).save(out, quality=92)
    return out


def default_orbs(T, k, kind):
    """Glow orbs per slide from the theme glows, varied by slide index; quieter behind dense content."""
    g = T.t['field']['glows']; rnd = random.Random(k * 7919 + len(kind))
    quiet = 0.75 if kind in ('table', 'compare', 'timeline') else 1.0
    orbs = []
    for j, (x, y, r, c, a) in enumerate(g[:4]):
        jx = min(0.95, max(0.05, x + rnd.uniform(-0.12, 0.12))); jy = min(0.95, max(0.08, y * 0.85 + rnd.uniform(-0.1, 0.1)))
        orbs.append((jx, jy, 0.16 + r * 0.25, c, min(0.55, a * (1.5 if not T.dark else 1.1)) * quiet))
    return orbs


# ---------------- slide builder ----------------
class S:
    def __init__(self, deck, T):
        self.d, self.T = deck, T
        self.slide = deck.slides.add_slide(deck.slide_layouts[6])
        self.tree = self.slide.shapes._spTree; self.id = 50; self.n = 0

    def add(self, xml):
        self.tree.append(parse_xml(xml.replace('<p:sp>', f'<p:sp {NS}>', 1).replace('<p:cxnSp>', f'<p:cxnSp {NS}>', 1)))

    def background(self, path):
        pic = self.slide.shapes.add_picture(path, 0, 0, SW, SH); pic.name = 'Background glow'
        self.tree.remove(pic._element); self.tree.insert(2, pic._element)

    # --- xml helpers
    @staticmethod
    def gs(pos, c, a=None): return f'<a:gs pos="{pos}"><a:srgbClr val="{c}">' + (f'<a:alpha val="{a}"/>' if a is not None else '') + '</a:srgbClr></a:gs>'
    def lin(self, stops, ang=5400000): return '<a:gradFill rotWithShape="1"><a:gsLst>' + ''.join(self.gs(*s) for s in stops) + f'</a:gsLst><a:lin ang="{ang}" scaled="0"/></a:gradFill>'
    @staticmethod
    def solid(c, a=None): return f'<a:solidFill><a:srgbClr val="{c}">' + (f'<a:alpha val="{a}"/>' if a is not None else '') + '</a:srgbClr></a:solidFill>'
    @staticmethod
    def ln(c=None, w=12700, a=None, dash=None):
        if c is None: return '<a:ln><a:noFill/></a:ln>'
        return f'<a:ln w="{w}">' + S.solid(c, a) + (f'<a:prstDash val="{dash}"/>' if dash else '') + '</a:ln>'
    def shadow(self, blur=254000, dist=63500, a=16000, c=None):
        return f'<a:effectLst><a:outerShdw blurRad="{blur}" dist="{dist}" dir="5400000" algn="t" rotWithShape="0"><a:srgbClr val="{c or self.T.shadow}"><a:alpha val="{a}"/></a:srgbClr></a:outerShdw></a:effectLst>'
    @staticmethod
    def glow(c, rad=38100, a=35000): return f'<a:effectLst><a:glow rad="{rad}"><a:srgbClr val="{c}"><a:alpha val="{a}"/></a:srgbClr></a:glow></a:effectLst>'

    def run(self, t, sz, c=None, b=False, i=False, spc=None, font=None):
        f = font or self.T.font
        return f'<a:r><a:rPr lang="en-IN" sz="{int(sz * 100)}" b="{1 if b else 0}" i="{1 if i else 0}" dirty="0"' + (f' spc="{spc}"' if spc else '') + f'>{self.solid(c or self.T.body)}<a:latin typeface="{f}"/><a:cs typeface="{f}"/></a:rPr><a:t>{X(t)}</a:t></a:r>'
    def para(self, runs, algn='l', sz=12, after=0, line=None):
        rs = runs if isinstance(runs, str) else ''.join(runs)
        return f'<a:p><a:pPr algn="{algn}">' + (f'<a:lnSpc><a:spcPct val="{line}"/></a:lnSpc>' if line else '') + f'<a:spcAft><a:spcPts val="{int(after * 100)}"/></a:spcAft></a:pPr>{rs}<a:endParaRPr lang="en-IN" sz="{int(sz * 100)}" dirty="0"/></a:p>'
    def rich(self, text, sz, c=None, bc=None, algn='l', after=0):
        """'**bold**' markup to runs."""
        parts = str(text).split('**'); rs = [self.run(p, sz, (bc or self.T.ink) if k % 2 else c, b=bool(k % 2)) for k, p in enumerate(parts) if p]
        return self.para(rs, algn, sz, after)

    def sp(self, name, x, y, w, h, geom='rect', fill='<a:noFill/>', line=None, effect='', paras=None, anchor='t', ins=(0, 0, 0, 0), adj=None, txbox=False, rot=0, flipH=False, adj2=None):
        self.id += 1; self.n += 1
        av = (f'<a:gd name="adj" fmla="val {adj}"/>' if adj is not None else '') + (f'<a:gd name="adj2" fmla="val {adj2}"/>' if adj2 is not None else '')
        if adj is not None and adj2 is not None: av = f'<a:gd name="adj1" fmla="val {adj}"/><a:gd name="adj2" fmla="val {adj2}"/>'
        body = ''.join(paras) if paras else '<a:p><a:endParaRPr lang="en-IN" sz="1000" dirty="0"/></a:p>'
        l, t, r, b = ins
        xf = f'<a:xfrm' + (f' rot="{int(rot * 60000)}"' if rot else '') + (' flipH="1"' if flipH else '') + f'><a:off x="{int(x)}" y="{int(y)}"/><a:ext cx="{max(1, int(w))}" cy="{max(1, int(h))}"/></a:xfrm>'
        self.add(f'<p:sp><p:nvSpPr><p:cNvPr id="{self.id}" name="{X(name)}"/><p:cNvSpPr{" txBox=\"1\"" if txbox else ""}/><p:nvPr/></p:nvSpPr><p:spPr>{xf}<a:prstGeom prst="{geom}"><a:avLst>{av}</a:avLst></a:prstGeom>{fill}{line if line is not None else self.ln()}{effect}</p:spPr><p:txBody><a:bodyPr wrap="square" lIns="{l}" tIns="{t}" rIns="{r}" bIns="{b}" rtlCol="0" anchor="{anchor}"><a:noAutofit/></a:bodyPr><a:lstStyle/>{body}</p:txBody></p:sp>')

    def text(self, name, x, y, w, h, paras, anchor='t'):
        self.sp(name, x, y, w, h, paras=paras if isinstance(paras, list) else [paras], anchor=anchor, txbox=True)

    def cxn(self, name, x1, y1, x2, y2, c, w=15875, dash=None, glow=True, head=False):
        self.id += 1
        fh, fv = x2 < x1, y2 < y1; x, y = min(x1, x2), min(y1, y2)
        eff = self.glow(c) if glow else ''
        tail = '<a:tailEnd type="triangle" w="med" len="med"/>' if head else ''
        self.add(f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{self.id}" name="{X(name)}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr><a:xfrm{" flipH=\"1\"" if fh else ""}{" flipV=\"1\"" if fv else ""}><a:off x="{int(x)}" y="{int(y)}"/><a:ext cx="{max(1, int(abs(x2 - x1)))}" cy="{max(1, int(abs(y2 - y1)))}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:ln w="{w}">{self.solid(c)}' + (f'<a:prstDash val="{dash}"/>' if dash else '') + f'<a:round/>{tail}</a:ln>{eff}</p:spPr></p:cxnSp>')

    # --- glass components
    def glass(self, name, x, y, w, h, tint='white', a0=None, a1=None, adj=9000, paras=None, anchor='t', ins=(0, 0, 0, 0), sh=True, line=None, sheen=True):
        T = self.T; c0, c1 = T.tints[tint]
        if a0 is None: a0, a1 = (78000, 62000) if T.dark and tint != 'light' else (82000, 50000)
        edge = line or self.ln('FFFFFF', 15875, 90000 if not T.dark else 38000)
        self.sp(name, x, y, w, h, 'roundRect', self.lin([(0, c0, a0), (100000, c1, a1)]), edge, self.shadow(a=16000 if not T.dark else 45000) if sh else '', paras, anchor, ins, adj)
        if sheen:
            self.sp(name + ' sheen', x + w * 0.04, y + h * 0.012, w * 0.92, min(h * 0.22, 365760), 'roundRect', self.lin([(0, 'FFFFFF', 55000 if not T.dark else 12000), (100000, 'FFFFFF', 0)]), self.ln(), adj=50000)

    def sphere(self, name, cx, cy, d, color, hl=True, sh=True):
        c0, c1, c2 = shade(color, 0.78), color, shade(color, -0.55)
        f = '<a:gradFill rotWithShape="1"><a:gsLst>' + self.gs(0, c0) + self.gs(45000, c1) + self.gs(100000, c2) + '</a:gsLst><a:path path="circle"><a:fillToRect l="30000" t="22000" r="70000" b="78000"/></a:path></a:gradFill>'
        self.sp(name, cx - d / 2, cy - d / 2, d, d, 'ellipse', f, self.ln(), self.shadow(int(d * 0.18), int(d * 0.06), 22000) if sh else '')
        if hl:
            hw, hh = d * 0.52, d * 0.26
            self.sp(name + ' highlight', cx - hw / 2, cy - d * 0.43, hw, hh, 'ellipse', self.lin([(0, 'FFFFFF', 75000), (100000, 'FFFFFF', 0)]), self.ln())

    def chev_orb(self, name, cx, cy, d, color=None):
        self.sphere(name, cx, cy, d, color or (self.T.t['orb'][0]))
        cw = d * 0.36; self.sp(name + ' chevron', cx - cw * 0.4, cy - cw * 0.5, cw, cw, 'chevron', self.solid('FFFFFF'), adj=50000)

    def glyph(self, kind, cx, cy, d, name, col='FFFFFF'):
        W, F, L = col, self.solid(col), self.ln(col, 15875)
        if kind == 'identity':
            w, h = d * 0.56, d * 0.40
            self.sp(name + ' card', cx - w / 2, cy - h / 2, w, h, 'roundRect', '<a:noFill/>', L, adj=18000); r = h * 0.42
            self.sp(name + ' head', cx - w / 2 + w * 0.12, cy - r / 2 - h * 0.06, r, r, 'ellipse', F)
            self.sp(name + ' line1', cx - w / 2 + w * 0.52, cy - h * 0.16, w * 0.36, h * 0.10, 'rect', F)
            self.sp(name + ' line2', cx - w / 2 + w * 0.52, cy + h * 0.08, w * 0.26, h * 0.10, 'rect', F)
        elif kind == 'data':
            w, h = d * 0.42, d * 0.52
            for k in range(3): self.sp(f'{name} disk{k}', cx - w / 2, cy - h / 2 + k * h * 0.27, w, h * 0.46, 'can', F, self.ln(shade(self.T.t['orb'][1], -0.2), 6350), adj=30000)
        elif kind == 'asset':
            w = d * 0.54; self.sp(name + ' token', cx - w / 2, cy - w * 0.46, w, w * 0.92, 'hexagon', '<a:noFill/>', self.ln(col, 19050), adj=28000)
            w2 = w * 0.46; self.sp(name + ' core', cx - w2 / 2, cy - w2 * 0.46, w2, w2 * 0.92, 'hexagon', F, adj=28000)
        elif kind == 'bank':
            w = d * 0.56; self.sp(name + ' roof', cx - w / 2, cy - w * 0.42, w, w * 0.26, 'triangle', F)
            for k in range(3): self.sp(f'{name} pillar{k}', cx - w * 0.36 + k * w * 0.3, cy - w * 0.12, w * 0.12, w * 0.36, 'rect', F)
            self.sp(name + ' base', cx - w / 2, cy + w * 0.27, w, w * 0.1, 'rect', F)
        elif kind == 'phone':
            w, h = d * 0.32, d * 0.56; self.sp(name + ' body', cx - w / 2, cy - h / 2, w, h, 'roundRect', '<a:noFill/>', self.ln(col, 19050), adj=22000)
            self.sp(name + ' dot', cx - w * 0.1, cy + h * 0.32, w * 0.2, w * 0.2, 'ellipse', F)
        elif kind == 'doc':
            w, h = d * 0.42, d * 0.54; self.sp(name + ' page', cx - w / 2, cy - h / 2, w, h, 'foldedCorner', '<a:noFill/>', L, adj=26000)
            for k in range(3): self.sp(f'{name} line{k}', cx - w * 0.3, cy - h * 0.22 + k * h * 0.18, w * (0.6 - 0.15 * (k == 2)), h * 0.07, 'rect', F)
        elif kind == 'user':
            r = d * 0.22; self.sp(name + ' head', cx - r / 2, cy - d * 0.27, r, r, 'ellipse', F)
            self.sp(name + ' body', cx - d * 0.2, cy + d * 0.0, d * 0.4, d * 0.24, 'round2SameRect', F, adj=50000)
        elif kind == 'lock':
            w = d * 0.44; self.sp(name + ' shackle', cx - w * 0.34, cy - w * 0.62, w * 0.68, w * 0.8, 'blockArc', F, adj=10800000, adj2=18000)
            self.sp(name + ' body', cx - w / 2, cy - w * 0.12, w, w * 0.72, 'roundRect', F, adj=16000)
        elif kind == 'chart':
            w = d * 0.5
            for k, v in enumerate((0.45, 0.75, 1.0)): self.sp(f'{name} bar{k}', cx - w / 2 + k * w * 0.36, cy + w * 0.4 - w * 0.8 * v, w * 0.26, w * 0.8 * v, 'roundRect', F, adj=20000)
        elif kind == 'clock':
            w = d * 0.54; self.sp(name + ' face', cx - w / 2, cy - w / 2, w, w, 'ellipse', '<a:noFill/>', self.ln(col, 19050))
            self.sp(name + ' hand1', cx - w * 0.04, cy - w * 0.32, w * 0.08, w * 0.34, 'rect', F)
            self.sp(name + ' hand2', cx - w * 0.02, cy - w * 0.04, w * 0.3, w * 0.08, 'rect', F)
        elif kind == 'network':
            R = d * 0.24; pts = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
            for i in range(6): self.cxn(f'{name} l{i}', *pts[i], *pts[(i + 1) % 6], col, 9525, glow=False)
            for i, (px, py) in enumerate(pts): self.sp(f'{name} n{i}', px - d * 0.05, py - d * 0.05, d * 0.1, d * 0.1, 'ellipse', F)
        elif kind == 'shield':
            w = d * 0.46; self.sp(name + ' shield', cx - w / 2, cy - w * 0.55, w, w * 1.1, 'flowChartOffpageConnector', '<a:noFill/>', self.ln(col, 19050))
            self.sp(name + ' core', cx - w * 0.16, cy - w * 0.25, w * 0.32, w * 0.4, 'flowChartOffpageConnector', F)
        else:
            self.sp(name + ' dot', cx - d * 0.12, cy - d * 0.12, d * 0.24, d * 0.24, 'ellipse', F)

    def icon_sphere(self, name, cx, cy, d, kind, color=None):
        self.sphere(name, cx, cy, d, color or self.T.t['orb'][1] if not self.T.dark else (color or self.T.a1)); self.glyph(kind, cx, cy + d * 0.03, d, name + ' glyph')


# ---------------- layouts ----------------
X0, CW = IN(0.6), SW - IN(1.2)

def header(s, sl, k, total):
    T = s.T
    if sl.get('kicker'): s.text('Kicker', X0, IN(0.42), CW, IN(0.3), [s.para([s.run(sl['kicker'].upper(), 11, T.kicker, b=True, spc=200)], sz=11)])
    s.text('Title', X0, IN(0.68), CW, IN(0.75), [s.para([s.run(sl['title'], 28, T.title, b=True)], sz=28)])
    s.sp('Title rule', X0, IN(1.42), IN(1.1), IN(0.05), 'roundRect', s.lin([(0, T.a1), (100000, T.a3)], 0), adj=50000)

def footer(s, sl, k, total, band=None):
    T = s.T
    if band:
        lab, line = band
        s.glass('Key band', X0, IN(6.35), CW, IN(0.62), 'navy' if not T.dark else 'a1', a0=96000, a1=92000, adj=22000, anchor='ctr', ins=(IN(0.3), 0, IN(0.3), 0),
                paras=[s.para([s.run(lab.upper() + '    ', 10, 'F6B27A' if not T.dark else T.kicker, b=True, spc=200)] + [s.run(t, 13, 'FFFFFF', b=bool(j % 2)) for j, t in enumerate(str(line).split('**')) if t], sz=13)],
                line=s.ln('FFFFFF', 12700, 45000), sheen=False)
    s.text('Page number', SW - IN(1.2), IN(7.08), IN(0.6), IN(0.25), [s.para([s.run(str(k), 9, T.muted)], 'r', 9)])
    if s.d._foot: s.text('Footer', X0, IN(7.08), IN(8), IN(0.25), [s.para([s.run(s.d._foot, 9, T.muted)], sz=9)])
    BP = s.d._brand or {}
    if BP.get('bar'):
        tc = BP['bar'] if not T.dark else BP.get('barDark', BP['bar']); x = X0
        for f, c in zip((0.62, 0.2, 0.18), tc): s.sp('Brand bar', x, IN(7.38), IN(1.3) * f, IN(0.03), 'rect', s.solid(c)); x += IN(1.3) * f


def brand_logo(s, x, y, w):
    B = s.d._brand
    if not B or not B.get('logo'): return False
    T = s.T; dark = T.dark
    f = B.get('logoDark') if dark and B.get('darkLogoOn') == 'direct' else B.get('logo')
    path = os.path.join(HERE, '..', 'brands', f)
    im = Image.open(path); h = int(w * im.size[1] / im.size[0])
    if (dark and B.get('darkLogoOn') == 'plaque') or im.mode not in ('RGBA', 'LA'):  # a logo with a white field always sits on a white glass plaque
        s.glass('Logo plaque', x - IN(0.18), y - IN(0.14), w + IN(0.36), h + IN(0.28), 'light', a0=97000, a1=93000, adj=18000, sheen=False)
    pic = s.slide.shapes.add_picture(path, x, y, w, h); pic.name = (B.get('short') or 'Brand') + ' logo'
    return True

def L_cover(s, sl, k, total):
    T = s.T
    if not brand_logo(s, X0 + IN(0.2), IN(0.5), IN(1.9)) and sl.get('logo'): s.text('Logo placeholder', X0 + IN(0.28), IN(0.6), IN(2.4), IN(0.5), [s.para([s.run(sl['logo'], 11, T.muted, i=True)], sz=11)])
    s.glass('Cover panel', X0, IN(1.55), IN(7.6), IN(4.4), 'white', adj=6000)
    s.sp('Cover accent', X0 + IN(0.5), IN(2.05), IN(0.08), IN(1.4), 'roundRect', s.lin([(0, T.a1), (100000, T.a3)]), adj=50000)
    if sl.get('kicker'): s.text('Cover kicker', X0 + IN(0.8), IN(2.0), IN(6.5), IN(0.3), [s.para([s.run(sl['kicker'].upper(), 12, T.kicker, b=True, spc=250)], sz=12)])
    s.text('Cover title', X0 + IN(0.8), IN(2.35), IN(6.6), IN(1.6), [s.para([s.run(sl['title'], 44, T.title, b=True)], sz=44, line=100000)], 'b')
    if sl.get('subtitle'): s.text('Cover subtitle', X0 + IN(0.8), IN(3.98), IN(6.5), IN(0.8), [s.para([s.run(sl['subtitle'], 18, T.second)], sz=18)])
    ctl = [(k, sl[f]) for k, f in (('Author', 'author'), ('Reviewed by', 'reviewers'), ('Presented by', 'presenter'), ('Date', 'date')) if sl.get(f)]
    for j, (k, v) in enumerate(ctl[:3]):
        s.text(f'Cover control {k}', X0 + IN(0.8), IN(4.95) + j * IN(0.3), IN(6.5), IN(0.3), [s.para([s.run(k + '   ', 11, T.muted), s.run(', '.join(v) if isinstance(v, list) else v, 11, T.ink if not T.dark else T.title, b=True)], sz=11)])
    # meaningful cover visual: the network of trust (nodes and links), native shapes
    cx, cy, R = IN(10.35), IN(3.75), IN(1.55); cols = [T.a1, T.a2, T.a3] * 2
    pts = [(cx + R * math.cos(math.radians(a)), cy + R * 0.92 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    for i in range(6):
        for j in range(i + 1, 6): s.cxn(f'Cover link {i}-{j}', *pts[i], *pts[j], mix(cols[i], 'FFFFFF', 0.35), 9525)
    for i, (px, py) in enumerate(pts): s.sphere(f'Cover node {i}', px, py, IN(0.46 if i % 2 else 0.56), cols[i])
    s.icon_sphere('Cover hub', cx, cy, IN(1.0), sl.get('glyph', 'network'), T.t['orb'][0])

def L_section(s, sl, k, total):
    T = s.T
    s.glass('Section panel', X0, IN(1.9), IN(8.2), IN(3.4), 'white', adj=7000)
    s.text('Section number', X0 + IN(0.45), IN(2.2), IN(2.2), IN(2.4), [s.para([s.run(sl.get('num', '01'), 96, T.kicker, font='Calibri Light')], sz=96)], 'ctr')
    s.sp('Section rule', X0 + IN(2.75), IN(2.55), IN(0.05), IN(2.1), 'rect', s.lin([(0, T.a1), (100000, T.a3)]))
    s.text('Section title', X0 + IN(3.05), IN(2.45), IN(4.9), IN(1.4), [s.para([s.run(sl['title'], 34, T.title, b=True)], sz=34, line=90000)], 'b')
    if sl.get('sub'): s.text('Section sub', X0 + IN(3.05), IN(3.95), IN(4.9), IN(1.0), [s.para([s.run(sl['sub'], 15, T.body)], sz=15)])
    items = sl.get('items', [])
    for j, it in enumerate(items[:5]):
        y = IN(1.95) + j * IN(0.68)
        s.sphere(f'Agenda dot {j}', IN(9.6), y + IN(0.3), IN(0.34), [T.a1, T.a2, T.a3][j % 3])
        s.text(f'Agenda item {j}', IN(9.95), y + IN(0.12), IN(2.8), IN(0.4), [s.para([s.run(it, 14, T.ink if not T.dark else T.title)], sz=14)])

def L_cards(s, sl, k, total):
    T = s.T; cards = sl['cards'][:4]; n = len(cards); gap = IN(0.32 if sl.get('arrows') else 0.25)
    cw = (CW - (n - 1) * gap) / n; y0, ch = IN(1.75), IN(4.35); ins = IN(0.28)
    for j, c in enumerate(cards):
        x = X0 + j * (cw + gap); cx = x + cw / 2
        if c.get('featured'):  # featured treatment: exterior glow and gradient ring
            s.sp(f'Card {j + 1} glow', x - IN(0.04), y0 - IN(0.04), cw + IN(0.08), ch + IN(0.08), 'roundRect', s.solid(T.a1, 8000), s.ln(), s.glow(T.a1, 101600, 30000), adj=7000)
        ring = ('<a:ln w="22225"><a:gradFill><a:gsLst>' + s.gs(0, T.a1) + s.gs(50000, 'FFFFFF', 80000) + s.gs(100000, T.a3) + '</a:gsLst><a:lin ang="2700000" scaled="0"/></a:gradFill></a:ln>') if c.get('featured') else None
        s.glass(f'Card {j + 1}', x, y0, cw, ch, c.get('tint', 'white'), adj=7000, line=ring)
        if c.get('glyph'): s.icon_sphere(f'Card {j + 1} icon', cx, y0 + IN(0.8), IN(0.85), c['glyph'], c.get('color'))
        ty = y0 + IN(1.45 if c.get('glyph') else 0.35)
        if c.get('tag'): s.text(f'Card {j + 1} tag', x + ins, ty, cw - 2 * ins, IN(0.24), [s.para([s.run(c['tag'].upper(), 9, readable(T.kicker, mix('FFFFFF', T.a1, 0.22), 5.0) if (c.get('tint') or c.get('featured')) and not T.dark else T.kicker, b=True, spc=200)], 'ctr' if c.get('glyph') else 'l', 9)])
        s.text(f'Card {j + 1} title', x + ins, ty + IN(0.26), cw - 2 * ins, IN(0.42), [s.para([s.run(c['title'], 19, T.title, b=True)], 'ctr' if c.get('glyph') else 'l', 19)])
        s.text(f'Card {j + 1} text', x + ins, ty + IN(0.74), cw - 2 * ins, IN(1.1), [s.rich(c.get('text', ''), 12.5, T.body, algn='ctr' if c.get('glyph') else 'l')])
        if c.get('note'):
            tn = c.get('note_tint', 'a1')
            s.glass(f'Card {j + 1} note', x + ins - IN(0.05), y0 + ch - IN(0.85), cw - 2 * ins + IN(0.1), IN(0.6), tn, a0=90000, a1=75000, adj=22000, sh=False, line=s.ln(T.note_line.get(tn, 'C2D2F2'), 9525), anchor='ctr', ins=(IN(0.15), IN(0.05), IN(0.15), IN(0.05)),
                    paras=[s.para([s.run(c['note'], 11, readable({'a1': T.a1, 'a2': T.a2, 'a3': T.a3}.get(tn, T.a1), mix('FFFFFF', {'a1': T.a1, 'a2': T.a2, 'a3': T.a3}.get(tn, T.a1), 0.25), 5.0) if not T.dark else T.title, b=True)], 'ctr', 11)], sheen=False)
    if sl.get('arrows'):
        for j in range(n - 1): s.chev_orb(f'Arrow {j + 1}', X0 + (j + 1) * cw + j * gap + gap / 2, y0 + IN(0.8), IN(0.44))

def L_compare(s, sl, k, total):
    T = s.T; rows = sl['rows'][:4]; c1x, c1w = X0, IN(2.4); c2x = X0 + IN(2.6); c3x = X0 + IN(7.05); c2w = c3x - c2x - IN(0.62); c3w = X0 + CW - c3x
    s.text('Left head', c2x + IN(0.05), IN(1.72), c2w, IN(0.25), [s.para([s.run(sl.get('left', 'TODAY').upper(), 10, T.kicker if T.dark else readable(T.a3, 'EEF1F7', 5.0), b=True, spc=200)], sz=10)])
    s.text('Right head', c3x + IN(0.05), IN(1.72), c3w, IN(0.25), [s.para([s.run(sl.get('right', 'WITH THE NEW MODEL').upper(), 10, T.kicker if T.dark else readable(T.a1, 'EEF1F7', 5.0), b=True, spc=200)], sz=10)])
    n = len(rows); rg = IN(0.15); rh = min(IN(1.16), (IN(4.25) - (n - 1) * rg) / n); ry = IN(2.05)
    for j, r in enumerate(rows):
        y = ry + j * (rh + rg)
        s.glass(f'{r["label"]} pill', c1x, y, c1w, rh, 'navy', a0=96000, a1=92000, adj=16000, anchor='ctr', ins=(IN(0.95), IN(0.1), IN(0.1), IN(0.1)),
                paras=[s.para([s.run(r['label'], 17, 'FFFFFF', b=True)], sz=17)] + ([s.para([s.run(r['sub'], 11, 'C9D6F0')], sz=11)] if r.get('sub') else []), line=s.ln('FFFFFF', 12700, 45000), sheen=False)
        d = min(IN(0.62), rh * 0.62); s.sphere(f'{r["label"]} icon', c1x + IN(0.18) + d / 2, y + rh / 2, d, T.a1 if not T.dark else T.a2); s.glyph(r.get('glyph', 'dot'), c1x + IN(0.18) + d / 2, y + rh / 2 + d * 0.03, d, f'{r["label"]} glyph')
        s.glass(f'{r["label"]} left', c2x, y, c2w, rh, 'a3', a0=88000, a1=70000, adj=12000, anchor='ctr', ins=(IN(0.25), IN(0.1), IN(0.25), IN(0.1)), paras=[s.rich(r['left'], 12.5, T.body)])
        s.chev_orb(f'{r["label"]} arrow', c2x + c2w + IN(0.31), y + rh / 2, IN(0.42))
        s.glass(f'{r["label"]} right', c3x, y, c3w, rh, 'a1', a0=90000, a1=68000, adj=12000, anchor='ctr', ins=(IN(0.25), IN(0.1), IN(0.25), IN(0.1)), paras=[s.rich(r['right'], 12.5, T.ink if not T.dark else T.title)])

def L_bento(s, sl, k, total):
    T = s.T; g = IN(0.22); y0, H = IN(1.75), IN(4.35); hw = (CW - g) * 0.46; cw = (CW - g - hw - g) / 2; chh = (H - g) / 2
    h = sl['hero']; s.glass('Hero tile', X0, y0, hw, H, 'a1', adj=6000)
    s.icon_sphere('Hero icon', X0 + IN(0.75), y0 + IN(0.75), IN(0.8), h.get('glyph', 'network'))
    if h.get('value'): s.text('Hero value', X0 + IN(0.4), y0 + IN(1.35), hw - IN(0.8), IN(1.2), [s.para([s.run(h['value'], 54, T.kicker if T.dark else shade(T.a1, -0.3), b=True)], sz=54)])
    s.text('Hero title', X0 + IN(0.4), y0 + IN(2.55), hw - IN(0.8), IN(0.5), [s.para([s.run(h['title'], 22, T.title, b=True)], sz=22)])
    s.text('Hero text', X0 + IN(0.4), y0 + IN(3.1), hw - IN(0.8), IN(1.1), [s.rich(h.get('text', ''), 13, T.body)])
    for j, c in enumerate(sl['cells'][:4]):
        x = X0 + hw + g + (j % 2) * (cw + g); y = y0 + (j // 2) * (chh + g)
        s.glass(f'Cell {j + 1}', x, y, cw, chh, 'white', adj=9000)
        s.icon_sphere(f'Cell {j + 1} icon', x + IN(0.5), y + IN(0.5), IN(0.55), c.get('glyph', 'dot'), [T.a1, T.a2, T.a3, T.a1][j] if T.dark else None)
        s.text(f'Cell {j + 1} title', x + IN(0.95), y + IN(0.3), cw - IN(1.15), IN(0.45), [s.para([s.run(c['title'], 15, T.title, b=True)], sz=15)], 'ctr')
        s.text(f'Cell {j + 1} text', x + IN(0.3), y + IN(0.95), cw - IN(0.6), chh - IN(1.05), [s.rich(c.get('text', ''), 12, T.body)])

def L_metrics(s, sl, k, total):
    T = s.T; items = sl['items'][:4]; n = len(items); g = IN(0.25); cw = (CW - (n - 1) * g) / n
    for j, it in enumerate(items):
        x = X0 + j * (cw + g); col = [T.a1, T.a2, T.a3, T.a1][j]
        s.glass(f'Metric {j + 1}', x, IN(1.9), cw, IN(3.7), 'white', adj=8000)
        s.sp(f'Metric {j + 1} bar', x + IN(0.35), IN(2.25), IN(0.6), IN(0.07), 'roundRect', s.solid(col), adj=50000)
        s.text(f'Metric {j + 1} value', x + IN(0.3), IN(2.45), cw - IN(0.6), IN(1.2), [s.para([s.run(it['value'], 48, T.title if T.dark else shade(col, -0.3), b=True)], sz=48)], 'ctr')
        s.text(f'Metric {j + 1} label', x + IN(0.35), IN(3.7), cw - IN(0.7), IN(0.45), [s.para([s.run(it['label'], 15, T.title, b=True)], sz=15)])
        if it.get('note'): s.text(f'Metric {j + 1} note', x + IN(0.35), IN(4.2), cw - IN(0.7), IN(1.2), [s.rich(it['note'], 12, T.body)])

def L_process(s, sl, k, total):
    T = s.T; st = sl['steps'][:5]; n = len(st); g = IN(0.5); cw = (CW - (n - 1) * g) / n; y0 = IN(2.2)
    for j, c in enumerate(st):
        x = X0 + j * (cw + g); col = [T.a1, T.a2, T.a3][j % 3]
        s.glass(f'Step {j + 1}', x, y0, cw, IN(2.75), 'white', adj=8000)
        s.sphere(f'Step {j + 1} badge', x + cw / 2, y0, IN(0.62), shade(col, -0.5))
        s.text(f'Step {j + 1} number', x + cw / 2 - IN(0.31), y0 - IN(0.31), IN(0.62), IN(0.62), [s.para([s.run(str(j + 1), 18, 'FFFFFF', b=True)], 'ctr', 18)], 'ctr')
        s.text(f'Step {j + 1} title', x + IN(0.2), y0 + IN(0.55), cw - IN(0.4), IN(0.7), [s.para([s.run(c['title'], 15, T.title, b=True)], 'ctr', 15)])
        s.text(f'Step {j + 1} text', x + IN(0.2), y0 + IN(1.3), cw - IN(0.4), IN(1.9), [s.rich(c.get('text', ''), 13, T.body, algn='ctr')])
        if j < n - 1: s.chev_orb(f'Step arrow {j + 1}', x + cw + g / 2, y0 + IN(1.37), IN(0.4))

def L_timeline(s, sl, k, total):
    T = s.T; ev = sl['events'][:6]; n = len(ev); y = IN(3.6); x1, x2 = X0 + IN(0.4), X0 + CW - IN(0.4)
    s.sp('Timeline rail', x1, y - IN(0.03), x2 - x1, IN(0.06), 'roundRect', s.lin([(0, T.a1), (50000, T.a2), (100000, T.a3)], 0), adj=50000, effect=s.glow(T.a1, 50800, 30000))
    step = (x2 - x1) / max(1, n - 1); cw = min(IN(2.0), step * 0.92)
    for j, e in enumerate(ev):
        cx = x1 + j * step; up = j % 2 == 0; col = [T.a1, T.a2, T.a3][j % 3]
        s.sphere(f'Event {j + 1} node', cx, y, IN(0.36), col)
        cy = y - IN(1.85) if up else y + IN(0.45); bx = min(max(cx - cw / 2, X0), X0 + CW - cw)
        s.cxn(f'Event {j + 1} stem', cx, y + (-IN(0.18) if up else IN(0.18)), cx, cy + (IN(1.4) if up else 0), col, 9525, dash='dash', glow=False)
        s.glass(f'Event {j + 1} card', bx, cy, cw, IN(1.4), 'white', adj=10000)
        s.text(f'Event {j + 1} date', bx + IN(0.15), cy + IN(0.12), cw - IN(0.3), IN(0.3), [s.para([s.run(e['date'], 11, T.kicker if T.dark else readable(col, 'EEF1F7', 5.0), b=True, spc=100)], sz=11)])
        s.text(f'Event {j + 1} title', bx + IN(0.15), cy + IN(0.42), cw - IN(0.3), IN(0.9), [s.rich(e['title'], 13, T.ink if not T.dark else T.title)])

def L_table(s, sl, k, total):
    T = s.T; hd, rows = sl['head'], sl['rows']; nc = len(hd)
    s.glass('Table glass', X0 - IN(0.1), IN(1.7), CW + IN(0.2), IN(0.5) + IN(0.5) * len(rows) + IN(0.2), 'light' if T.dark else 'white', adj=4000)
    gf = s.slide.shapes.add_table(len(rows) + 1, nc, X0, IN(1.8), CW, IN(0.5) * (len(rows) + 1)); tb = gf.table; gf.name = 'Data table'
    widths = sl.get('widths') or [1] * nc; tot = sum(widths)
    for i, w in enumerate(widths): tb.columns[i].width = int(CW * w / tot)
    tblPr = gf._element.graphic.graphicData.tbl.tblPr; tblPr.set('firstRow', '1'); tblPr.set('bandRow', '0')
    for r in range(len(rows) + 1):
        for c in range(nc):
            cell = tb.cell(r, c); cell.margin_left = cell.margin_right = IN(0.12)
            txt = hd[c] if r == 0 else rows[r - 1][c]
            cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor.from_string('263779' if r == 0 else ('FFFFFF' if r % 2 else T.t['doc']['zebra']))
            tf = cell.text_frame; tf.text = ''; p = tf.paragraphs[0]
            parts = str(txt).split('**')
            for j, part in enumerate(parts):
                if not part: continue
                rr = p.add_run(); rr.text = part; rr.font.size = Pt(12 if r else 12); rr.font.bold = (r == 0) or bool(j % 2) or (c == 0 and sl.get('firstBold', True)); rr.font.name = T.font
                rr.font.color.rgb = RGBColor.from_string('FFFFFF' if r == 0 else '17213A')

def L_statement(s, sl, k, total):
    T = s.T
    s.glass('Statement glass', IN(1.6), IN(1.8), SW - IN(3.2), IN(3.6), 'white', adj=7000)
    s.sp('Statement accent', IN(2.1), IN(2.3), IN(0.08), IN(2.6), 'roundRect', s.lin([(0, T.a1), (100000, T.a3)]), adj=50000)
    s.text('Statement', IN(2.5), IN(2.2), SW - IN(4.6), IN(2.2), [s.para([s.run(sl['text'], 32, T.title, b=True)], sz=32, line=95000)], 'ctr')
    if sl.get('sub'): s.text('Statement sub', IN(2.5), IN(4.45), SW - IN(4.6), IN(0.7), [s.rich(sl['sub'], 15, T.body)])

def L_closing(s, sl, k, total):
    T = s.T
    s.glass('Closing glass', IN(2.4), IN(2.0), SW - IN(4.8), IN(3.2), 'white', adj=8000)
    s.text('Closing title', IN(2.8), IN(2.45), SW - IN(5.6), IN(1.0), [s.para([s.run(sl.get('title', 'Thank you'), 40, T.title, b=True)], 'ctr', 40)], 'ctr')
    lines = sl.get('lines', [])
    s.text('Closing lines', IN(2.8), IN(3.55), SW - IN(5.6), IN(1.4), [s.para([s.run(l, 15, T.body)], 'ctr', 15, after=4) for l in lines])

LAYOUTS = dict(cover=L_cover, section=L_section, cards=L_cards, compare=L_compare, bento=L_bento, metrics=L_metrics, process=L_process, timeline=L_timeline, table=L_table, statement=L_statement, closing=L_closing)
NO_HEADER = {'cover', 'section', 'statement', 'closing'}


def build(spec, out, theme=None, brand=None, workdir=None):
    t, db = load_theme(theme or spec.get('theme', 'pearl'))
    T = Tokens(t, brand or spec.get('brand', 'neutral'))
    prs = Presentation(); prs.slide_width, prs.slide_height = SW, SH
    bname = brand or spec.get('brand', 'neutral'); BP = json.load(open(os.path.join(HERE, '..', 'brands', 'brands.json'))).get(bname, {})
    prs._brand = BP; prs._foot = spec.get('footer') or BP.get('footer') or None
    wd = workdir or os.path.join(os.path.dirname(os.path.abspath(out)), '_glass_bg'); os.makedirs(wd, exist_ok=True)
    total = len(spec['slides'])
    for k, sl in enumerate(spec['slides'], 1):
        kind = sl['layout']; s = S(prs, T)
        s.background(glow_bg(T, os.path.join(wd, f'bg_{k:02d}.jpg'), sl.get('orbs') or default_orbs(T, k, kind)))
        if kind not in NO_HEADER: header(s, sl, k, total)
        LAYOUTS[kind](s, sl, k, total)
        footer(s, sl, k, total, band=(sl['band'][0], sl['band'][1]) if sl.get('band') else None)
        if sl.get('notes'): s.slide.notes_slide.notes_text_frame.text = sl['notes']
    prs.core_properties.keywords = f'glass:{t["id"]}'
    prs.core_properties.title = spec.get('title', spec['slides'][0].get('title', ''))
    prs.save(out); return out


DEMO = {"title": "Opaline product tour", "footer": "Opaline  ·  product tour", "slides": [
    {"layout": "cover", "kicker": "PRODUCT TOUR", "title": "Opaline in eleven slides", "subtitle": "Glass design skills for AI agents", "author": "Your Name", "reviewers": ["Contrast gate", "Layout gate"], "date": "December 2026", "glyph": "network"},
    {"layout": "section", "num": "01", "title": "What it makes", "sub": "One look on every surface", "items": ["Decks", "Documents", "Visuals", "Diagrams"]},
    {"layout": "cards", "kicker": "THE LOOP", "title": "Pick, build, check", "arrows": True, "band": ["Principle", "The agent does the design work; **you keep full editing rights**."], "cards": [{"tag": "STEP 1", "title": "Pick", "text": "A theme chosen by content, tone and purpose.", "note": "16 themes", "glyph": "chart"}, {"tag": "STEP 2", "title": "Build", "text": "Decks, documents, posters and diagrams.", "note": "17 surfaces", "glyph": "doc"}, {"tag": "STEP 3", "title": "Check", "text": "Contrast, layout and content gates.", "note": "Before anything ships", "glyph": "shield", "featured": True}]},
    {"layout": "bento", "kicker": "THE KIT", "title": "Everything in one glass family", "hero": {"glyph": "network", "value": "16", "title": "Glass themes", "text": "Ten light and six dark, each with its own glow, glass and type."}, "cells": [{"glyph": "doc", "title": "Word kit", "text": "Cover, contents, figures"}, {"glyph": "chart", "title": "Native decks", "text": "Every shape editable"}, {"glyph": "data", "title": "Workbooks", "text": "Styled tables and status"}, {"glyph": "lock", "title": "Your brand", "text": "Logo packs, neutral by default"}]},
    {"layout": "metrics", "kicker": "BY THE NUMBERS", "title": "Small kit, big range", "items": [{"value": "7", "label": "Skills", "note": "design, docs, research"}, {"value": "11", "label": "Deck layouts", "note": "all native shapes"}, {"value": "6", "label": "Hero scenes", "note": "generated, never stock"}, {"value": "0", "label": "Stock photos", "note": "by design"}]},
    {"layout": "process", "kicker": "HOW IT FEELS", "title": "From prompt to file", "steps": [{"title": "Install", "text": "One script sets up skills, fonts and runtime."}, {"title": "Ask", "text": "Plain words: a deck, a poster, a spec."}, {"title": "Review", "text": "Gates check contrast and layout."}, {"title": "Edit", "text": "Open the native file and keep going."}]},
    {"layout": "timeline", "kicker": "YOUR FIRST TEN MINUTES", "title": "Clone to first deck", "events": [{"date": "MIN 1", "title": "Clone the repo"}, {"date": "MIN 2", "title": "Run install.sh"}, {"date": "MIN 3", "title": "First glass deck"}, {"date": "MIN 5", "title": "First poster"}, {"date": "MIN 8", "title": "Add your brand"}]},
    {"layout": "compare", "kicker": "THE DIFFERENCE", "title": "Typical output versus Opaline", "left": "Typical AI output", "right": "With Opaline", "rows": [{"label": "Look", "sub": "first glance", "glyph": "asset", "left": "Flat template and a stock photo", "right": "Glass theme picked for the content"}, {"label": "Editing", "sub": "after export", "glyph": "doc", "left": "Pictures of text", "right": "Native **shapes and text**"}, {"label": "Quality", "sub": "before shipping", "glyph": "shield", "left": "Hope for the best", "right": "Contrast and layout **gates**"}]},
    {"layout": "table", "kicker": "SURFACES", "title": "Sizes ready to go", "head": ["Surface", "Size", "Good for"], "widths": [3, 2.4, 4], "rows": [["Poster", "A4 portrait", "Events and launches"], ["Certificate", "A4 landscape", "Awards and courses"], ["Social portrait", "1080 x 1350", "Carousels and posts"], ["LinkedIn banner", "1584 x 396", "Profile headers"], ["Video title", "1920 x 1080", "Episode cards"]]},
    {"layout": "statement", "text": "Design is a skill. Now your agent has it.", "sub": "Opaline, open source under MIT"},
    {"layout": "closing", "title": "Star it, fork it, make it yours", "lines": ["github.com/bhesaniaaarish/opaline-design-harness", "Made with Opaline"]}]}


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index('--' + k) + 1] if '--' + k in a else d
    if '--demo' in a:
        out = a[a.index('--demo') + 1]; print('built', build(DEMO, out, opt('theme', 'pearl'), opt('brand', 'neutral')))
    else:
        spec = json.load(open(a[0])); print('built', build(spec, a[1], opt('theme'), opt('brand')))
