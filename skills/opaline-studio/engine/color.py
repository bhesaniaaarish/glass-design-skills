"""Colour: names, words and OKLCH maths."""
import math, re
# hue, richness, accent hue, accent chroma, partner
C = {
 'graphite': (255, .22, 262, .150, 'champagne'), 'onyx': (270, .05, 262, .02, 'silver'), 'titanium': (75, .14, 65, .055, 'steel'), 'silver': (250, .08, 250, .04, 'steel'), 'pearl': (90, .06, 255, .12, 'champagne'), 'slate': (245, .34, 245, .10, 'silver'),
 'midnight': (268, .62, 262, .16, 'silver'), 'navy': (260, .66, 258, .15, 'champagne'), 'royal': (259, .92, 259, .17, 'champagne'), 'sapphire': (256, .95, 252, .17, 'silver'), 'azure': (240, .85, 240, .15, 'silver'), 'ice': (225, .40, 232, .12, 'steel'),
 'ocean': (215, .70, 215, .11, 'champagne'), 'teal': (195, .62, 190, .10, 'champagne'), 'jade': (170, .55, 168, .12, 'champagne'), 'emerald': (162, .58, 160, .13, 'champagne'), 'forest': (150, .50, 150, .11, 'gold'), 'sage': (140, .24, 145, .07, 'champagne'), 'olive': (115, .40, 112, .09, 'gold'),
 'champagne': (85, .30, 82, .085, 'steel'), 'gold': (85, .45, 84, .125, 'silver'), 'amber': (65, .55, 62, .14, 'steel'), 'copper': (48, .50, 48, .115, 'champagne'), 'bronze': (62, .42, 64, .085, 'champagne'), 'mocha': (55, .30, 58, .065, 'champagne'), 'sand': (80, .20, 75, .07, 'teal'),
 'terracotta': (38, .50, 38, .13, 'sand'), 'crimson': (22, .62, 22, .17, 'champagne'), 'burgundy': (12, .60, 14, .14, 'gold'), 'plum': (330, .48, 328, .12, 'champagne'), 'rose': (5, .35, 8, .11, 'silver'), 'violet': (295, .70, 292, .16, 'silver'), 'indigo': (278, .85, 274, .17, 'silver'), 'lavender': (300, .30, 296, .10, 'steel')}
C['steel'] = (248, .28, 248, .060, 'champagne')
def ok(L, c, h):
    """OKLCH to sRGB hex, easing chroma down until the colour fits."""
    a = math.radians(h)
    while True:
        A, B = c * math.cos(a), c * math.sin(a); l, m, s = (L + .3963377774 * A + .2158037573 * B) ** 3, (L - .1055613458 * A - .0638541728 * B) ** 3, (L - .0894841775 * A - 1.291485548 * B) ** 3
        rgb = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s)
        if all(-.002 <= v <= 1.002 for v in rgb) or c < .002: break
        c *= .94
    return ''.join(f'{round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)):02X}' for v in (min(1, max(0, v)) for v in rgb))
def lch(hx):
    r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)); r, g, b = ((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (r, g, b))
    l, m, s = (.4122214708 * r + .5363325363 * g + .0514459929 * b) ** (1 / 3), (.2119034982 * r + .6806995451 * g + .1073969566 * b) ** (1 / 3), (.0883024619 * r + .2817188376 * g + .6299787005 * b) ** (1 / 3)
    L, A, B = .2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s
    return L, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360
def lum(h): return sum(k * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))))
def ratio(a, b): a, b = sorted((lum(a), lum(b))); return (b + .05) / (a + .05)
WORDS = {'black': 'onyx', 'charcoal': 'graphite', 'grey': 'slate', 'gray': 'slate', 'white': 'pearl', 'ivory': 'pearl', 'cream': 'sand', 'beige': 'sand', 'blue': 'royal', 'sky': 'azure', 'cyan': 'ocean', 'turquoise': 'teal', 'aqua': 'teal', 'green': 'emerald', 'mint': 'jade', 'yellow': 'gold', 'golden': 'gold', 'orange': 'copper', 'saffron': 'amber', 'brown': 'mocha', 'coffee': 'mocha', 'chocolate': 'mocha', 'red': 'crimson', 'maroon': 'burgundy', 'wine': 'burgundy', 'pink': 'rose', 'purple': 'violet', 'lilac': 'lavender', 'metal': 'titanium', 'steel': 'steel', 'platinum': 'silver', 'salmon': 'terracotta', 'coral': 'terracotta', 'peach': 'terracotta', 'apricot': 'amber', 'tangerine': 'copper', 'rust': 'copper', 'brick': 'terracotta', 'clay': 'terracotta', 'ruby': 'crimson', 'scarlet': 'crimson', 'cherry': 'crimson', 'mustard': 'gold', 'lemon': 'gold', 'honey': 'amber', 'tan': 'sand', 'khaki': 'olive', 'lime': 'olive', 'moss': 'olive', 'pine': 'forest', 'bottle': 'forest', 'seafoam': 'jade', 'petrol': 'teal', 'cobalt': 'royal', 'denim': 'steel', 'ink': 'midnight', 'magenta': 'plum', 'fuchsia': 'plum', 'aubergine': 'plum', 'mauve': 'lavender', 'grape': 'violet', 'blush': 'rose', 'espresso': 'mocha', 'walnut': 'mocha', 'lead': 'graphite', 'anthracite': 'graphite'}
PLAIN = {'light', 'white', 'bright', 'daylight', 'dark', 'deep', 'rich', 'vivid', 'soft', 'calm', 'quiet', 'plain', 'smoked', 'pale', 'warm', 'cool', 'and', 'with', 'on', 'a', 'in', 'of', 'the', 'glass'}
def strange(words):
    """Words in a look that name no colour known here."""
    from texture import ALL
    return [w for w in re.findall(r'(?<![#0-9a-z])[a-z]+', (words or '').lower()) if w not in C and w not in WORDS and w not in PLAIN and w not in ALL and w not in ('stone', 'smoke', 'mist')]
MOOD = {'board': 'navy', 'regulator': 'navy', 'formal': 'navy', 'bank': 'midnight', 'payment': 'royal', 'trust': 'navy', 'technology': 'graphite', 'technical': 'graphite', 'engineering': 'steel', 'security': 'onyx', 'luxury': 'onyx', 'premium': 'graphite', 'royal': 'royal', 'wedding': 'champagne', 'invitation': 'champagne', 'festive': 'copper', 'health': 'teal', 'medical': 'ice', 'nature': 'forest', 'sustainability': 'forest', 'farm': 'olive', 'welfare': 'jade', 'education': 'sapphire', 'legal': 'burgundy', 'calm': 'sage', 'warm': 'bronze', 'fresh': 'jade', 'minimal': 'pearl', 'clean': 'pearl', 'community': 'terracotta'}
