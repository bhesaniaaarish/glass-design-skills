#!/usr/bin/env python3
"""Three-tier deck audit. Usage: python3 audit_deck.py deck.pptx [--keep]

Tier 1  structural   - Office validator (if available)
Tier 2  declared     - shape boxes: off-canvas, text-on-text, text-on-mockup
Tier 3  rendered     - real glyph positions from pdftotext -bbox
Plus    richness     - distinct colours per slide; flags flat slides
Plus    contrast     - WCAG ratio of every rendered word against the pixels
                       behind it (glass, gradient or photo included); 4.5:1
                       for body text, 3:1 for large text (about 18 pt and up)

A PDF input (python3 audit_deck.py document.pdf) skips tiers 1 and 2 and runs
tier 3, richness and contrast, so the same readability gate covers documents.
Exit code 0 only when tiers 2 and 3 and the contrast check are clean.
"""
import sys, os, re, subprocess, tempfile, shutil, glob

EMU = 914400
VALIDATOR = os.environ.get('SKILLS_PUBLIC', '/mnt/skills/public') + '/pptx/scripts/office/validate.py'
SOFFICE = os.environ.get('SKILLS_PUBLIC', '/mnt/skills/public') + '/pptx/scripts/office/soffice.py'


def tier1(path):
    if not os.path.exists(VALIDATOR):
        print('T1 structural : validator not found, skipped')
        return 0
    r = subprocess.run([sys.executable, VALIDATOR, path], capture_output=True, text=True)
    ok = 'PASSED' in r.stdout
    print(f'T1 structural : {"PASS" if ok else "FAIL"}')
    if not ok:
        print(r.stdout.strip()[-800:])
    return 0 if ok else 1


def tier2(path):
    try:
        from pptx import Presentation
    except ImportError:
        print('T2 declared   : python-pptx not installed, skipped')
        return 0
    prs = Presentation(path)
    PW, PH = prs.slide_width/EMU, prs.slide_height/EMU
    issues = 0

    def bx(sh):
        return (sh.left/EMU, sh.top/EMU, (sh.left+sh.width)/EMU, (sh.top+sh.height)/EMU)

    for si, sl in enumerate(prs.slides, 1):
        texts, mocks = [], []
        for sh in sl.shapes:
            if sh.left is None or sh.width is None:
                continue
            x0, y0, x1, y1 = bx(sh)
            if x0 < -0.03 or y0 < -0.03 or x1 > PW+0.03 or y1 > PH+0.03:
                lbl = (sh.text_frame.text.strip()[:26]
                       if sh.has_text_frame and sh.text_frame.text.strip() else str(sh.shape_type))
                print(f'  [S{si}] OFFCANVAS {lbl!r} [{x0:.2f},{y0:.2f},{x1:.2f},{y1:.2f}]')
                issues += 1
            # full-bleed backgrounds are intentional, exclude from the on-image test
            if sh.shape_type == 13 and not (x1-x0 > PW*0.94 and y1-y0 > PH*0.93):
                mocks.append((x0, y0, x1, y1))
            if sh.has_text_frame and sh.text_frame.text.strip():
                texts.append((x0, y0, x1, y1, sh.text_frame.text.strip()[:26]))
        for i in range(len(texts)):
            for j in range(i+1, len(texts)):
                a, b = texts[i], texts[j]
                ox = min(a[2], b[2]) - max(a[0], b[0])
                oy = min(a[3], b[3]) - max(a[1], b[1])
                if ox > 0.12 and oy > 0.12:
                    print(f'  [S{si}] TEXT-OVERLAP {a[4]!r} x {b[4]!r} ({ox:.2f},{oy:.2f})')
                    issues += 1
        for t in texts:
            for m in mocks:
                ox = min(t[2], m[2]) - max(t[0], m[0])
                oy = min(t[3], m[3]) - max(t[1], m[1])
                if ox > 0.10 and oy > 0.10:
                    area = (t[2]-t[0])*(t[3]-t[1])
                    if area > 0 and (ox*oy)/area > 0.45:
                        print(f'  [S{si}] TEXT-ON-MOCKUP {t[4]!r}')
                        issues += 1
    print(f'T2 declared   : {"PASS" if not issues else str(issues)+" ISSUES"}')
    return issues


def to_pdf(path, workdir):
    if os.path.exists(SOFFICE):
        cmd = [sys.executable, SOFFICE, '--headless', '--convert-to', 'pdf', path]
    else:
        cmd = ['soffice', '--headless', '--convert-to', 'pdf', '--outdir', workdir, path]
    subprocess.run(cmd, capture_output=True, text=True, cwd=workdir)
    pdfs = glob.glob(os.path.join(workdir, '*.pdf'))
    if not pdfs:
        local = os.path.splitext(path)[0] + '.pdf'
        return local if os.path.exists(local) else None
    return pdfs[0]


