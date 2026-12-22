"""Makes the engine ready on any computer. Pure Python packages travel with it in vendor/. The three that are built for
each system (numpy, Pillow, lxml) are used if they are there and fetched once, into a private folder, if they are not.
A saved skill has room for 200 files only, so it comes without vendor/: there the same versions are used if they are installed and fetched once if not.
A vendor.zip beside this file works too; it is opened once into that folder."""
import importlib.util, os, subprocess, sys, zipfile, zlib

HERE = os.path.dirname(os.path.abspath(__file__)); BUILT = {'numpy': 'numpy>=1.24', 'PIL': 'pillow>=10', 'lxml': 'lxml>=4.9'}
PURE = {'pptx': 'python-pptx>=1.0.2', 'docx': 'python-docx>=1.2.0', 'openpyxl': 'openpyxl>=3.1.5', 'xlsxwriter': 'XlsxWriter>=3.2.9', 'fontTools': 'fonttools>=4.59.2'}


def ready():
    if sys.version_info < (3, 10): sys.exit(f'Opaline needs Python 3.10 or later. This is {sys.version.split()[0]}.')
    base = os.environ.get('OPALINE_CACHE') or os.path.join(os.environ.get('LOCALAPPDATA') or os.environ.get('XDG_CACHE_HOME') or os.path.join(os.path.expanduser('~'), '.cache'), 'opaline'); own = os.path.join(base, f'py{sys.version_info[0]}{sys.version_info[1]}')
    v = os.path.join(HERE, 'vendor'); z = v + '.zip'
    if not os.path.isdir(v) and os.path.isfile(z):
        v = os.path.join(base, f'vendor-{zlib.crc32(open(z, "rb").read()):08x}')
        if not os.path.isdir(v): part = f'{v}.{os.getpid()}'; zipfile.ZipFile(z).extractall(part); os.path.isdir(v) or os.replace(part, v)
    if os.path.isdir(v) and v not in sys.path: sys.path.insert(1, v)
    if os.path.isdir(own) and own not in sys.path: sys.path.append(own)
    ALL = BUILT if os.path.isdir(v) else {**BUILT, **PURE}; need = [k for k in ALL if importlib.util.find_spec(k) is None]
    if not need: return
    names = [ALL[k] for k in need]
    if os.environ.get('OPALINE_OFFLINE'): sys.exit('Missing: ' + ', '.join(names) + '. Install them with: python -m pip install ' + ' '.join(f'"{n}"' for n in names))
    print('First run: fetching ' + ', '.join(names), file=sys.stderr); os.makedirs(own, exist_ok=True)
    r = subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', '--disable-pip-version-check', '--target', own, *names], capture_output=True, text=True)
    if own not in sys.path: sys.path.append(own)
    importlib.invalidate_caches()
    if r.returncode or any(importlib.util.find_spec(k) is None for k in need): sys.exit('Could not fetch ' + ', '.join(names) + '. With a connection, run: python -m pip install ' + ' '.join(f'"{n}"' for n in names) + '\n' + r.stderr[-400:])


ready()
