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

def upright(s, d):                      # optional: the same page for an upright Word page, drawn at real size
    for i, (name, v) in enumerate(d['items']):              # 6.67 inches wide from x .62, down from y 1.60, at most 7.6 high
        y = 1.6 + i * 1.2; pane(s, name, .62, y, 6.67, 1.05, .2)
        s.text(name + ' value', .9, y, 1.6, 1.05, [para(big(str(v), 40, 'ink'))], 'ctr')
        s.text(name + ' name', 2.6, y, 4.4, 1.05, [para(run(name, 16, 'ink', True))], 'ctr')
