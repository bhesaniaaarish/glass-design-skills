"""One self-contained web page from the same content: responsive words, drawings as SVG, light and dark, and an edit mode (type, drag, save)."""
import base64, html, io, json, math, os, re
import numpy as np
from content import tokens
from pixels import BOX, jpeg, picture, resize
from base import at_page
from pptx import Presentation
from base import HERE, BRANDS
from deck import facts
from kit import tw
from scene import Reader, flatten
K = 100; r1 = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.') if '.' in f'{v:.1f}' else f'{v:.1f}'; esc = lambda t: html.escape(str(t), True)
try: import brotli; WOFF = 'woff2'
except ImportError: WOFF = 'woff'                              # the packing the standard library can do
HEAD = ('Title', 'Reading', 'Document', 'Basis', 'Page', 'Page scale', 'Page now', 'Footer band')


class Svg:
    """Shapes to SVG, with every gradient and shadow defined once."""
    def __init__(s, pre): s.pre, s.defs, s.ids = pre, [], {}
    def ref(s, key, make):
        if key not in s.ids: s.ids[key] = f'{s.pre}{len(s.ids)}'; s.defs.append(make(s.ids[key]))
        return s.ids[key]
    def paint(s, f, w, h):
        if not f: return 'none', 1
        if f[0] == 'solid': return '#' + f[1], f[2]
        if len(f) > 3:
            x, y = f[3]; R = math.hypot(max(x, 1 - x) * w, max(y, 1 - y) * h) or 1; p = (round(x, 3), round(y, 3), round(R / max(w, .001), 3), round(R / max(h, .001), 3)); stops = ''.join(f'<stop offset="{q[0]:g}" stop-color="#{q[1]}"' + (f' stop-opacity="{q[2]:g}"' if q[2] < 1 else '') + '/>' for q in f[1])
            return 'url(#' + s.ref(('r', p, tuple(f[1])), lambda i: f'<radialGradient id="{i}" cx="0" cy="0" r="1" gradientTransform="translate({p[0]} {p[1]}) scale({p[2]} {p[3]})">{stops}</radialGradient>') + ')', 1
        a = math.radians(f[2]); c, z = math.cos(a), math.sin(a); L = abs(w * c) + abs(h * z); p = [(.5 - L * c / 2 / w), (.5 - L * z / 2 / h), (.5 + L * c / 2 / w), (.5 + L * z / 2 / h)]; p = tuple(round(v, 3) for v in p)
        return (f'url(#' + str(s.ref(("g", p, tuple(f[1])), lambda i: f"<linearGradient id=\"{i}\" x1=\"{p[0]}\" y1=\"{p[1]}\" x2=\"{p[2]}\" y2=\"{p[3]}\">" + "".join(f"<stop offset=\"{q[0]:g}\" stop-color=\"#{q[1]}\"" + (f" stop-opacity=\"{q[2]:g}\"" if q[2] < 1 else "") + "/>" for q in f[1]) + "</linearGradient>")) + f')'), 1
    def path(s, paths): return ''.join(c[0] + ' '.join(r1(v * K) for v in c[1:]) for p in paths for c in p)
    def pen(s, l): return '' if not l else f' stroke="#{l["c"]}" stroke-width="{r1(l["w"] / 72 * K)}"' + (f' stroke-opacity="{l["a"]:.2g}"' if l['a'] < 1 else '') + (f' stroke-dasharray="{"5 4" if l["dash"] == "dash" else "2 2.4"}"' if l['dash'] else '') + ' stroke-linejoin="round" stroke-linecap="round"'
    def shape(s, it, back):
        if not (it['fill'] or it['line'] or it['bg']): return ''
        f, a = s.paint(it['fill'], it['w'], it['h']) if not it['bg'] else (back(it), 1); fl = ''
        if it['shadow']: q = it['shadow']; fl = (f' filter="url(#' + str(s.ref(("s", round(q["blur"], 2), round(q["dy"], 2), q["c"], round(q["a"], 2)), lambda i: (f"<filter id=\"{i}\" x=\"-30%\" y=\"-30%\" width=\"160%\" height=\"180%\"><feDropShadow dx=\"0\" dy=\"" + str(r1(q["dy"] * K)) + f"\" stdDeviation=\"" + str(r1(q["blur"] * K / 2.4)) + f"\" flood-color=\"#" + str(q["c"]) + f"\" flood-opacity=\"" + format(q["a"], '.2g') + f"\"/></filter>"))) + f')"')
        if it['soft']: fl = (f' filter="url(#' + str(s.ref(("b", round(it["soft"], 2)), lambda i: (f"<filter id=\"{i}\" x=\"-80%\" y=\"-80%\" width=\"260%\" height=\"260%\"><feGaussianBlur stdDeviation=\"" + str(r1(it["soft"] * K / 2)) + f"\"/></filter>"))) + f')"')
        tr = f' transform="translate({r1(it["x"] * K)} {r1(it["y"] * K)})' + (f' rotate({it["rot"]:.0f} {r1(it["w"] * K / 2)} {r1(it["h"] * K / 2)})' if it['rot'] else '') + '"'
        return f'<path d="{s.path(it["paths"])}"{tr} fill="{f}"' + (f' fill-opacity="{a:.2g}"' if a < 1 else '') + (' fill-rule="evenodd"' if len(it['paths'][0]) > 24 or len(it['paths']) > 1 else '') + s.pen(it['line']) + fl + (f' data-id="{it["id"]}"' if it.get('id') else '') + '/>'
    def wire(s, it):
        l = it['line']; m = ''
        if l['head']: m = (f' marker-end="url(#' + str(s.ref(("m", l["c"], round(l["a"], 1)), lambda i: (f"<marker id=\"{i}\" viewBox=\"0 0 10 10\" refX=\"8.6\" refY=\"5\" markerWidth=\"" + str(4.6 if l["w"] > 1.5 else 6.5) + f"\" markerHeight=\"" + str(4.6 if l["w"] > 1.5 else 6.5) + f"\" orient=\"auto-start-reverse\"><path d=\"M0 1L9 5L0 9Z\" fill=\"#" + str(l["c"]) + f"\"/></marker>"))) + f')"')
        d = 'M' + 'L'.join(f'{r1(x * K)} {r1(y * K)}' for x, y in it['pts']); e = f' data-a="{it["a"][0]},{it["a"][1]}" data-b="{it["b"][0]},{it["b"][1]}"' if it['a'] and it['b'] else ''; return f'<path class="wire" d="{d}" fill="none"{s.pen(l)}{m}{e}/>'


