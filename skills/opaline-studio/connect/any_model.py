#!/usr/bin/env python3
"""Ask any AI for a deck and build it. The model only writes the content file; the engine draws it on this computer.

  python any_model.py "A 6 page deck on our rooftop farm" --ai gemini --model <name>
  python any_model.py brief.txt --ai sarvam --to pptx,docx,html
  python any_model.py "..." --ai local --model llama3.3            Ollama, LM Studio or vLLM; no key
  python any_model.py "..." --url https://your-gateway/v1 --key-name MY_KEY --model <name>

The key is read from the environment (GEMINI_API_KEY and so on). It is never written anywhere."""
import argparse, json, os, re, subprocess, sys, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = next((p for p in (os.path.join(HERE, '..', 'engine'), os.path.join(HERE, '..', 'opaline'), HERE) if os.path.isfile(os.path.join(p, 'opaline.py'))), None)
AI = {  # name: (address, name of the key, model when none is given)
    'openai': ('https://api.openai.com/v1', 'OPENAI_API_KEY', None), 'claude': ('https://api.anthropic.com/v1', 'ANTHROPIC_API_KEY', 'claude-opus-5-6'),
    'gemini': ('https://generativelanguage.googleapis.com/v1beta/openai', 'GEMINI_API_KEY', None), 'sarvam': ('https://api.sarvam.ai/v1', 'SARVAM_API_KEY', 'sarvam-105b'),
    'deepseek': ('https://api.deepseek.com/v1', 'DEEPSEEK_API_KEY', None), 'mistral': ('https://api.mistral.ai/v1', 'MISTRAL_API_KEY', None), 'grok': ('https://api.x.ai/v1', 'XAI_API_KEY', None),
    'groq': ('https://api.groq.com/openai/v1', 'GROQ_API_KEY', None), 'kimi': ('https://api.moonshot.ai/v1', 'MOONSHOT_API_KEY', None), 'openrouter': ('https://openrouter.ai/api/v1', 'OPENROUTER_API_KEY', None),
    'local': ('http://localhost:11434/v1', None, None)}


def ask(url, key, model, talk):
    claude = 'api.anthropic.com' in url; head = {'Content-Type': 'application/json'}
    if claude: head.update({'x-api-key': key, 'anthropic-version': '2023-06-01'}); body = dict(model=model, max_tokens=32000, system=talk[0]['content'], messages=talk[1:]); url += '/messages'
    else:
        if key: head['Authorization'] = 'Bearer ' + key
        if key and 'sarvam.ai' in url: head['api-subscription-key'] = key
        body = dict(model=model, messages=talk); url += '/chat/completions'
    try: r = json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), head), timeout=600))
    except urllib.error.HTTPError as e: sys.exit(f'{e.code} from {url}: {e.read().decode(errors="replace")[:600]}')
    return ''.join(q.get('text', '') for q in r['content']) if claude else r['choices'][0]['message']['content']
def content(t):
    """The first JSON object in the answer."""
    t = re.sub(r'<think>.*?</think>', '', t, flags=re.S); return json.JSONDecoder().raw_decode(t[t.index('{'):])[0]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('brief'); a.add_argument('--ai', choices=sorted(AI), default='openai'); a.add_argument('--model'); a.add_argument('--url'); a.add_argument('--key-name'); a.add_argument('--to', default='pptx,pdf'); a.add_argument('--out', default='out'); a.add_argument('--tries', type=int, default=3); z, rest = a.parse_known_args()
    url, kn, md = AI[z.ai]; url = (z.url or url).rstrip('/'); kn = z.key_name or (None if z.url else kn); md = z.model or md; key = os.environ.get(kn, '') if kn else ''
    if not md: a.error(f'name a model for {z.ai} with --model')
    if kn and not key: a.error(f'set {kn} in the environment first')
    if not ENGINE: sys.exit('The engine folder is not beside this file.')
    brief = open(z.brief, encoding='utf-8').read() if os.path.isfile(z.brief) else z.brief; guide = open(os.path.join(HERE, 'prompt.md'), encoding='utf-8').read() + '\n\n' + open(os.path.join(ENGINE, 'PAGES.md'), encoding='utf-8').read(); talk = [dict(role='system', content=guide), dict(role='user', content=brief)]; os.makedirs(z.out, exist_ok=True); f = os.path.join(z.out, 'content.json')
    for n in range(z.tries):
        t = ask(url, key, md, talk)
        try: spec = content(t); json.dump(spec, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        except ValueError as e: talk += [dict(role='assistant', content=t), dict(role='user', content=f'That was not valid JSON ({e}). Send only the JSON object.')]; continue
        r = subprocess.run([sys.executable, os.path.join(ENGINE, 'opaline.py'), 'build', f, '--to', z.to, '--out', z.out, *rest], capture_output=True, text=True, encoding='utf-8')
        if r.returncode == 0: print(r.stdout); return
        print(f'Try {n + 1}: {(r.stderr or r.stdout)[-600:]}', file=sys.stderr); talk += [dict(role='assistant', content=t), dict(role='user', content='The engine could not draw it:\n' + (r.stderr or r.stdout)[-1500:] + '\nSend the whole corrected JSON object.')]
    sys.exit(f'No finished deck after {z.tries} tries. The last content file is {f}.')
if __name__ == '__main__': main()