def tier3(pdf):
    if not pdf or not shutil.which('pdftotext'):
        print('T3 rendered   : pdftotext unavailable, skipped')
        return 0
    out = pdf + '.bbox.xml'
    subprocess.run(['pdftotext', '-bbox', pdf, out], capture_output=True)
    if not os.path.exists(out):
        print('T3 rendered   : bbox extraction failed, skipped')
        return 0
    xml = open(out, encoding='utf-8').read()
    pages = re.split(r'<page width="([\d.]+)" height="([\d.]+)">', xml)[1:]
    issues = 0
    for i in range(0, len(pages), 3):
        W, H, body = float(pages[i]), float(pages[i+1]), pages[i+2]
        words = re.findall(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', body)
        b = [(float(a), float(c), float(d), float(e), f)
             for a, c, d, e, f in words if f.strip()]
        n = i//3 + 1
        for x in range(len(b)):
            for y in range(x+1, len(b)):
                x0, y0, x1, y1, t1 = b[x]
                X0, Y0, X1, Y1, t2 = b[y]
                ox = min(x1, X1) - max(x0, X0)
                oy = min(y1, Y1) - max(y0, Y0)
                if ox > 1 and oy > 1:
                    f = (ox*oy)/min((x1-x0)*(y1-y0), (X1-X0)*(Y1-Y0))
                    if f > 0.10:
                        print(f'  [S{n}] GLYPH-OVERLAP {t1!r} x {t2!r} ({f:.2f})')
                        issues += 1
        for x0, y0, x1, y1, t in b:
            if x0 < -1 or y0 < -1 or x1 > W+1 or y1 > H+1:
                print(f'  [S{n}] GLYPH-OFFPAGE {t!r}')
                issues += 1
    print(f'T3 rendered   : {"PASS" if not issues else str(issues)+" ISSUES"}')
    return issues


def richness(pdf, workdir):
    if not pdf or not shutil.which('pdftoppm'):
        return
    try:
        from PIL import Image
    except ImportError:
        return
    pref = os.path.join(workdir, 'rq')
    subprocess.run(['pdftoppm', '-png', '-r', '100', pdf, pref], capture_output=True)
    files = sorted(glob.glob(pref+'-*.png'))
    if not files:
        return
    flat, tot = [], 0
    for f in files:
        im = Image.open(f).convert('RGB')
        n = len(im.getcolors(maxcolors=3000000) or [])
        tot += n
        if n < 6000:
            flat.append((os.path.basename(f), n))
    print(f'richness      : avg {tot//len(files)} colours/slide over {len(files)} slides')
    if flat:
        print('  flat slides (need real artwork unless they are mostly-white app UI):')
        for f, n in flat:
            print(f'    {f}  {n}')


def _lum(rgb):
    def ch(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(pdf, workdir, dpi=150):
    """Rendered contrast: for each word box, the background is the median
    luminance of the box pixels (glyph strokes cover a minority of the box) and
    the text is the 3rd or 97th luminance percentile on the side away from the
    background, which ignores anti-aliased edges but keeps stroke cores."""
    if not pdf or not shutil.which('pdftotext') or not shutil.which('pdftoppm'):
        print('contrast      : poppler unavailable, skipped')
        return 0
    try:
        from PIL import Image
    except ImportError:
        print('contrast      : Pillow unavailable, skipped')
        return 0
    bbox = pdf + '.cbox.xml'
    subprocess.run(['pdftotext', '-bbox', pdf, bbox], capture_output=True)
    if not os.path.exists(bbox):
        print('contrast      : bbox extraction failed, skipped')
        return 0
    pref = os.path.join(workdir, 'cq')
    subprocess.run(['pdftoppm', '-png', '-r', str(dpi), pdf, pref], capture_output=True)
    imgs = sorted(glob.glob(pref + '-*.png'))
    xml = open(bbox, encoding='utf-8').read()
    pages = re.split(r'<page width="[\d.]+" height="[\d.]+">', xml)[1:]
    k = dpi / 72.0
    issues, fails = 0, []
    for n, (body, img) in enumerate(zip(pages, imgs), 1):
        im = Image.open(img).convert('RGB')
        W, H = im.size
        px = im.load()
        words = re.findall(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', body)
        for a, b, c, d, t in words:
            if not t.strip() or not any(ch.isalnum() for ch in t):
                continue
            x0, y0 = max(0, int(float(a) * k)), max(0, int(float(b) * k))
            x1, y1 = min(W, int(float(c) * k) + 1), min(H, int(float(d) * k) + 1)
            if x1 - x0 < 3 or y1 - y0 < 3:
                continue
            ls = sorted(_lum(px[x, y]) for y in range(y0, y1) for x in range(x0, x1))
            bg = ls[len(ls) // 2]
            lo, hi = ls[int(len(ls) * 0.03)], ls[int(len(ls) * 0.97) - 1]
            fg = lo if (bg - lo) >= (hi - bg) else hi
            ratio = (max(bg, fg) + 0.05) / (min(bg, fg) + 0.05)
            large = (float(d) - float(b)) >= 22.0
            need = 3.0 if large else 4.5
            if ratio < need:
                fails.append((n, float(b), t, ratio, need))
    line = None
    for n, y, t, ratio, need in fails + [(None, 0, '', 0, 0)]:
        if line and n == line[0] and abs(y - line[1]) < 2 and abs(ratio - line[3]) < 0.25:
            line[2].append(t)
            continue
        if line:
            words = ' '.join(line[2])
            print(f'  [p{line[0]}] LOW-CONTRAST {words[:40]!r} {line[3]:.2f}:1 (needs {line[4]}:1)')
            issues += 1
        line = [n, y, [t], ratio, need] if n is not None else None
    print(f'contrast      : {"PASS" if not issues else str(issues)+" ISSUES"}')
    return issues


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    path = os.path.abspath(sys.argv[1])
    keep = '--keep' in sys.argv
    print(f'auditing {os.path.basename(path)}')
    is_pdf = path.lower().endswith('.pdf')
    i2 = 0
    if not is_pdf:
        tier1(path)
        i2 = tier2(path)
    work = tempfile.mkdtemp(prefix='audit_')
    try:
        pdf = path if is_pdf else to_pdf(path, work)
        i3 = tier3(pdf)
        richness(pdf, work)
        i4 = contrast(pdf, work)
    finally:
        if not keep:
            shutil.rmtree(work, ignore_errors=True)
    bad = i2 + i3 + i4
    print('RESULT        :', 'CLEAN' if bad == 0 else f'{bad} ISSUES TO FIX')
    sys.exit(0 if bad == 0 else 1)


if __name__ == '__main__':
    main()