def words(it, bx, by, bw, u):
    """Words sit over the drawing as real, selectable text."""
    if not it['text']: return ''
    x, y, w, h = it['x'], it['y'], it['w'], it['h']; l, t, r, b = it['ins']; J = {'l': 'left', 'ctr': 'center', 'r': 'right'}; out = ''
    for p in it['text']:
        rs = ''
        for q in p['runs']: st = f'color:#{q["c"]};font-size:{q["sz"]:g}em' + (';font-weight:700' if q['b'] else '') + (f';opacity:{q["a"]:.2g}' if q['a'] < 1 else '') + (f';letter-spacing:{q["spc"] / q["sz"]:.3f}em' if q['spc'] else ''); rs += f'<span class="{q["f"][0]}" style="{st}">{esc(q["t"])}</span>'
        out += f'<p style="text-align:{J[p["al"]]};line-height:{1.2 * p["line"]:.2f}' + (f';margin-bottom:{p["after"]:g}em' if p['after'] else '') + f'">{rs}</p>'
    al = it['text'][0]['al']; cls = 'w' + ('' if it['wrap'] else ' n ' + al[0]) + ' ' + it['anchor'][0]
    return f'<div class="{cls}" data-g="{it["g"] if it["g"] is not None else ""}" style="left:{(x + l - bx) / bw * 100:.2f}%;top:calc({(y + t - by):.3f}*var(--i));width:{max(.02, w - l - r) / bw * 100:.2f}%;height:calc({max(.02, h - t - b):.3f}*var(--i))">{out}</div>'


