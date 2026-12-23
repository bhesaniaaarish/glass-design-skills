#!/usr/bin/env python3
"""Opaline: one content file, every format, all of it editable by hand.

  opaline.py build content.json --to pptx,pdf,docx,xlsx,html,drawio,png --look "deep teal" --out out
  opaline.py looks --out looks            two sheets of named looks
  opaline.py check deck.pptx              lines, words, edges, numbering
  opaline.py pages                        the kinds of page and what each one needs
"""
import argparse, copy, glob, json, os, re, shutil, subprocess, sys
import boot                                                  # first: puts the bundled packages in reach
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ALL = ['pptx', 'pdf', 'docx', 'xlsx', 'html', 'drawio', 'png', 'svg', 'md', 'jpg', 'gif', 'stl', 'obj', 'glb']; PICS = {'png', 'jpg', 'gif'}; D3 = {'stl', 'obj', 'glb'}


def ground(L, B, words, asked, tex=None):
    """A brand can bring its own whites. The first is the default; naming another picks it; any other look is used as asked."""
    from texture import ALL as T; L['pal']['tex'] = next((t for t in [tex, *(words or '').lower().split()] if t in T), 'silk'); G = (B or {}).get('grounds', {}); k = next((q for q in G if q in (words or '').lower().split()), None if asked else (B or {}).get('ground'))
    if L['light'] and k in G: L['pal'].update(G[k]); L['ground'] = k
    if not L['light'] and k in G and B.get('night'): L['pal'].update(B['night'])
    if B: L['pal']['lines'] = B.get('lines', {}).get('light' if L['light'] else 'dark')
    return L


def make(spec, to=ALL, look=None, seed=None, light=None, brand=None, out='out', name=None):
    """Builds the formats asked for and returns their paths."""
    from base import brand as pack, to_pdf
    from deck import Folio
    from content import paged, prepare
    from light import direction, seed_of
    raw = spec; spec = prepare(raw, None, brand); slides = paged(prepare(raw, 'pptx', brand))
    os.makedirs(out, exist_ok=True); art = os.path.join(out, '.art' + (f'-{__import__("light").INNER["lines"]:g}' if __import__('light').INNER['lines'] else '')); B = pack(brand); n = name or re.sub(r'[^\w.-]+', '-', spec['title']).strip('-'); words = look or spec.get('look') or (B or {}).get('look'); topic = spec['title'].replace('**', ''); sd = seed_of(str(seed)) if seed is not None else None; L = ground(direction(topic, words, sd, light), B, words, look or spec.get('look'), make.tex or spec.get('texture')); f = lambda e, k='': os.path.join(out, f'{n}{k}.{e}'); R = []; decks = {}; need = bool(set(to) - {'docx', 'xlsx', 'md'})
    def deck(li, p): F = Folio(copy.deepcopy(slides), ground(direction(topic, words, sd, li), B, words, look or spec.get('look'), make.tex or spec.get('texture')), art, B); F.build(p); return p, F.T
    import space3d; space3d.WANT[0] = bool(D3 & set(to)); space3d.SCENES.clear()
    if need: p = f('pptx') if 'pptx' in to else os.path.join(art, 'deck.pptx'); decks['light' if L['light'] else 'dark'] = deck(L['light'], p); 'pptx' in to and R.append(p)
    space3d.WANT[0] = False
    if {'pdf', *PICS} & set(to):
        import paper; T_ = decks['light' if L['light'] else 'dark'][1]; g = f('pdf'); made = paper.to_pdf(p, T_, g)
        if not made: q = to_pdf(p); os.path.abspath(q) != os.path.abspath(g) and os.replace(q, g)
        if PICS & set(to):
            d = f('png', '-pages')[:-4] if 'png' in to else os.path.join(art, 'pages'); os.makedirs(d, exist_ok=True)
            made_ = paper.to_png(p, T_, d); R += made_ if 'png' in to else []; pics = made_          # drawn by the browser; pdftoppm shows some gradients wrong
            if not made_ and shutil.which('pdftoppm'): subprocess.run(['pdftoppm', '-r', '150', '-png', g, os.path.join(d, 'page')], check=True); R += sorted(glob.glob(d + '/*.png'))
        R.append(g) if 'pdf' in to else os.remove(g)
    if 'jpg' in to and pics: import more; R += more.jpg(pics, f('jpg', '-jpg')[:-4])
    if 'gif' in to and pics: import more; R.append(more.gif(pics, f('gif')))
    if 'svg' in to: import more; R += more.svg(p, decks['light' if L['light'] else 'dark'][1], f('svg', '-svg')[:-4])
    if 'md' in to: import more; R.append(more.md(prepare(raw, 'md', brand), f('md')))
    if D3 & set(to): R += space3d.save(space3d.SCENES, decks['light' if L['light'] else 'dark'][1], f('stl', '-3d')[:-4], to)
    if 'drawio' in to: import drawio; drawio.build(slides, *decks['light' if L['light'] else 'dark'], f('drawio')); R.append(f('drawio'))
    if 'html' in to: import web; k = 'dark' if L['light'] else 'light'; decks[k] = deck(not L['light'], os.path.join(art, k + '.pptx')); web.build(paged(prepare(raw, 'html', brand)), decks, f('html'), 'light' if L['light'] else 'dark'); R.append(f('html'))
    if 'docx' in to: import word; word.LEFT.clear(); word.build(prepare(raw, 'docx', brand), L, f('docx'), art, B); R.append(f('docx')); [print(f'  Word, "{a}": no room for "{b_}"') for a, b in word.LEFT.items() for b_ in b]
    if 'xlsx' in to: import sheet; sheet.build(prepare(raw, 'xlsx', brand), L, f('xlsx'), art, B); R.append(f('xlsx'))
    if need: from check import check; look_at = check(p); [print(f'  page {a}: {b}: {c}') for a, b, c in look_at]; make.found = len(look_at)
    return R
