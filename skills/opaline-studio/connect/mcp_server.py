#!/usr/bin/env python3
"""Opaline as a tool server (MCP over standard input and output). Works in every app that takes MCP servers.
{"mcpServers": {"opaline": {"command": "python", "args": ["/path/to/connect/mcp_server.py"]}}}
Needs nothing but Python. Files are written to the folder named in the call, or to ~/Opaline."""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); ENGINE = next(p for p in (os.path.join(HERE, '..', 'engine'), os.path.join(HERE, '..', 'opaline'), HERE) if os.path.isfile(os.path.join(p, 'opaline.py'))); EX = next((p for p in (os.path.join(HERE, '..', 'examples'), os.path.join(ENGINE, '..', 'examples')) if os.path.isdir(p)), HERE)
S = dict(type='string')
TOOLS = [
    dict(name='opaline_guide', description='How to write a content file: every kind of page, its fields and the design rules. Read it once before the first build.', inputSchema=dict(type='object', properties={})),
    dict(name='opaline_example', description='A working sample of one kind of page, ready to change.', inputSchema=dict(type='object', properties=dict(page=dict(S, description='cover, cards, versus, batch, sequence, lanes, arch, stack, graph, model, board, trend, bridge, flowmap, heat, funnel, matrix, plan, risk, table, phones, journey, moment, text, kinds, combo or end')), required=['page'])),
    dict(name='opaline_build', description='Draws a content file as editable PowerPoint, PDF, Word, Excel, web page, draw.io or PNG and returns the paths. Problems in the content come back in plain words.', inputSchema=dict(type='object', required=['content'], properties=dict(content=dict(type='object', description='{"title": ..., "author": ..., "slides": [...]}'), to=dict(S, description='all, or a list such as pptx,pdf,docx,xlsx,html,drawio,png', default='pptx,pdf'), look=dict(S, description='colour words such as deep teal, or a hex code'), mode=dict(S, enum=['light', 'dark']), texture=S, lines=dict(S, enum=['none', 'cover', 'faint']), paper=dict(S, enum=['portrait', 'mixed', 'landscape'], description='Word pages; portrait unless the person asks'), seed=S, name=S, folder=S)))]


def call(n, a):
    if n == 'opaline_guide': return '\n\n'.join(open(p, encoding='utf-8').read() for p in (os.path.join(HERE, 'prompt.md'), os.path.join(ENGINE, 'PAGES.md')) if os.path.isfile(p))
    if n == 'opaline_example':
        for f in sorted(os.listdir(EX)):
            if f.endswith('.json'):
                for s in json.load(open(os.path.join(EX, f), encoding='utf-8')).get('slides', []):
                    if s.get('page') == a['page']: return json.dumps(s, ensure_ascii=False, indent=1)
        raise ValueError(f'There is no sample of "{a["page"]}".')
    if n == 'opaline_build':
        out = os.path.abspath(os.path.expanduser(a.get('folder') or '~/Opaline')); os.makedirs(out, exist_ok=True)
        with tempfile.TemporaryDirectory() as t:
            f = os.path.join(t, 'content.json'); json.dump(a['content'], open(f, 'w', encoding='utf-8'), ensure_ascii=False); c = [sys.executable, os.path.join(ENGINE, 'opaline.py'), 'build', f, '--to', a.get('to') or 'pptx,pdf', '--out', out]
            for k in ('look', 'texture', 'lines', 'paper', 'seed', 'name'): c += [f'--{k}={a[k]}'] if a.get(k) else []
            c += ['--' + a['mode']] if a.get('mode') in ('light', 'dark') else []; r = subprocess.run(c, capture_output=True, text=True, encoding='utf-8', stdin=subprocess.DEVNULL)
        if r.returncode and not r.stdout.strip(): raise ValueError((r.stderr or 'It could not be drawn.')[-1500:])
        return r.stdout
    raise ValueError(f'There is no tool called {n}.')
def answer(m):
    k = m.get('method')
    if k == 'initialize': return dict(protocolVersion=m.get('params', {}).get('protocolVersion', '2025-06-18'), capabilities=dict(tools={}), serverInfo=dict(name='opaline', version='2.0.1'))
    if k == 'tools/list': return dict(tools=TOOLS)
    if k == 'ping': return {}
    if k == 'tools/call':
        try: return dict(content=[dict(type='text', text=call(m['params']['name'], m['params'].get('arguments') or {}))])
        except Exception as e: return dict(content=[dict(type='text', text=str(e))], isError=True)
    raise KeyError(k)


for s in (sys.stdin, sys.stdout): s.reconfigure(encoding='utf-8')
for line in sys.stdin:
    if not line.strip(): continue
    m = json.loads(line)
    if 'id' not in m: continue
    try: r = dict(jsonrpc='2.0', id=m['id'], result=answer(m))
    except KeyError as e: r = dict(jsonrpc='2.0', id=m['id'], error=dict(code=-32601, message=f'Unknown method {e}'))
    print(json.dumps(r, ensure_ascii=False), flush=True)
