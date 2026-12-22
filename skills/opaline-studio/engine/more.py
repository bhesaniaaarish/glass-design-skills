"""The smaller formats: SVG for drawing tools, Markdown for repositories, JPG and an animated GIF for posts."""
import base64, math, os, re
from base import at_page
from pptx import Presentation
from pixels import BOX, picture, resize
from scene import Reader, flatten
from kit import tw
import paper, web
from content import ICONS
K = web.K


def lines_of(it):
    """The words of a shape broken into lines the way the slide breaks them."""
    room = it['w'] - it['ins'][0] - it['ins'][2]; out = []
    for p in it['text']:
        L, x = [[]], 0
        for q in p['runs']:
            for v in re.findall(r'\S+\s*|\s+', q['t']):
                w = tw(v, q['sz'], q['b']) + q['spc'] / 72 * len(v); u = tw(v.rstrip(), q['sz'], q['b'])
                if it.get('wrap', True) and x and x + u > room + .03: L.append([]); x = 0
                L[-1].append((v, q, w)); x += w
        for i, l in enumerate(L): out.append(dict(al=p['al'], bits=l, h=max(q['sz'] for q in p['runs']) / 72 * 1.2 * p['line'], sz=max(q['sz'] for q in p['runs']), after=p['after'] / 72 if i == len(L) - 1 else 0))
    return out
def text(it):
    if not it.get('text'): return ''
    L = lines_of(it); H = sum(l['h'] + l['after'] for l in L); l0, t0, r0, b0 = it['ins']; y = it['y'] + t0 if it['anchor'] == 't' else it['y'] + it['h'] - b0 - H if it['anchor'] == 'b' else it['y'] + t0 + (it['h'] - t0 - b0 - H) / 2; o = ''
    for l in L:
        w = sum(b[2] for b in l['bits']) - (l['bits'][-1][2] - tw(l['bits'][-1][0].rstrip(), l['bits'][-1][1]['sz'], l['bits'][-1][1]['b']) if l['bits'] else 0); x = it['x'] + l0 if l['al'] == 'l' else it['x'] + it['w'] - r0 - w if l['al'] == 'r' else it['x'] + l0 + (it['w'] - l0 - r0 - w) / 2; base = y + l['h'] / 2 + l['sz'] / 72 * .32; s = ''; run = []
        for v, q, _ in l['bits']: run[-1][0] == id(q) and run[-1].__setitem__(1, run[-1][1] + v) if run and run[-1][0] == id(q) else run.append([id(q), v, q])
        for _, v, q in run: f = {'light': 'Calibri Light, Opaline Light, Carlito, sans-serif', 'mono': 'Consolas, Menlo, monospace'}.get(q['f'], 'Calibri, Opaline Text, Carlito, sans-serif'); s += f'<tspan font-family="{f}" font-size="{q["sz"] / 72 * K:.2f}" fill="#{q["c"]}"' + (' font-weight="700"' if q['b'] else '') + (f' fill-opacity="{q["a"]:.2g}"' if q['a'] < 1 else '') + (f' letter-spacing="{q["spc"] / 72 * K:.2f}"' if q['spc'] else '') + f'>{web.esc(v)}</tspan>'
        o += f'<text x="{x * K:.1f}" y="{base * K:.1f}" xml:space="preserve">{s}</text>'; y += l['h'] + l['after']
    return o
