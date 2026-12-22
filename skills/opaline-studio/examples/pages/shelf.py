# pages/shelf.py            {"page": "shelf", "title": "...", "items": [["Basil", 12], ["Mint", 7]]}
from kit import *
from deck import head

def check(d, say):                      # optional: say what is missing, in plain words
    d.get('items') or say('shelf needs "items"')

def draw(s, d, k):                      # s slide, d this page's content, k its number
    head(s, d, k)                       # title and lead
    n = len(d['items']); w = (12.09 - .16 * (n - 1)) / n
    for i, (name, v) in enumerate(d['items']):
        x = .62 + i * (w + .16); pane(s, name, x, 1.6, w, 5.2, .2)
        s.text(name + ' value', x + .3, 2.0, w - .6, 1.2, [para(big(str(v), 60, 'ink'))])
        s.text(name + ' name', x + .3, 3.2, w - .6, .5, [para(run(name, 18, 'ink', True))])