def figure(pg, sv, back, keep=None, drop=HEAD, label=''):
    """One drawing: SVG shapes below, words above, both cut to the part of the page that is used."""
    it = [q for q in pg['items'] if not q['name'].startswith('Wallpaper') and q['name'] not in drop and not q['name'].startswith(('Side fact', 'Brand line')) and not (q['y'] > 6.95 and (q['k'] == 'pic' or q['name'].startswith('Logo plaque'))) and (keep is None or keep(q, pg))]; vis = [q for q in it if q['k'] != 'shape' or q['fill'] or q['bg'] or q['line'] or q['text']]
    if not vis: return ''
    x0, y0 = min(q['x'] for q in vis) - .16, min(q['y'] for q in vis) - .16; x1, y1 = max(q['x'] + q['w'] for q in vis) + .16, max(q['y'] + q['h'] for q in vis) + .34; x0, x1 = max(x0, .30), min(x1, 13.03); bw, bh = x1 - x0, y1 - y0; body = ''; cur = 'none'; tx = ''
    for q in it:
        g = q['g']
        if g != cur: body += ('</g>' if cur != 'none' else '') + f'<g data-g="{g if g is not None else ""}">'; cur = g
        if q['k'] == 'wire': body += sv.wire(q)
        elif q['k'] == 'shape': body += sv.shape(q, back); tx += words(q, x0, y0, bw, 1)
        elif q['k'] == 'pic': body += f'<image x="{r1(q["x"] * K)}" y="{r1(q["y"] * K)}" width="{r1(q["w"] * K)}" height="{r1(q["h"] * K)}" href="data:{q["type"]};base64,{base64.b64encode(q["blob"]).decode()}"/>'
    body += '</g>'
    return f'<div class="scroll" tabindex="0" role="region" aria-label="{esc(label)}"><div class="fig" style="--w:{bw:.3f};aspect-ratio:{bw:.3f}/{bh:.3f}"><svg viewBox="{r1(x0 * K)} {r1(y0 * K)} {r1(bw * K)} {r1(bh * K)}" aria-hidden="true">{body}</svg>{tx}</div></div>'
def full(pg, sv, back):
    """The whole slide in its own size, for paper."""
    body = tx = ''
    for q in pg['items']:
        if q['k'] == 'wire': body += sv.wire(q)
        elif q['k'] == 'shape': body += sv.shape(q, back) if not q.get('box') else ''; tx += words(q, 0, 0, 13.333, 1)
        elif q['k'] == 'pic': body += f'<image x="{r1(q["x"] * K)}" y="{r1(q["y"] * K)}" width="{r1(q["w"] * K)}" height="{r1(q["h"] * K)}" href="data:{q["type"]};base64,{base64.b64encode(q["blob"]).decode()}"/>'
    return f'<div class="fig" style="--w:13.333;aspect-ratio:13.333/7.5"><svg viewBox="0 0 {r1(13.333 * K)} {r1(7.5 * K)}">{body}</svg>{tx}</div>'
def night(m, P, walls):
    """The dark page: white and pale blue words on the ground, dark words on the white glass."""
    return f'[data-mode={m}]{{--ink:#FFFFFF;--soft:#DFE8FA;--acc:color-mix(in srgb,#{P["accent2"]},#fff 58%);--hi:#FFB673;--navy:#{P["accent1"]};--good:#86E3AE;--deep:color-mix(in srgb,#{P["accent1"]},#05080F 45%);--paper:color-mix(in srgb,#{P["accent1"]},#05080F 52%);--tint:rgba(6,10,20,.55);--rule:rgba(255,255,255,.22);--sheet:rgba(255,255,255,.95);--sink:#{P["dk1"]};--srule:rgba(20,28,60,.14);--front:url({walls.get(0, "")});--back:url({walls.get(1, walls.get(0, ""))});color-scheme:{m}}}'
def own_light(k, m, P, wall): return f'[data-mode={m}] .own{k}{{--ink:#{P["dk1"]};--soft:#{P["dk2"]};--acc:#{P["accent1"]};--hi:#{P["accent3"]};--navy:#{P["accent1"]};--good:#{P["accent6"]};--deep:#FFFFFF;--paper:#{P["lt2"]};--tint:rgba(255,255,255,.86);--rule:rgba(20,28,44,.16);--sheet:var(--tint);--sink:var(--ink);--srule:var(--rule);--front:url({wall});color-scheme:light}}'
def table(it):
    cell = lambda c, t: f'<{t}{" class=r" if c["text"] and c["text"][0]["al"] == "r" else ""}{" class=hot" if c["fill"] else ""}>' + '<br>'.join(''.join(f'<span class="{q["f"][0]}" style="color:#{q["c"]};font-size:{q["sz"] / 13:.2f}em;font-weight:{700 if q["b"] else 400}">{esc(q["t"])}</span>' for q in p['runs']) for p in c['text'] or []) + f'</{t}>'
    return '<div class="scroll" tabindex="0" role="region" aria-label="Table"><table class="glass"><thead><tr>' + ''.join(cell(c, 'th') for c in it['rows'][0]['cells']) + '</tr></thead><tbody>' + ''.join(f'<tr{" class=hot" if r["cells"][0]["fill"] else ""}>' + ''.join(cell(c, 'td') for c in r['cells']) + '</tr>' for r in it['rows'][1:]) + '</tbody></table></div>'