def svg(p, T, folder):
    """One drawing for each slide: real shapes, real text, named groups. Opens in Figma, Illustrator, Inkscape and browsers."""
    os.makedirs(folder, exist_ok=True); R = []
    for k, s in enumerate(Presentation(p).slides, 1):
        t_ = at_page(T, k); rd = Reader(t_); pg = flatten(rd.page(s), t_['scheme'][rd.map['tx1']]); w = next(q for q in pg['items'] if q['name'].startswith('Wallpaper')); sm = resize(picture(w['blob']), (64, 36), BOX); sv = web.Svg(f's{k}-'); body = ''; cur = None; chars = set()
        def back(it, sm=sm): a = sm[max(0, int(it['y'] / 7.5 * 36)):max(1, -int(-(it['y'] + it['h']) / 7.5 * 36 // 1)), max(0, int(it['x'] / 13.333 * 64)):max(1, -int(-(it['x'] + it['w']) / 13.333 * 64 // 1))]; return '#%02X%02X%02X' % tuple(int(v) for v in a.reshape(-1, 3).mean(0))
        img = lambda q: f'<image x="{q["x"] * K:.1f}" y="{q["y"] * K:.1f}" width="{q["w"] * K:.1f}" height="{q["h"] * K:.1f}" preserveAspectRatio="none" href="data:{q["type"]};base64,{base64.b64encode(q["blob"]).decode()}"/>'
        for q in pg['items']:
            g = q.get('g')
            if g != cur: body += ('</g>' if cur is not None else '') + (f'<g id="p{k}-g{g}" data-name="{web.esc(pg["groups"][g]["name"])}">' if g is not None else ''); cur = g
            for z in paper.cells(q) if q['k'] == 'table' else [q]:
                [chars.update(r['t']) for t in z.get('text') or [] for r in t['runs']]
                body += sv.wire(z) if z['k'] == 'wire' else img(z) if z['k'] == 'pic' else (sv.shape(z, back) if not z.get('box') else '') + text(z) if z['k'] == 'shape' else ''
        f = os.path.join(folder, f'page-{k:02d}.svg'); W, H = 13.333 * K, 7.5 * K
        with open(f, 'w', encoding='utf-8') as o: o.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" width="{W:.0f}" height="{H:.0f}"><style>{web.fonts(chars)}</style><defs>{"".join(sv.defs)}</defs>{body}{"</g>" if cur is not None else ""}</svg>')
        R.append(f)
    return R


def md(spec, f):
    """The whole story as Markdown. Sequences and flows become Mermaid drawings, which GitHub and many wikis show."""
    pl = lambda t: str(t).replace('\n', ' '); no = lambda t: re.sub(r'\*\*', '', pl(t)); cell = lambda t: pl(t).replace('|', '\\|'); o = []
    def tab(H, R): o.append('| ' + ' | '.join(cell(h) for h in H) + ' |\n|' + '---|' * len(H) + '\n' + '\n'.join('| ' + ' | '.join(cell(c) for c in r) + ' |' for r in R))
    safe = lambda t: re.sub(r'["\[\]{}()<>;#]', ' ', no(t)).strip()
    def deep(q, lvl=0):
        """Anything with a name and words, as a list."""
        for z in q if isinstance(q, list) else [q]:
            if isinstance(z, dict) and z.get('kind') == 'chart' and z.get('series') and z['series'][0][1] and not isinstance(z['series'][0][1][0], (list, tuple)):
                o.append(f'\n**{no(z.get("name", "Chart"))}**\n'); tab([''] + [q[0] for q in z['series']], [[c] + [q[1][i] for q in z['series']] for i, c in enumerate(z.get('cats') or range(1, len(z['series'][0][1]) + 1))]); o.append('')
            elif isinstance(z, dict):
                n = z.get('name') or z.get('text') or z.get('title') or z.get('do'); t = ', '.join(str(z[k]) for k in ('value', 'sub', 'role', 'note', 'state', 'why', 'who', 'when', 'text') if z.get(k) and z.get(k) != n and not isinstance(z[k], (list, dict)))
                n and o.append('  ' * lvl + f'- **{no(n)}**' + (f': {pl(t)}' if t else '')); [deep(z[k], lvl + bool(n)) for k in ('kids', 'nodes', 'items', 'tiers', 'groups', 'parts', 'facts') if isinstance(z.get(k), list)]
            elif isinstance(z, (list, tuple)) and z: o.append('  ' * lvl + '- ' + ': '.join(no(v) for j, v in enumerate(z) if isinstance(v, (str, int, float)) and str(v) and not (j > 1 and v in ICONS)))
    for i, s in enumerate(spec['slides']):
        k = s['page']
        if k in ('contents',): continue
        o.append(('# ' if i == 0 else '## ') + no(s.get('title') or k.title())); s.get('lead') and o.append(pl(s['lead']))
        if k == 'cover' and s.get('control'): tab(('Detail', ''), s['control'])
        elif k == 'table': tab([c[0] for c in s['cols']], s['rows'])
        elif k == 'versus': tab(('', *[q['name'] for q in s['sides']]), s['rows'])
        elif k == 'end': [o.append(f'{j}. **{no(q["do"])}** {pl(q.get("why", ""))} ({", ".join(str(q[z]) for z in ("who", "when") if q.get(z))})') for j, q in enumerate(s['items'], 1)]
        elif k == 'sequence': A = s['actors']; o.append('```mermaid\nsequenceDiagram\n' + '\n'.join(f'  participant A{j} as {safe(a["name"])}' for j, a in enumerate(A)) + '\n' + '\n'.join(f'  A{m[0]}{"-->>" if "reply" in m[5:6] else "->>"}A{m[1]}: {safe(m[2])}' + (f' {safe(m[3])}' if len(m) > 3 and m[3] else '') for m in s['messages']) + '\n```')
        elif k == 'graph': o.append('```mermaid\nflowchart LR\n' + '\n'.join(f'  {q["id"]}["{safe(q["text"])}"]' for q in s['nodes']) + '\n' + '\n'.join(f'  {e[0]} -->' + (f'|{safe(e[2])}|' if len(e) > 2 and e[2] else '') + f' {e[1]}' for e in s['edges']) + '\n```')
        elif k == 'text':
            for b in s['blocks']:
                t = b.get('type', 'text')
                if t in ('h2', 'h3'): o.append('#' * (int(t[1]) + 1) + ' ' + no(b['text']))
                elif t == 'table': tab([c[0] if isinstance(c, (list, tuple)) else c for c in b['cols']], b['rows'])
                elif t in ('list', 'steps'): o.append('\n'.join((f'{j}. ' if t == 'steps' else '- ') + pl(v if isinstance(v, str) else v.get('text', '')) for j, v in enumerate(b['items'], 1)))
                elif t == 'code': o.append(f'```{b.get("lang", "")}\n{b["text"]}\n```')
                elif t in ('note', 'quote', 'status'): o.append('> ' + pl(b['text']))
                elif b.get('text'): o.append(pl(b['text']))
        else:
            n = len(o); [deep(s[z]) for z in ('figures', 'facts', 'tree', 'tiers', 'actors', 'items', 'nodes', 'rows', 'parts', 'stages', 'steps', 'groups', 'points', 'risks', 'tasks', 'options') if s.get(z)]; o[n:] = ['\n'.join(o[n:])] if len(o) > n else []
        s.get('note') and o.append(f'*{pl(s["note"])}*')
    with open(f, 'w', encoding='utf-8') as w: w.write('\n\n'.join(q for q in o if q) + '\n')
    return f
def jpg(P, folder):
    from PIL import Image; os.makedirs(folder, exist_ok=True); R = []
    for q in P: f = os.path.join(folder, os.path.basename(q)[:-4] + '.jpg'); Image.open(q).convert('RGB').save(f, quality=90, optimize=True); R.append(f)
    return R
def gif(P, f, wide=1200, hold=2600):
    """The pages one after another."""
    from PIL import Image; I = []
    for q in P: im = Image.open(q).convert('RGB'); I.append(im.resize((wide, round(im.height * wide / im.width)), Image.LANCZOS).quantize(200, method=0, dither=1))
    I[0].save(f, save_all=True, append_images=I[1:], duration=hold, loop=0, optimize=False); return f
