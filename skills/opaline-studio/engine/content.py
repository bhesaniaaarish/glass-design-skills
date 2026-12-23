"""Reads the content before anything is drawn: fills in what may be left out and names what is wrong, page by page."""
import copy, datetime as dt, difflib, json, math, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ICONS = set(json.load(open(os.path.join(HERE, 'icons.json'), encoding='utf-8')))
PAGES = 'cover combo control contents section moment arch stack sequence lanes graph model board trend bridge flowmap heat funnel matrix plan risk table kinds phones journey cards batch versus text end'.split()
SCREEN = dict(title=2, text=2, big=2, field=3, row=3, list=2, qr=1, pin=1, ok=1, button=2, note=2, bar=2, space=1)
KINDS = 'task primary hot start end decision ghost'.split(); plain = lambda t: str(t).replace('**', '').replace('\n', ' ').strip()


class ContentError(ValueError):
    """Everything wrong with the content, in one message."""
MORE = {}                                                    # page kinds added from outside: name to a check that may fill in defaults


CODE = dict(ground='101520', bar='1D2738', key='9DC1FF', text='FFC49B', number='9BE7D8', word='CDBBFF', aside='93A8C6', plain='DDE3EE')   # a sample is always light words on a near-black ground, in every look
def tokens(line):
    """A line of code as (words, colour) pieces: names, texts, numbers, fixed words and remarks. Good for JSON, XML, shell, SQL and most languages."""
    out = []
    for m in re.finditer(r'(?P<aside><!--.*?-->|(?<![:\w/])//.*$|(?:^|(?<=\s))#\s.*$|/\*.*?\*/)|(?P<key>"[^"]*"(?=\s*:)|</?[\w:.-]+)|(?P<text>"[^"]*"|\'[^\']*\')|(?P<number>(?<![\w.])\d[\d.]*\b)|(?P<word>\b(?:true|false|null|None|True|False)\b)|(?P<plain>[A-Za-z_][\w]*|\s+|.)', line):
        c = CODE[m.lastgroup]
        if out and out[-1][1] == c: out[-1] = (out[-1][0] + m[0], c)
        else: out.append((m[0], c))
    return out


def nice(top, n=5):
    """A round step and a round top for an axis."""
    if top <= 0: return 1, 1
    p = 10 ** math.floor(math.log10(top / n)); st = next(m * p for m in (1, 2, 2.5, 5, 10) if m * p * n >= top * .999); return round(st, 10), round(st * math.ceil(top / st - 1e-9), 10)
def dec(vals, most=2):
    """Decimals the numbers really have."""
    return max([0] + [min(most, len(f'{v:.6f}'.rstrip('0').split('.')[1])) for v in vals])
def show(v, d=0, plus=False): return f'{v:{"+" if plus else ""},.{d}f}'.replace('-', '\u2212')


