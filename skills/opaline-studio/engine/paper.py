"""PDF without LibreOffice: every page is drawn as vector shapes and real text, then printed by Chrome, Edge or Chromium.
Windows has Edge already. OPALINE_BROWSER names another one."""
import base64, os, pathlib, shutil, subprocess, tempfile
from base import at_page
from pptx import Presentation
from pixels import BOX, picture, resize
from scene import Reader, flatten
import web


def find_browser():
    env = os.environ.get; P = [env(k, '') for k in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA')]; names = ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge', 'msedge', 'brave-browser')
    at = [env('OPALINE_BROWSER', '')] + [shutil.which(n) or '' for n in names] + [f'/Applications/{a}.app/Contents/MacOS/{a}' for a in ('Google Chrome', 'Microsoft Edge', 'Chromium', 'Brave Browser')] + [os.path.join(p, *q) for p in P if p for q in (('Google', 'Chrome', 'Application', 'chrome.exe'), ('Microsoft', 'Edge', 'Application', 'msedge.exe'))]
    return next((q for q in at if q and os.path.isfile(q)), None)
def cells(it):
    """A table as words in their places, with the rule under each row."""
    out = []; y = it['y']
    for i, r in enumerate(it['rows']):
        x = it['x']
        for w, c in zip(it['cols'], r['cells']): out.append(dict(k='shape', name=f'Cell {i}', x=x, y=y, w=w, h=r['h'], g=None, text=c['text'], fill=c['fill'], line=None, bg=False, shadow=None, wrap=True, anchor='ctr', ins=c['ins'], box=True)); x += w
        y += r['h']
    return out
def html(p, T, only=None):
    """The whole deck as one page of HTML, one sheet of paper for each slide. only draws a single one."""
    sv = web.Svg('p'); body = ''; chars = set()
    for k, s in enumerate(Presentation(p).slides):
        if only is not None and k != only: continue
        t_ = at_page(T, k + 1); rd = Reader(t_); pg = flatten(rd.page(s), t_['scheme'][rd.map['tx1']]); w = next(q for q in pg['items'] if q['name'].startswith('Wallpaper')); sm = resize(picture(w['blob']), (64, 36), BOX)
        def back(it, sm=sm): a = sm[max(0, int(it['y'] / 7.5 * 36)):max(1, -int(-(it['y'] + it['h']) / 7.5 * 36 // 1)), max(0, int(it['x'] / 13.333 * 64)):max(1, -int(-(it['x'] + it['w']) / 13.333 * 64 // 1))]; return '#%02X%02X%02X' % tuple(int(v) for v in a.reshape(-1, 3).mean(0))
        items = []; [items.extend(cells(q)) if q['k'] == 'table' else items.append(q) for q in pg['items'] if q is not w]; [chars.update(r['t']) for q in items for t in q.get('text') or [] for r in t['runs']]; pic = base64.b64encode(w['blob']).decode()
        body += f'<section style="background-image:url(data:{w["type"]};base64,{pic})">{web.full(dict(pg, items=items), sv, back)}</section>'
    css = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'page.html'), encoding='utf-8').read(); css = css[css.index('.fig{'):css.index('table{')]
    return f'<!doctype html><meta charset="utf-8"><title>{web.esc(os.path.basename(p))}</title><style>{web.fonts(chars)}</style><style>@page{{size:13.333in 7.5in;margin:0}}*{{box-sizing:border-box;margin:0;padding:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}body{{width:13.333in}}section{{width:13.333in;height:7.5in;overflow:hidden;position:relative;break-after:page;background-size:cover}}section:last-child{{break-after:auto}}{css}.fig{{width:13.333in;min-width:0}}</style><svg width="0" height="0" style="position:absolute"><defs>{"".join(sv.defs)}</defs></svg>{body}'
def run(exe, page, *how):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        h = os.path.join(t, 'deck.html')
        with open(h, 'w', encoding='utf-8') as f: f.write(page)
        subprocess.run([exe, '--headless=new', '--disable-gpu', '--no-sandbox', '--no-first-run', '--hide-scrollbars', f'--user-data-dir={os.path.join(t, "u")}', '--virtual-time-budget=8000', *how, pathlib.Path(h).as_uri()], capture_output=True, timeout=300)
def to_pdf(p, T, out):
    exe = find_browser()
    if not exe or os.environ.get('OPALINE_PDF') == 'office': return None
    out = os.path.abspath(out); os.path.exists(out) and os.remove(out); run(exe, html(p, T), '--no-pdf-header-footer', f'--print-to-pdf={out}'); return out if os.path.exists(out) else None
def to_png(p, T, folder, wide=2000):
    """One picture for each slide."""
    exe = find_browser(); R = []
    for k in range(len(Presentation(p).slides)) if exe else ():
        q = os.path.abspath(os.path.join(folder, f'page-{k + 1:02d}.png')); run(exe, html(p, T, k), '--window-size=1280,720', f'--force-device-scale-factor={wide / 1280}', f'--screenshot={q}'); os.path.exists(q) and R.append(q)
    return R
