"""Forty-eight named looks, half dark and half light. Any other words, any hex colour and any seed also work."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os
from color import ratio
from light import direction, field, palette, seed_of
DARK = ['graphite', 'onyx', 'charcoal and gold', 'smoke and teal', 'slate', 'midnight', 'navy and champagne', 'sapphire', 'royal', 'azure', 'ocean', 'deep teal', 'jade', 'emerald', 'forest and gold', 'olive', 'amber', 'copper', 'bronze', 'mocha', 'burgundy and gold', 'plum', 'violet and silver', 'indigo']
LIGHT = ['pearl', 'ivory', 'silver', 'mist', 'stone', 'white and navy', 'light sapphire', 'light azure', 'light ice', 'light ocean', 'light teal', 'light jade', 'light emerald', 'light sage', 'light olive', 'light gold', 'light amber', 'light copper', 'light terracotta', 'light mocha', 'light burgundy', 'light plum', 'light violet', 'light indigo']
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')


def audit(T):
    """Worst text contrast on a panel. Large words need 3, the rest need 4.5."""
    P = T['scheme']; bg = [P['dk2'], P['dk1']] if T['dark'] else ['FFFFFF', P['lt2']]; tx = dict(ink=P['lt1' if T['dark'] else 'dk1'], soft=P['lt2' if T['dark'] else 'dk2'], accent=P['accent1'], highlight=P['accent3'], good=P['accent6']); return min((round(ratio(c, b), 2), n) for n, c in tx.items() for b in bg)
def sheet(names, light, out, cols=4, text='Opaline', w=560, h=315):
    """A contact sheet to choose from."""
    f = lambda n, z: ImageFont.truetype(os.path.join(FONTS, n), z); rows = -(-len(names) // cols); S = Image.new('RGB', (cols * (w + 20) + 20, rows * (h + 62) + 20), (246, 247, 249) if light else (12, 14, 18)); D = ImageDraw.Draw(S); hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    for i, n in enumerate(names):
        L = direction(text, n, light=light); T = palette(L); P = T['scheme']; x, y = 20 + i % cols * (w + 20), 20 + i // cols * (h + 62); im = Image.fromarray(field(w * 2, h * 2, L['pal'], L['seed'], light, 'front', 'left')).resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im, 'RGBA'); ink, acc, hi = (hx(P[k]) for k in ('dk1' if light else 'lt1', 'accent1', 'accent3'))
        d.text((30, 40), 'Paid in', font=f('OpalineLight.ttf', 46), fill=ink); d.text((30, 92), '1.8 seconds', font=f('Carlito-Bold.ttf', 46), fill=acc); px, py, pw, ph = 330, 40, 200, 235; d.rounded_rectangle((px, py, px + pw, py + ph), 16, fill=(255, 255, 255, 215) if light else (*hx(P['dk1']), 205), outline=(255, 255, 255, 90)); v = [46, 58, 52, 74, 88, 118]
        [d.rectangle((px + 20 + j * 28, py + 165 - q, px + 40 + j * 28, py + 165), fill=hi if j == 5 else hx(P['accent2'])) for j, q in enumerate(v)]; d.line((px + 18, py + 166, px + pw - 14, py + 166), fill=(*ink, 120)); [d.rectangle((px + 20 + j * 34, py + 186, px + 46 + j * 34, py + 212), fill=hx(P[k])) for j, k in enumerate(('accent1', 'accent2', 'accent5', 'accent6', 'accent3'))]; d.text((30, 236), 'Colour leads the eye', font=f('Carlito-Regular.ttf', 21), fill=ink)
        m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 28, fill=255); S.paste(im, (x, y), m.resize((w, h), Image.LANCZOS)); D.text((x + 4, y + h + 12), n, font=f('Carlito-Bold.ttf', 25), fill=(24, 28, 36) if light else (235, 238, 244))
    S.save(out, quality=92); return out
