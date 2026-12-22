"""Makes the engine ready on any computer.

The pure Python packages travel with it as the official, unchanged wheels in wheels/, checked against SHA256SUMS and unpacked once into a
private folder. numpy, Pillow and lxml are built for each system: they are used if they are there, taken from a wheels folder if one holds
them, and fetched once if not. With wheels for your system in place nothing is ever fetched. A vendor/ folder with unpacked packages works too.
"""
import hashlib, importlib.util, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); BUILT = {'numpy': 'numpy>=1.24', 'PIL': 'pillow>=10', 'lxml': 'lxml>=4.9'}
PURE = {'pptx': 'python-pptx>=1.0.2', 'docx': 'python-docx>=1.2.0', 'openpyxl': 'openpyxl>=3.1.5', 'xlsxwriter': 'XlsxWriter>=3.2.9', 'fontTools': 'fonttools>=4.59.2'}


def wheels():
    """Folders of packages, here or up to three folders above, whose files match their SHA256SUMS."""
    out = []
    for w in (os.environ.get('OPALINE_WHEELS', ''), *(os.path.normpath(os.path.join(HERE, *['..'] * i, 'wheels')) for i in range(4))):
        if not w or not os.path.isdir(w) or w in out: continue
        s = os.path.join(w, 'SHA256SUMS')
        if os.path.isfile(s):
            with open(s, encoding='utf-8') as f: sums = dict(reversed(l.split()) for l in f if l.strip())
            for n in os.listdir(w):
                if n.endswith('.whl'):
                    with open(os.path.join(w, n), 'rb') as f: h = hashlib.sha256(f.read()).hexdigest()
                    if sums.get(n) != h: sys.exit(f'{n} in {w} does not match SHA256SUMS. Get a fresh copy of Opaline.')
        out.append(w)
    return out


def ready():
    if sys.version_info < (3, 10): sys.exit(f'Opaline needs Python 3.10 or later. This is {sys.version.split()[0]}.')
    base = os.environ.get('OPALINE_CACHE') or os.path.join(os.environ.get('LOCALAPPDATA') or os.environ.get('XDG_CACHE_HOME') or os.path.join(os.path.expanduser('~'), '.cache'), 'opaline'); own = os.path.join(base, f'py{sys.version_info[0]}{sys.version_info[1]}'); v = os.path.join(HERE, 'vendor')
    if os.path.isdir(v) and v not in sys.path: sys.path.insert(1, v)
    if os.path.isdir(own) and own not in sys.path: sys.path.append(own)
    ALL = {**BUILT, **PURE}; need = [k for k in ALL if importlib.util.find_spec(k) is None]
    if not need: return
    names = [ALL[k] for k in need]; W = [q for w in wheels() for q in ('--find-links', w)]; ask = 'python -m pip install ' + ' '.join(f'"{n}"' for n in names)
    pip = lambda *how: subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', '--disable-pip-version-check', '--target', own, *how, *names], capture_output=True, text=True)
    print('First run: getting ' + ', '.join(names) + ' ready', file=sys.stderr); os.makedirs(own, exist_ok=True); r = pip('--no-index', *W) if W else None      # without a connection first
    if r is None or r.returncode:
        if os.environ.get('OPALINE_OFFLINE'): sys.exit(f'Missing: {", ".join(names)}. With a connection, run: {ask}')
        r = pip(*W)
    if own not in sys.path: sys.path.append(own)
    importlib.invalidate_caches()
    if r.returncode or any(importlib.util.find_spec(k) is None for k in need): sys.exit(f'Could not get {", ".join(names)} ready. With a connection, run: {ask}\n{r.stderr[-400:]}')


ready()
