#!/usr/bin/env python3
import sys, json, re, subprocess
pdf, heads_f, out = sys.argv[1:4]
heads = json.load(open(heads_f))
n = int(re.search(r'Pages:\s+(\d+)', subprocess.check_output(['pdfinfo', pdf]).decode()).group(1))
pages = []
for i in range(1, n + 1):
    t = subprocess.check_output(['pdftotext', '-f', str(i), '-l', str(i), pdf, '-']).decode('utf-8', 'ignore')
    pages.append(re.sub(r'\s+', ' ', t))
start = next(i for i, t in enumerate(pages) if 'Contents' in t and i > 0) + 1
pm = {}; cur = start
for h in heads:
    title = re.escape(h['title']).replace('\\ ', r'\s+')
    pat = re.compile((re.escape(h['num']) + r'\s+' if h['num'] else '') + title)
    for i in range(cur, n):
        if pat.search(pages[i]):
            pm[h['id']] = i + 1; cur = i; break
    else:
        print('NOT FOUND', h); 
json.dump(pm, open(out, 'w'), indent=1); print('pagemap', len(pm), 'of', len(heads), 'pages', n)
