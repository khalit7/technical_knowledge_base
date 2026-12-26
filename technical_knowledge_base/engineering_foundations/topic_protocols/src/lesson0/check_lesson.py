"""Lesson 0's checks: every number of the Reading tab is the one measured (l0.json, curl.out) or follows by hand; the code and output shown are the files';
the move kept every address: each id of the page before the course (ids.txt, "tab id") is still on the page, in Advanced or its own tab.
usage: python3 lesson0/check_lesson.py   (from src/, after build.sh)"""
import html, json, re
from pathlib import Path
here = Path(__file__).resolve().parent; src = here.parent; bad = 0
page = (src.parent / 'index.html').read_text(); t = page[page.index('id="t-read"'):page.index('id="t-adv"')]
def no(*a):
    global bad
    print(*a); bad += 1
plain = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
text = plain(re.sub(r'<style.*?</style>', ' ', t, flags=re.S)); out = (here / 'ask.out').read_text()
for pid, f in (('l0-ac', 'ask.py'), ('l0-ao', 'ask.out'), ('l0-co', 'curl.out')):
    s = html.unescape(re.sub(r'<[^>]+>', '', re.search(rf'<pre[^>]*id="{pid}">(.*?)</pre>', t, re.S).group(1))).strip()
    if s != (here / f).read_text().strip(): no('page differs from', f)
T = [int(x) for x in re.findall(r'^ *(\d+) ms', out, re.M)]; name, con, key, *p1 = T[:8]; p2 = T[8:]
if not (len(p1) == len(p2) == 5): no('ask.out has another shape')
trip, model, gap = 80, 200, 50; first, again = 4 * trip + model, trip + model
facts = {f'she waits {p2[0]} ms': 1, f'Ana waits {p1[0]} ms': 1, f'{p1[0]} − {p2[0]} = {p1[0]-p2[0]} ms': 1, f'4 × 80 + 200 = {first} ms': first == 520, f'1 × 80 + 200 = {again} ms': again == 280, f'520 + 4 × 50 = {first + 4*gap} ms': 1,
  '137 + 14 = 151 bytes': len(',"stream":true') == 14, '151 × 8 = 1,208': 151 * 8 == 1208, '= 0.000024 s': round(1208 / 5e7, 6) == .000024, '480 + 4 × 50 = 680 ms': 1, '9 × 16 + 10 = 154': 0x9a == 154, '= 0.0295 s': 5900 / 200000 == .0295, '14 + 20 + 32 + 22 = 88 bytes around 137, together 225': 137 + 22 + 32 + 20 + 14 == 225,
  '9 × 280 = 2,520': 9 * 280 == 2520, 'together 3,040 ms': 520 + 2520 == 3040, 'Measured: 5,276 and 3,061 ms': 1, '4 × 8 + 200 = 232': 1, '1 × 8 + 200 = 208': 1, '1,347,375,956': int.from_bytes(b'POST', 'big') == 1347375956, '325 ms and 81 ms': p1[0] - 200 == 325 and p2[0] - 200 == 81}
for f, true in facts.items():
    if f not in text: no('not on the page:', f)
    if not true: no('not what was measured:', f)
for lab, h, m in (('the address', 80, name), ('the connection', 160, con), ('the encryption key', 240, key), ('the first word', 520, p1[0]), ('the last piece', 720, p1[-1])):
    if f'{lab} {h} {m}' not in text: no('row differs:', lab, h, m)
J = json.loads((here / 'l0.json').read_text()); h = bytes.fromhex(J['the question on port 443']['hex'])
if ''.join(chr(c) if 32 <= c < 127 else '.' for c in h[:26]) not in html.unescape(t) or h[:5].hex(' ') not in t: no('the encrypted bytes differ')
if [J[k]['connections'] for k in J if 'httpx' in k] != [3, 1, 3, 1, 2]: no('httpx connections')
raw = (here / 'l0.json').read_text()
for n in ('5276', '3061', '211', '159'):
    if n not in raw: no(n, 'is not in l0.json')
starts = sorted((m.start(), m.group(1)) for m in re.finditer(r'<div class="tab" id="(t-[\w-]+)"', page)); where = {}
for m in re.finditer(r'\sid="([^"]+)"', page): where[m.group(1)] = ([k for s, k in starts if s <= m.start()] or [''])[-1]
tabs = {k for _, k in starts}
for l in (here / 'ids.txt').read_text().split('\n'):
    if not l.strip(): continue
    tab, i = l.split(); tab = '' if tab not in tabs else 't-adv' if tab == 't-read' and i != 't-read' else tab
    if i not in where: no('lost address:', i)
    elif tab and where[i] != tab: no('moved:', i, tab, '->', where[i])
print('lesson 0 ok' if not bad else f'{bad} problems'); raise SystemExit(bad > 0)