make.found = 0; make.tex = None


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = a.add_subparsers(dest='do', required=True); b = s.add_parser('build'); b.add_argument('content'); b.add_argument('--to', default='all'); b.add_argument('--look', help='colour words or hex, such as "deep teal", "light sage", "#0B5FFF"'); b.add_argument('--seed', help='any word or number; the same seed gives the same light'); b.add_argument('--light', action='store_true', default=None); b.add_argument('--dark', action='store_true'); b.add_argument('--brand'); b.add_argument('--fonts', choices=('sans', 'serif'), help='serif sets the titles in Georgia'); b.add_argument('--cover', choices=('plain', 'card'), help='card puts the title on a sheet of glass'); b.add_argument('--texture', help='silk (first choice), weave, flute, rings, panes, tides, dots, contour, rosette, rays, arcs or plain'); b.add_argument('--lines', choices=('none', 'cover', 'faint'), help='the fine lines: none (clean glass light), first and last page (default), or faint on the pages between as well'); b.add_argument('--paper', choices=('portrait', 'mixed', 'landscape'), help='Word pages: portrait (default), mixed (wide drawings lie across) or landscape. A page can name its own with "paper" in the content file'); b.add_argument('--out', default='out'); b.add_argument('--name')
    l = s.add_parser('looks'); l.add_argument('--out', default='looks'); c = s.add_parser('check'); c.add_argument('deck'); s.add_parser('pages'); z = a.parse_args()
    if z.do == 'build':
        from content import ContentError
        try: spec = json.load(open(z.content, encoding='utf-8'))
        except (OSError, json.JSONDecodeError) as e: sys.exit(f'{z.content} could not be read: {e}')
        def near(q, base=os.path.dirname(os.path.abspath(z.content))):       # files named in the content may lie beside it
            for k, v in (q.items() if isinstance(q, dict) else enumerate(q) if isinstance(q, list) else ()):
                if k in ('path', 'file', 'picture') and isinstance(v, str) and len(v) < 260 and not os.path.exists(v) and os.path.exists(os.path.join(base, v)): q[k] = os.path.join(base, v)
                else: near(v)
        near(spec)
        from color import strange; [print(f'  look: "{w}" is not a colour word known here and was left out. A hex code always works.') for w in dict.fromkeys(q for t in (z.look, spec.get('look'), *(s.get('look') for s in spec.get('slides', []) if isinstance(s, dict))) for q in strange(t))]
        to = ALL if z.to == 'all' else [t.strip().lower() for t in z.to.split(',')]; bad = set(to) - set(ALL)
        if bad: a.error(f'unknown format: {", ".join(sorted(bad))}. Choose from {", ".join(ALL)}')
        make.tex = z.texture; import light; light.INNER['lines'] = dict(none=0, faint=.55).get(z.lines or spec.get('lines'), 0); make.tex = 'plain' if 'none' in (z.lines, None if z.lines else spec.get('lines')) else make.tex
        z.cover and spec.update(cover=z.cover); z.fonts and spec.update(fonts=z.fonts); z.paper and spec.update(paper=z.paper); z.brand = None if z.brand == 'none' else z.brand or spec.get('brand')
        try: done = make(spec, to, z.look, z.seed, False if z.dark else z.light, z.brand, z.out, z.name)
        except ContentError as e: sys.exit(str(e))
        many = {}; [many.setdefault(os.path.dirname(r), []).append(r) for r in done if os.path.basename(os.path.dirname(r)).endswith(('-pages', '-jpg', '-svg', '-3d'))]; [print(r) for r in done if os.path.dirname(r) not in many]; [print(f'{d}/ ({len(q)} files)') for d, q in many.items()]
        if make.found: print(f'{make.found} to look at'); sys.exit(2)
    elif z.do == 'looks': import looks; os.makedirs(z.out, exist_ok=True); print(looks.sheet(looks.DARK, False, os.path.join(z.out, 'dark.jpg'))); print(looks.sheet(looks.LIGHT, True, os.path.join(z.out, 'light.jpg')))
    elif z.do == 'check': from check import check; r = check(z.deck); [print(f'page {p}: {q}: {t}') for p, q, t in r]; print(f'{len(r)} to look at'); sys.exit(bool(r))
    else: print(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'PAGES.md'), encoding='utf-8').read())


if __name__ == '__main__': main()
