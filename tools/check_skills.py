#!/usr/bin/env python3
"""Check every skills/*/SKILL.md header and the Claude Code plugin manifests. Exit 1 on any problem."""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
bad = []
for name in sorted(os.listdir(os.path.join(ROOT, 'skills'))):
    p = os.path.join(ROOT, 'skills', name, 'SKILL.md')
    if not os.path.isfile(p):
        continue
    m = re.match(r'^---\n(.*?)\n---\n', open(p, encoding='utf-8').read(), re.S)
    if not m:
        bad.append(f'{name}: no front matter'); continue
    fm = dict(re.findall(r'^(\w[\w-]*):\s*"?(.*?)"?\s*$', m.group(1), re.M))
    if fm.get('name') != name: bad.append(f'{name}: name does not match folder')
    if not re.fullmatch(r'[a-z0-9-]{1,64}', fm.get('name', '')): bad.append(f'{name}: name must be lowercase letters, digits and hyphens')
    d = fm.get('description', '')
    if not d or len(d) > 1024 or '<' in d or '>' in d: bad.append(f'{name}: description missing, too long or has angle brackets')
    print(f'ok  skill {name}')
for f in ('plugin.json', 'marketplace.json'):
    p = os.path.join(ROOT, '.claude-plugin', f)
    try:
        json.load(open(p)); print(f'ok  .claude-plugin/{f}')
    except Exception as e:
        bad.append(f'.claude-plugin/{f}: {e}')
for b in bad: print('FAIL', b)
sys.exit(1 if bad else 0)
