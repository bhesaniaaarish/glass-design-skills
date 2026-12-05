import sys, re, subprocess
pdf = sys.argv[1]
t = subprocess.check_output(['pdftotext', pdf, '-']).decode('utf-8', 'ignore')
flat = re.sub(r'\s+', ' ', t)
notice_start = flat.find('The information shared under this document')
notice_end = flat.find('Other names may be trademarks of their respective owners.')
scrub = flat[:notice_start] + flat[notice_end:] if notice_start >= 0 else flat
checks = {
 'em/en dash': r'[–—]', 'certainly': r'\bcertainly\b', 'delve': r'\bdelv', 'leverage': r'\bleverag', 'robust': r'\brobust\b', 'seamless': r'\bseamless',
 "worth noting": r"worth noting", 'in conclusion': r'\bin conclusion\b', 'hope this helps': r'hope this helps', 'great question': r'great question',
 'this document': r'this document', 'this note': r'\bthis (concept )?note\b', 'this report': r'this report', 'as shown': r'as shown', 'table below': r'(table|figure) below',
 'Source': r'\bSource\b', 'unverified': r'unverified', 'R1/R2/R3': r'\bR[123]\b', 'TSD': r'\bTSD\b', 'SOP': r'\bSOP\b', 'FCNR': r'FCNR', 'Swiss': r'\b(Swiss|SBA|SNB|SIC|CHF|Sygnum|UBS|PostFinance|Ethereum|ERC-?20)\b',
}
bad = 0
for k, p in checks.items():
    m = re.findall(p, scrub, flags=re.I if k not in ('Source', 'TSD', 'SOP', 'R1/R2/R3', 'Swiss') else 0)
    if m: bad += 1; print('HIT', k, len(m), [scrub[max(0, mm.start()-50):mm.end()+50] for mm in list(re.finditer(p, scrub, flags=re.I if k not in ('Source','TSD','SOP','R1/R2/R3','Swiss') else 0))[:3]])
print('sweep', 'CLEAN' if not bad else f'{bad} categories hit')
