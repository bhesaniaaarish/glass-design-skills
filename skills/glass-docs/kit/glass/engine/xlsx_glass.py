#!/usr/bin/env python3
"""Glass Family workbook styler: applies a theme to every sheet of an .xlsx (openpyxl).
Header navy 263779 with white bold text and a theme-accent bottom rule, frozen header and key column,
zebra rows in the theme zebra, DCE3F0 row rules, status cells as tint fills, widths fitted to content,
landscape fit-to-width print, a glass-tinted title band when the sheet has a title row.
Usage: python3 xlsx_glass.py in.xlsx out.xlsx --theme pearl [--title-row] [--status-col Status]
"""
import json, os, sys
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
HERE = os.path.dirname(os.path.abspath(__file__))
STATUS = {'pass': 'E8F4EC', 'done': 'E8F4EC', 'success': 'E8F4EC', 'live': 'E8F4EC', 'open': 'FDF1E6', 'pending': 'FDF1E6', 'in progress': 'FDF1E6', 'wip': 'FDF1E6', 'fail': 'FBEAEA', 'blocked': 'FBEAEA', 'rejected': 'FBEAEA'}

def theme(tid):
    db = json.load(open(os.path.join(HERE, '..', 'themes.json')))
    return next(t for t in db['themes'] if t['id'] == tid)

def style(src, out, tid='pearl', title_row=False, status_col=None):
    t = theme(tid); d = t['doc']; wb = load_workbook(src)
    thin = Side(style='thin', color='DCE3F0'); accent = Side(style='medium', color=d['rule'])
    for ws in wb.worksheets:
        if ws.max_row < 1: continue
        h = 2 if title_row else 1
        if title_row:
            c = ws.cell(1, 1); c.font = Font(name='Calibri', size=16, bold=True, color='1B2A5E')
            for col in range(1, ws.max_column + 1): ws.cell(1, col).fill = PatternFill('solid', fgColor=d['head'])
            ws.row_dimensions[1].height = 30
        st_idx = None
        for col in range(1, ws.max_column + 1):
            c = ws.cell(h, col); c.font = Font(name='Calibri', size=10, bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='263779')
            c.alignment = Alignment(vertical='center', wrap_text=True); c.border = Border(bottom=accent)
            if status_col and str(c.value).strip().lower() == status_col.lower(): st_idx = col
        ws.row_dimensions[h].height = 26
        for r in range(h + 1, ws.max_row + 1):
            for col in range(1, ws.max_column + 1):
                c = ws.cell(r, col); c.font = Font(name='Calibri', size=10, color='17213A', bold=(col == 1))
                c.fill = PatternFill('solid', fgColor=d['zebra'] if (r - h) % 2 == 0 else 'FFFFFF')
                c.border = Border(bottom=thin); c.alignment = Alignment(vertical='top', wrap_text=True)
            if st_idx:
                v = str(ws.cell(r, st_idx).value or '').strip().lower()
                if v in STATUS: ws.cell(r, st_idx).fill = PatternFill('solid', fgColor=STATUS[v])
        for col in range(1, ws.max_column + 1):
            L = max((len(str(ws.cell(r, col).value or '')) for r in range(h, min(ws.max_row, 400) + 1)), default=8)
            ws.column_dimensions[ws.cell(h, col).column_letter].width = max(10, min(60, L * 1.1 + 2))
        ws.freeze_panes = ws.cell(h + 1, 2); ws.sheet_view.showGridLines = False
        ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.properties.keywords = f'glass:{tid}'; wb.save(out); return out

if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, dft=None: a[a.index('--' + k) + 1] if '--' + k in a else dft
    print('styled', style(a[0], a[1], opt('theme', 'pearl'), '--title-row' in a, opt('status-col')))
