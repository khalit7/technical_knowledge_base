"""The page that the lesson follows, PMC4059661 page 5: its lines with their boxes in the order in which the file stores them and in the order of their height,
the characters of one table row with their places and fonts, and small pictures of the page (digital and scan). CPU. Writes feature.json and ../../img/*.webp."""
import collections, pdfplumber
from PIL import Image
from common import *
ID = 'PMC4059661'; IMG = f'{HERE}/../../img'
pg = pdfplumber.open(path(f'pdf/digital/{ID}.pdf')).pages[0]; C = pg.chars; L = []
for c in C:                                                   # a new line starts when the next stored character is not on the same height, or jumps to the left
    t = round(c['bottom'], 1)
    if L and abs(L[-1]['b'] - t) < 3.5 and c['x0'] >= L[-1]['r'] - 3 and c['x0'] - L[-1]['r'] < 90: q = L[-1]; q['text'] += (' ' if c['x0'] - q['r'] > 1.2 else '') + c['text']; q['r'] = c['x1']; q['t'] = min(q['t'], c['top'])
    else: L.append({'text': c['text'], 'l': c['x0'], 'r': c['x1'], 't': c['top'], 'b': t})
stored = [[round(q['l'], 1), round(q['t'], 1), round(q['r'], 1), round(q['b'], 1), q['text']] for q in L]
height = sorted(range(len(L)), key=lambda i: (round(L[i]['b'] / 4), L[i]['l']))
row = [c for c in C if 640 < c['top'] < 720 and abs(c['bottom'] - max(x['bottom'] for x in C if x['text'] == 'V' and 690 < x['top'] < 706)) < 3.5]
out = {'id': ID, 'size': [round(pg.width, 1), round(pg.height, 1)], 'characters': len(C), 'fonts': len({c['fontname'] for c in C}), 'lines': stored, 'by height': height, 'row IV': [[c['text'], round(c['x0'], 1), round(c['top'], 1), c['fontname'].split('+')[1]] for c in row],
       'the ± font': collections.Counter(c['text'] for c in C if c['fontname'].endswith('AdvP3D3256')), 'characters in the scan': len(pdfplumber.open(path(f'pdf/scan/{ID}.pdf')).pages[0].chars)}
os.makedirs(IMG, exist_ok=True)
for v in VERSIONS: im = Image.open(path(f'png/{v}/{ID}.png')).convert('RGB'); im.resize((1100, round(1100 * im.height / im.width)), Image.LANCZOS).save(f'{IMG}/page_{v}.webp', quality=62, method=6)
im = Image.open(path(f'png/digital/{ID}.png')).convert('RGB'); s = im.width / pg.width; im.crop([round(x * s) for x in (54, 613, 556, 736)]).save(f'{IMG}/table3.webp', quality=80, method=6)
json.dump(out, open(f'{HERE}/feature.json', 'w'), ensure_ascii=False); print(len(stored), 'lines', out['row IV'], out['the ± font'], out['characters in the scan'])
for i, q in enumerate(stored[:6] + stored[-14:]): print(q)