def fonts(chars):
    """Embed only the letters in use, so the page looks the same on every phone and computer."""
    from fontTools import subset; from fontTools.ttLib import TTFont; out = ''
    for fam, wt, ps in (('Opaline Text', 400, ('fonts/Carlito-Regular.ttf', '/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf')), ('Opaline Text', 700, ('fonts/Carlito-Bold.ttf', '/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf')), ('Opaline Light', 300, ('fonts/OpalineLight.ttf',))):
        p = next((q for q in (os.path.join(HERE, z) for z in ps) if os.path.exists(q)), None)
        if not p: continue
        f = TTFont(p); o = subset.Options(); o.flavor = WOFF; o.layout_features = ['kern', 'liga']; z = subset.Subsetter(o); z.populate(text=''.join(sorted(chars)) + 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,;:!?%+-\u2212()/&\'"'); z.subset(f); b = io.BytesIO(); f.flavor = WOFF; f.save(b); out += f'@font-face{{font-family:"{fam}";font-weight:{wt};font-display:swap;src:url(data:font/{WOFF};base64,{base64.b64encode(b.getvalue()).decode()}) format("{WOFF}")}}'
    return out


def prose(bl):
    """Ordinary writing on the web page."""
    b = lambda t: re.sub(r'`([^`]+)`', r'<code>\1</code>', re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', esc(t))); o = ''
    for q in bl:
        k = q['type']
        if k == 'h2': o += f'<h3 data-t>{b(q["text"])}</h3>'
        elif k == 'h3': o += f'<h4 data-t>{b(q["text"])}</h4>'
        elif k == 'quote': o += f'<blockquote data-t>{b(q["text"])}</blockquote>'
        elif k == 'status': o += f'<div class="box {esc(q.get("tone", "info"))}">' + (f'<strong data-t>{b(q["title"])}</strong><br>' if q.get('title') else '') + f'<span data-t>{b(q["text"])}</span></div>'
        elif k == 'image': o += f'<figure><img alt="{esc(q.get("caption", ""))}" src="data:image/{"png" if q["path"].lower().endswith("png") else "jpeg"};base64,{base64.b64encode(open(q["path"], "rb").read()).decode()}"><figcaption data-t>{b(q.get("caption", ""))}</figcaption></figure>'
        elif k in ('text', 'note'): o += f'<p{" class=box" if k == "note" else ""} data-t>{b(q["text"])}</p>'
        elif k in ('list', 'steps'): g = 'ul' if k == 'list' else 'ol'; o += f'<{g}>' + ''.join(f'<li data-t>{b(t)}</li>' for t in q['items']) + f'</{g}>'
        elif k == 'table': o += '<div class="scroll" tabindex="0" role="region" aria-label="Table"><table><thead><tr>' + ''.join(f'<th>{b(c)}</th>' for c in q['cols']) + '</tr></thead><tbody>' + ''.join(f'<tr{" class=hot" if i == q.get("focus") else ""}>' + ''.join(f'<td>{b(c)}</td>' for c in r) + '</tr>' for i, r in enumerate(q['rows'])) + '</tbody></table></div>'
        elif k == 'code': o += '<figure class="code">' + (f'<figcaption><strong>{b(q["title"])}</strong> {esc(q.get("lang", ""))}</figcaption>' if q.get('title') else '') + '<pre tabindex="0"><code>' + '\n'.join(''.join(f'<span style="color:#{c}">{esc(v)}</span>' for v, c in tokens(l)) for l in q['text'].split('\n')) + '</code></pre></figure>'
    return f'<div class="prose">{o}</div>'


def front(S):
    """Document control as plain tables, so it reads on a phone."""
    o = [dict(type='table', cols=['Document', S['title']], rows=[[a, b] for a, b in S['slides'][0].get('control', []) if not a.startswith('Review')])]
    if S['reviewers']: o += [dict(type='h2', text='Reviewers'), dict(type='table', cols=['Name', 'Role', 'Date'], rows=[[q['name'], q['role'], q['date']] for q in S['reviewers']])]
    if S['history']: o += [dict(type='h2', text='What changed'), dict(type='table', cols=['Version', 'Date', 'Author', 'Change'], rows=S['history'])]
    if S['summary']: o += [dict(type='h2', text='In short')] + [dict(type='text', text=t) for t in ([S['summary']] if isinstance(S['summary'], str) else S['summary'])]
    return o
def build(spec, decks, out, mode='dark'):
    """decks: {'dark': (pptx path, theme), 'light': (...)}. Both are drawn, so the reader can switch."""
    R = {}; chars = set(json.dumps(spec, ensure_ascii=False)); full = spec; spec = dict(spec, slides=[q for q in spec['slides'] if q['page'] != 'text']); full = dict(full, slides=[q for q in full['slides'] if q['page'] != 'contents']); secs = [''] * len(spec['slides']); css = ''
    for m, (p, T) in decks.items():
        prs = Presentation(p); sv = Svg(m[0]); own = lambda s, t: (lambda rd: flatten(rd.page(s), t['scheme'][rd.map['tx1']]))(Reader(t)); pages = [own(s, at_page(T, i)) for i, s in enumerate(prs.slides, 1)]; walls = {}
        for k, (sl, pg) in enumerate(zip(spec['slides'], pages)):
            w = next(q for q in pg['items'] if q['name'].startswith('Wallpaper')); im = picture(w['blob']); sm = resize(im, (64, 36), BOX)[..., ::-1]
            def back(it, sm=sm): a = sm[max(0, int(it['y'] / 7.5 * 36)):max(1, math.ceil((it['y'] + it['h']) / 7.5 * 36)), max(0, int(it['x'] / 13.333 * 64)):max(1, math.ceil((it['x'] + it['w']) / 13.333 * 64))]; b, g, r = a.reshape(-1, 3).mean(0); return f'#{int(r):02X}{int(g):02X}{int(b):02X}'
            t_ = at_page(T, k + 1)
            if t_ is not T:          # a page in a look of its own keeps it, in both modes
                css += night(f'own{k}-{m}', t_['scheme'], {0: 'data:image/jpeg;base64,' + base64.b64encode(jpeg(resize(im, (1280, 720), BOX), 80)).decode()}).replace(f'[data-mode=own{k}-{m}]', f'[data-mode={m}] .own{k + 1}').replace('color-scheme:' + f'own{k}-{m}', 'color-scheme:dark') if t_.get('night') else own_light(k + 1, m, t_['scheme'], 'data:image/jpeg;base64,' + base64.b64encode(jpeg(resize(im, (1280, 720), BOX), 80)).decode())
            if k in (0, 1): walls[k] = 'data:image/jpeg;base64,' + base64.b64encode(jpeg(resize(im, (1600, 900), BOX), 82)).decode()
            if k == 0 and sl['page'] == 'cover' and not sl['points'] and not sl.get('picture'):   # the lines fade out behind the large title
                from light import field, seed_of; L = T['direction']; em = max(tw(q, 72, True) for q in re.sub(r'\*\*', '', sl['title']).split('\n')); walls[0] = 'data:image/jpeg;base64,' + base64.b64encode(jpeg(field(1600, 900, L['pal'], seed_of(f'{L["seed"]}|1'), L['light'], f'last:{min(.62, .045 + em * .080):.3f}:2.0', 'left'), 84)).decode()
            kind = sl['page']; tb = [q for q in pg['items'] if q['k'] == 'table']; al = re.sub(r'\*\*|\n', ' ', sl['title']).strip()
            if kind == 'cover' and sl.get('picture') and not sl['points']: import mimetypes; fig = f'<img class="hero" alt="{esc(sl.get("alt", al))}" src="data:{mimetypes.guess_type(sl["picture"])[0] or "image/png"};base64,{base64.b64encode(open(sl["picture"], "rb").read()).decode()}">'
            elif kind == 'cover' and not sl['points']: fig = ''
            elif kind == 'cover': fig = figure(pg, sv, back, lambda q, g: q['g'] is not None and g['groups'][q['g']]['name'] == 'Card', label=sl.get('card', ''))
            elif tb: fig = table(tb[0])
            elif kind == 'moment': fig = figure(pg, sv, back, drop=HEAD + ('Big number',), label=al)
            else: fig = figure(pg, sv, back, label=al)
            if facts(sl) and m == mode: secs[k] += '<dl class="facts">' + ''.join(f'<div><dd data-t>{esc(v)}</dd><dt data-t>{esc(t)}</dt></div>' for v, t in facts(sl)) + '</dl>'
            secs[k] += f'<div class="only-{m}">{fig}</div>'
        P = T['scheme']; D = T['dark']; N = T.get('night'); css += night(m, P, walls) if N else f'[data-mode={m}]{{--ink:#{P["lt1"] if D else P["dk1"]};--soft:#{P["lt2"] if D else P["dk2"]};--acc:#{P["accent1"]};--hi:#{P["accent3"]};--navy:#{P["accent1"]};--good:#{P["accent6"]};--deep:#{P["dk2"] if D else "FFFFFF"};--paper:#{P["dk1"] if D else P["lt2"]};--tint:{"rgba(12,16,24,.72)" if D else "rgba(255,255,255,.86)"};--rule:{"rgba(255,255,255,.18)" if D else "rgba(20,28,44,.16)"};--sheet:var(--tint);--sink:var(--ink);--srule:var(--rule);--front:url({walls.get(0, "")});--back:url({walls.get(1, walls.get(0, ""))});color-scheme:{m}}}'; R[m] = f'<svg class="defs" width="0" height="0" aria-hidden="true"><defs>{"".join(sv.defs)}</defs></svg>'
    title = lambda t: re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', esc(t).replace('\n', '<br>')); body = ''; nav = ''
    it = iter(s for s, q in zip(secs, spec['slides']) if q['page'] != 'contents'); secs = [prose(q['blocks']) if q['page'] == 'text' else next(it) for q in full['slides']]; secs = [prose(front(full)) if q['page'] == 'control' else f'<p class="count" aria-hidden="true">{q["no"]}</p>' if q['page'] == 'section' else s for s, q in zip(secs, full['slides'])]
    for k, sl in enumerate(full['slides']):
        i = f'p{k + 1}'; nm = re.sub(r'\*\*', '', sl['title']).replace('\n', ' ')
        if sl['page'] == 'cover': body += f'<section id="{i}" class="front{"" if sl["points"] or sl.get("picture") else " bare"}"><div class="lead"><h1 data-t>{title(sl["title"])}</h1>' + (f'<p data-t>{esc(sl["lead"])}</p>' if sl['lead'] else '<p></p>') + '<dl>' + ''.join(f'<div><dt data-t>{esc(a)}</dt><dd data-t>{esc(b)}</dd></div>' for a, b in sl['control']) + f'</dl></div>{secs[k]}</section>'
        elif sl['page'] == 'section': body += f'<section id="{i}" class="open">{secs[k]}<h2 data-t>{title(sl["title"])}</h2>' + (f'<p class="read" data-t>{esc(sl["lead"])}</p>' if sl.get('lead') else '') + '</section>'
        else: body += f'<section id="{i}"' + (f' class="own own{k + 1}"' if sl.get('look') else '') + f'><h2 data-t>{title(sl["title"])}</h2>' + (f'<p class="read" data-t>{esc(sl["lead"])}</p>' if sl.get('lead') else '') + secs[k] + (f'<p class="note" data-t>{esc(sl["note"])}</p>' if sl.get('note') else '') + '</section>'
        nav += f'<li><a href="#{i}">{esc(nm)}</a></li>'
    t = open(os.path.join(HERE, 'page.html'), encoding='utf8').read(); B = decks[mode][1].get('brand'); lg = ''
    if B:
        pic = lambda f, c: f'<img class="logo {c}" alt="{esc(B["name"])}" src="data:image/png;base64,{base64.b64encode(open(os.path.join(B["dir"], f), "rb").read()).decode()}">'; lg = pic(B['logo'], 'only-light' if B.get('logo_dark') else '') + (pic(B['logo_dark'], 'bare only-dark') if B.get('logo_dark') else '')
    for a, b in dict(TITLE=esc(spec['title']), AUTHOR=esc(spec.get('author', '')), MODE=mode, FONTS=fonts(chars), CSS=css, DEFS=''.join(R.values()), NAV=nav, BODY=body, LOGO=lg, FOOT=(f'<footer class="foot"><p>{esc(B["notice"])}</p><p><strong>{esc(B["copyright"].format(year=__import__("datetime").date.today().year))}</strong></p></footer>' if B and B.get('notice') else ''), BOTH='' if len(decks) > 1 else 'hidden').items(): t = t.replace('{{' + a + '}}', b)
    open(out, 'w', encoding='utf8').write(t); return out