def prepare(spec, fmt=None, brand=None):
    S = copy.deepcopy(spec); bad = []; S.setdefault('author', '')
    if not S.get('title'): bad.append('the file has no "title"')
    if not S.get('slides'): bad.append('the file has no "slides"')
    if fmt == 'docx': [s.update(s['docx']) for s in S.get('slides', []) if isinstance(s.get('docx'), dict)]      # what a page says differently in Word
    paper = ('portrait', 'mixed', 'landscape'); S.get('paper', 'portrait') in paper or bad.append(f'"paper" is "{S["paper"]}". Use one of {", ".join(paper)}')
    for n, s in enumerate(S.get('slides', []), 1):
        k = s.get('page'); at = f'page {n}, {k or "no kind"}: '; say = lambda t, at=at: bad.append(at + t)
        if k not in PAGES: say(f'unknown kind of page. Use one of {", ".join(PAGES)}'); continue
        s.get('paper', 'portrait') in ('portrait', 'landscape') or say(f'"paper" is "{s["paper"]}". Use portrait or landscape')
        def need(*f): miss = [q for q in f if q not in s]; miss and say('missing ' + ', '.join(f'"{q}"' for q in miss)); return not miss
        def many(f, lo, hi, what): c = len(s.get(f, [])); lo <= c <= hi or say(f'"{f}" holds {c} {what}; it takes {lo} to {hi}')
        def icon(q, ow):
            i = q.get('icon')
            if i and i not in ICONS: c = difflib.get_close_matches(i, ICONS, 3, .5); say(f'"{ow}" uses an icon called "{i}", which is not there' + (f'. Close ones: {", ".join(c)}' if c else ''))
        def ends(L, ids, get=lambda q: q[:2]):
            for q in L: [say(f'a line goes to "{e}", which is not on the page') for e in get(q) if e not in ids]
        k in ('control', 'contents') or need('title'); s.setdefault('title', ''); s.setdefault('lead', ''); s.setdefault('note', ''); s.setdefault('compare', S.get('compare', ''))
        if fmt and s.get(f'lead_{fmt}'): s['lead'] = s[f'lead_{fmt}']
        try:
            if k == 'cover':
                s.setdefault('control', [['Author', S['author']], ['Date', f'{dt.date.today().day} {dt.date.today():%B %Y}']]); s.setdefault('points', []); s.setdefault('card', ''); s.setdefault('key', ''); s.get('summary') or s.update(points=[], lead=''); many('points', 0, 5, 'figures'); many('control', 1, 5, 'fields')
            elif k in MORE: MORE[k](s, say)
            elif k == 'combo' and need('parts'):
                import combo; combo.check(s, say, icon, ends)
            elif k == 'moment' and need('rows', 'value'):
                s.setdefault('unit', ''); s.setdefault('per', 'ms'); s.setdefault('focus', []); s.setdefault('saved', ''); [r.setdefault('when', '') for r in s['rows']]
                if len(s['rows']) != 2 or [p[0] for p in s['rows'][0]['parts']] != [p[0] for p in s['rows'][1]['parts']]: say('"rows" takes two rows with the same named parts')
                else: s['tick'] = s.get('tick') or nice(max(sum(p[1] for p in r['parts']) for r in s['rows']))[0]
            elif k == 'arch' and need('tree'):
                ids = []
                def walk(t):
                    if 'kids' in t: t.setdefault('dir', 'row'); [walk(q) for q in t['kids']]; return
                    icon(t, t.get('name', 'zone')); t.setdefault('nodes', []); C, R = t.setdefault('cols', 1), t.setdefault('rows', 1)
                    for q in t['nodes']:
                        q.setdefault('text', q.get('id', '')); q.setdefault('id', q['text']); ids.append(q['id']); icon(q, q['text']); q.get('kind', 'task') in KINDS or say(f'"{q["text"]}" has kind "{q["kind"]}". Use one of {", ".join(KINDS)}')
                        if not (0 <= q.get('c', 0) < C and 0 <= q.get('r', 0) < R): say(f'"{q["text"]}" sits outside its zone, which has {C} by {R} places')
                walk(s['tree']); s.setdefault('links', []); ends(s['links'], ids, lambda q: (q['a'], q['b'])); len(set(ids)) == len(ids) or say('two parts share one id'); [q.setdefault('side', [3, 1]) for q in s['links']]
            elif k == 'sequence' and need('actors', 'messages'):
                many('actors', 2, 8, 'actors'); many('messages', 1, 14, 'messages'); A = s['actors']; s['messages'] = M = [list(m) + ['', '', 0, ''][len(m) - 2:] for m in s['messages']]; s.setdefault('unit', 'ms'); s.setdefault('focus', []); [icon(a, a['name']) for a in A]
                for i, m in enumerate(M): m[4] = m[4] or 0; [say(f'message {i + 1} names actor {q}; they run from 0 to {len(A) - 1}') for q in m[:2] if not 0 <= q < len(A)]
                s['total'] = sum(m[4] for m in M); s['phases'] = s.get('phases') or [['', 0, len(M) - 1]]; s.setdefault('focus_name', ' and '.join(A[i]['name'] for i in s['focus'] if i < len(A)))
            elif k == 'lanes' and need('lanes', 'nodes'):
                many('lanes', 1, 6, 'lanes'); s.setdefault('links', []); s.setdefault('phases', []); s.setdefault('cols', 1 + max(int(q['col']) for q in s['nodes'])); [l.setdefault('note', '') or icon(l, l['name']) for l in s['lanes']]
                for q in s['nodes']: icon(q, q['text']); q.setdefault('id', q['text']); (0 <= q['lane'] < len(s['lanes']) and 0 <= q['col'] < s['cols']) or say(f'"{q["text"]}" sits outside the lanes or columns')
                ends(s['links'], [q['id'] for q in s['nodes']], lambda q: (q['a'], q['b']))
            elif k == 'graph' and need('nodes', 'edges'): many('nodes', 2, 14, 'boxes'); [icon(q, q['text']) for q in s['nodes']]; ends(s['edges'], [q['id'] for q in s['nodes']])
            elif k == 'stack' and need('tiers'): many('tiers', 2, 5, 'layers'); [s.setdefault(q, []) for q in ('across', 'facts', 'links')]; ids = [q['id'] for t in s['tiers'] for q in t['items']]; [icon(q, q['text']) for t in s['tiers'] for q in t['items']]; ends(s['links'], ids); [t.setdefault(q, '') for t in s['tiers'] for q in ('note', 'load', 'unit')]
            elif k == 'model' and need('tables'):
                s.setdefault('links', []); [icon(t, t['name']) for t in s['tables']]; ends(s['links'], [f'{t["name"]}.{f[0]}' for t in s['tables'] for f in t['fields']])
            elif k == 'board' and need('figures', 'main', 'bars', 'ring'):
                many('figures', 1, 4, 'figures'); m = s['main']; N = len(m['cats']); m.setdefault('title', ''); m.setdefault('mark'); m.setdefault('mark_text', '')
                for z in 'ab': len(m[z][2]) == N or say(f'"main.{z}" has {len(m[z][2])} numbers for {N} names'); st, top = nice(max(m[z][2]), 5 if z == 'a' else 3); m.setdefault(z + 'step', st); m.setdefault(z + 'hi', top); max(m[z][2]) <= m[z + 'hi'] or say(f'"main.{z}hi" is lower than the highest number')
                for f in s['figures']: f.setdefault('delta', ''); f.setdefault('spark', []); f.setdefault('better')
                for z, top in (('bars', 6), ('ring', 5)): s[z].setdefault('note', ''); len(s[z]['cats']) == len(s[z]['values']) or say(f'"{z}" has a different count of names and values'); len(s[z]['cats']) <= top or say(f'"{z}" takes up to {top} parts')
            elif k == 'trend' and need('cats', 'now'):
                s.setdefault('last', []); s.setdefault('name', plain(s['title'])); s.setdefault('unit', ''); s.setdefault('each', ''); s.setdefault('notes_', []); s.setdefault('now_name', 'Now'); s.setdefault('last_name', 'Before'); s.setdefault('lo', 0); st, top = nice(max(s['now'] + s['last'])); s.setdefault('step', st); s.setdefault('hi', top); s.setdefault('mark'); s.setdefault('mark_text', ['', '']); [len(s[q]) in (len(s['cats']), 0) or say(f'"{q}" has {len(s[q])} numbers for {len(s["cats"])} names') for q in ('now', 'last')]; len(s['now']) >= 2 or say('a line needs two points')
            elif k == 'bridge' and need('steps'):
                s['steps'] = [list(q) + ['step', ''][len(q) - 2:] for q in s['steps']]; run, pk = 0, [0]
                for q in s['steps']: run = q[1] if q[2] == 'total' else run + q[1]; pk.append(run)
                st, top = nice(max(pk) * 1.12); s.setdefault('step', st); s.setdefault('hi', top); s.setdefault('unit', ''); s.setdefault('better'); s.setdefault('focus', max((q for q in s['steps'] if q[2] == 'step'), key=lambda q: abs(q[1]), default=[''])[0]); many('steps', 2, 9, 'steps'); min(pk) >= 0 or say('the running total goes below zero; this page starts at zero')
            elif k == 'flowmap' and need('cols', 'flows'): s.setdefault('unit', ''); ends(s['flows'], [q[0] for c in s['cols'] for q in c['nodes']])
            elif k == 'heat' and need('rows', 'values'):
                V = s['values']; (len(V) == len(s['rows']) and len({len(r) for r in V}) == 1) or say('"values" needs one equal row of numbers for each name in "rows"'); s.setdefault('scale', 1); s.setdefault('cols', [f'{i:02d}' for i in range(len(V[0]))]); s.setdefault('peaks', [[j, i] for _, j, i in sorted(((v, j, i) for j, r in enumerate(V) for i, v in enumerate(r)), reverse=True)[:3]]); s.setdefault('band'); s.setdefault('band_text', ['', '']); s.setdefault('peak_text', 'The three highest'); s.setdefault('all', 'All'); s.setdefault('ends', ['Low', 'High'])
            elif k == 'funnel' and need('steps'): many('steps', 2, 7, 'steps'); s['steps'] = [list(q) + [''][len(q) - 2:] for q in s['steps']]; v = [q[1] for q in s['steps']]; v == sorted(v, reverse=True) or say('each step must be equal to or smaller than the one before'); s.setdefault('who', 'People'); s.setdefault('focus', max(range(len(v) - 1), key=lambda i: v[i] - v[i + 1]))
            elif k == 'matrix' and need('cols', 'rows'): many('cols', 1, 5, 'columns'); many('rows', 2, 6, 'options'); s['cols'] = [(list(c) + [''])[:2] if isinstance(c, (list, tuple)) else [c, ''] for c in s['cols']]; [(len(r['cells']) == len(s['cols']) or say(f'"{r["name"]}" has {len(r["cells"])} cells for {len(s["cols"])} columns')) and icon(r, r['name']) for r in s['rows']]; [r.setdefault('how', '') for r in s['rows']]; [r.setdefault('icon', 'check-circle') for r in s['rows']]
            elif k == 'plan' and need('periods', 'rows'):
                many('rows', 1, 7, 'rows'); P = len(s['periods']); names = []
                for r in s['rows']:
                    r.setdefault('owner', ''); r.setdefault('icon', 'calendar-blank'); icon(r, r['name']); r['bars'] = [list(b) + [''] * (4 - len(b)) for b in r.get('bars', [])]; r.setdefault('gates', []); names += [b[2] for b in r['bars']] + [g[1] for g in r['gates']]
                    for a, b, t, _ in r['bars']: 0 <= a < b <= P or say(f'"{t}" runs from {a} to {b}; the page runs from 0 to {P}')
                s.setdefault('needs', []); s.setdefault('critical', []); s.setdefault('focus', ''); ends(s['needs'], names)
            elif k == 'risk' and need('risks'):
                many('risks', 1, 5, 'risks'); s.setdefault('line_text', '')
                for r in s['risks']: [r.setdefault(q, '') for q in ('do', 'owner', 'when')]; (0 <= r.get('p', -1) <= 4 and 0 <= r.get('i', -1) <= 4) or say(f'"{r["name"]}" needs "p" and "i" from 0 to 4'); r.setdefault('to', [r.get('p', 0), r.get('i', 0)])
            elif k == 'table' and need('cols', 'rows'): [icon(dict(icon=i), f'row {n}') for n, i in enumerate(s.get('icons') or [], 1)]; s['cols'] = [list(c) if isinstance(c, (list, tuple)) else [c] for c in s['cols']]; [c.append(1) for c in s['cols'] if len(c) == 1]; s.setdefault('focus'); [len(r) == len(s['cols']) or say(f'row {i + 1} has {len(r)} cells for {len(s["cols"])} columns') for i, r in enumerate(s['rows'])]
            elif k == 'kinds' and need('items'): s.setdefault('across', 4); many('items', 1, 12, 'samples')
            elif k == 'phones' and need('phones'):
                many('phones', 1, 5, 'phones'); s.setdefault('focus')
                for i, p in enumerate(s['phones']):
                    p.setdefault('name', f'Step {i + 1}'); p['screen'] = [list(q) if isinstance(q, (list, tuple)) else [q] for q in p.get('screen', [])]
                    for q in p['screen']:
                        q[0] in SCREEN or say(f'"{p["name"]}" shows "{q[0]}". A screen can hold {", ".join(SCREEN)}'); len(q) >= SCREEN.get(q[0], 1) or say(f'"{p["name"]}": "{q[0]}" needs {SCREEN[q[0]] - 1} more part(s)'); q[0] == 'list' and [icon(dict(icon=z[0]), z[1]) for z in q[1] if z[0]]
                    t = p.get('tap'); p['tap'] = t if isinstance(t, int) else next((j for j, q in enumerate(p['screen']) if len(q) > 1 and q[1] == t), None) if t else next((j for j, q in enumerate(p['screen']) if q[0] == 'button' and len(q) < 3), None) if i < len(s['phones']) - 1 else None
            elif k == 'journey' and need('stages', 'rows'):
                many('stages', 2, 7, 'stages'); s['stages'] = [q if isinstance(q, dict) else dict(name=q) for q in s['stages']]; s.setdefault('focus'); N = len(s['stages']); s.get('person') and icon(s['person'], 'person')
                for r in s['rows']:
                    r.setdefault('kind', 'feel' if 'values' in r else 'text'); r.setdefault('icon', dict(feel='heart', touch='device-mobile', fix='wrench').get(r['kind'], 'list-bullets')); icon(r, r['name']); len(r.get('values' if r['kind'] == 'feel' else 'cells', [])) == N or say(f'"{r["name"]}" needs {N} entries, one for each stage'); r['kind'] == 'touch' and [icon(dict(icon=c[0]), r['name']) for c in r.get('cells', []) if isinstance(c, list)]
            elif k == 'cards' and need('items'):
                many('items', 2, 4, 'cards')
                for q in s['items']: q.setdefault('text', ''); q.setdefault('tone', 'info'); q['tone'] in ('good', 'watch', 'info', 'none') or say(f'"{q["name"]}": tone is good, watch, info or none')
            elif k == 'batch' and need('count', 'name', 'through', 'groups'): many('groups', 2, 4, 'groups'); s.setdefault('unit', ''); [q['n'] for q in s['groups'] if q['out']]; sum(q['n'] for q in s['groups']) == s['count'] or say(f'the groups add up to {sum(q["n"] for q in s["groups"])}, not {s["count"]}')
            elif k == 'versus' and need('sides', 'rows'): many('sides', 2, 2, 'sides'); many('rows', 2, 7, 'rows'); [len(r) == 3 or say(f'row "{r[0]}" needs a name and two answers') for r in s['rows']]
            elif k == 'text' and need('blocks'): [q.get('type') in ('h2', 'h3', 'quote', 'status', 'image', 'text', 'list', 'steps', 'table', 'code', 'note') or say(f'unknown block "{q.get("type")}"') for q in s['blocks']]
            elif k == 'end' and need('items'): many('items', 1, 4, 'decisions'); [[q.setdefault(z, '') for z in ('why', 'who', 'when')] and q.setdefault('icon', 'check-circle') and icon(q, q['do']) for q in s['items']]
        except (KeyError, TypeError, IndexError, ValueError, AttributeError) as e: say(f'could not be read ({type(e).__name__}: {e}). See PAGES.md for the shape')
    n = 0
    for s in S.get('slides', []):
        if s.get('page') == 'section': n += 1; s.setdefault('no', n)
    S['reviewers'] = [q if isinstance(q, dict) else dict(name=q) for q in S.get('reviewers', [])]; [q.setdefault(z, '') for q in S['reviewers'] for z in ('name', 'role', 'date')]; S.setdefault('summary', ''); S.setdefault('history', []); front = S.get('front', True) and bool(brand or S['history'] or S['reviewers'] or S['summary'])
    if front and S.get('slides') and S['slides'][0].get('page') == 'cover' and not bad:
        c = S['slides'][0]['control']; d = dict(c); d.get('Author') or not S['author'] or c.insert(0, ['Author', S['author']])
        if S['reviewers'] and not any(a.startswith('Review') for a, _ in c) and len(c) < 5: c.insert(1, ['Reviewed by', ', '.join(q['name'] for q in S['reviewers'])])
        S['history'] = [(list(h) + [''] * 4)[:4] for h in S['history']] or [[d.get('Version', '1.0'), d.get('Date', ''), S['author'] or d.get('Author', ''), 'First issue']]
        have = {s['page'] for s in S['slides']}; add = [dict(page=p, title='', lead='', note='', compare='') for p in ('control', 'contents') if p not in have and (p == 'control' or (S.get('contents', True) and len(S['slides']) > 9))]; S['slides'][1:1] = add
    for s in S.get('slides', []):
        if s.get('page') == 'control': s['title'] = s.get('title') or '**Document control**'
        if s.get('page') == 'contents': s['title'] = s.get('title') or '**Contents**'
    if bad: raise ContentError('The content needs a change:\n' + '\n'.join('  ' + b for b in bad))
    return S


def paged(S, rows=8):
    """Slides hold a few rows. A long table goes on to the next page; Word and Excel keep it whole."""
    out = []
    for s in S['slides']:
        R = s['rows'] if s['page'] == 'table' else []
        if len(R) <= rows: out.append(s); continue
        n = math.ceil(len(R) / rows); q = math.ceil(len(R) / n)
        for i in range(n): f = s['focus']; out.append(dict(s, rows=R[i * q:(i + 1) * q], focus=f - i * q if f is not None and i * q <= f < (i + 1) * q else None, note=f'{s["note"]} Part {i + 1} of {n}.'.strip()))
    return dict(S, slides=out)
