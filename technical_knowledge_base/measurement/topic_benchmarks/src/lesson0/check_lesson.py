"""Lesson 0's checks: the code and output shown are the files' and run as shown; every sum in the text holds for the kept run and the published counts; the card's numbers are card.json's;
the move kept every address: each id of the page before the course (ids.txt, "tab id") is still there, the old Reading tab's in Advanced.
usage: python3 lesson0/check_lesson.py   (from src/, after build.sh)"""
import html, json, re, subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent; src = here.parent; bad = 0
page = (src.parent / 'index.html').read_text(); t = page[page.index('id="t-read"'):page.index('id="t-adv"')]
def no(*a):
    global bad
    print(*a); bad += 1
clean = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s))
text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<style.*?</style>', ' ', t, flags=re.S)))).replace('−', '-')
text = re.sub(r' ([.,;:)])', r'\1', text)
pre = {i: clean(re.search(rf'<pre[^>]*id="{i}">(.*?)</pre>', t, re.S).group(1)).strip() for i in ('l0-tc', 'l0-to')}
if pre['l0-tc'] != (here / 'ten.py').read_text().strip(): no('code differs')
if subprocess.run([sys.executable, '-c', pre['l0-tc']], capture_output=True, text=True).stdout.strip() != pre['l0-to']: no('the code on the page prints something else')
G = json.loads((here / 'out/grades.json').read_text()); n = len(G); L = [r[3] == r[2] for r in G]; S = [r[4] == r[2] for r in G]
up = sum(s and not l for l, s in zip(L, S)); down = sum(l and not s for l, s in zip(L, S)); pm = lambda k, n: 196 * (k / n * (1 - k / n) / n) ** .5
if (n, sum(L), sum(S), up, down) != (300, 201, 235, 44, 10): no('run', n, sum(L), sum(S), up, down)
if sum(r[7] == 'length' for r in G) != 10: no('cut answers')
for s, v in ((f'{pm(201, 300):.1f}', '5.3'), (f'{pm(235, 300):.1f}', '4.7'), (f'{34 / 3:.1f}', '11.3'), (f'{21700 / 330:.1f}', '65.8'), (f'{11700 / 198:.1f}', '59.1'), (f'{4718.65 / 330:.2f}', '14.30'), (f'{11000 / 120:.1f}', '91.7'),
             (f'{8800 / 120:.1f}', '73.3'), (f'{2.47 + .44:.2f}', '2.91'), (f'{.62 + 1.42:.2f}', '2.04'), (f'{.62 + 1.42 + 1.54:.2f}', '3.58'), (f'{2.47 + .44 + .62 + 1.42 + 1.54:.2f}', '6.49'), (f'{2 * 54 ** .5 / 2:.0f}', '7'), (f'{74.1 - 65.8:.1f}', '8.3'), (f'{100 - 92.3:.1f}', '7.7'), (f'{43.9 - 25:.1f}', '18.9'), (f'{69.2 - 59.1:.1f}', '10.1'), (f'{pm(18, 30):.0f}', '18'), (f'{pm(55, 100):.0f}', '10'), (f'{14042 - 10}', '14032')):
    if s != v: no('sum', s, v)
    if v not in text.replace(',', ''): no('not on the page:', v)
for s in ('201 + 44 - 10 = 235', '217 / 330 = 65.8%', '117 / 198 = 59.1%', '69.2 - 59.1 = 10.1', '43.9 - 25 = 18.9', '1.96 × 0.0271 = 0.053'):
    if s not in text: no('not on the page:', s)
bars = (here / 'out/board_bars.txt').read_text()
if subprocess.run([sys.executable, str(here / 'board_bars.py')], capture_output=True, text=True).stdout != bars: no('board_bars.txt is old')
if '+-3.11 (the board prints 3.11), other jobs +-9.6' not in bars or '± 9.6' not in text or '± 3.1' not in text: no('board bars')
C = json.loads((src / 'world/card.json').read_text()); r5 = next(r for r in C['rows'] if r['row'] == 5)
for v in r5['announced'].values():
    if f"{100 * v['got'] / v['of']:.1f}%" not in text: no('row 5', v)
if text.count('note ') < 18: no('card notes')
for w in ('BYPASS', 'canary'):
    if w in text: no('word', w)
starts = sorted((m.start(), m.group(1)) for m in re.finditer(r'<div class="tab" id="(t-[\w-]+)"', page)); where = {}
body = re.sub(r'<script.*?</script>', lambda m: ' ' * len(m.group(0)), page, flags=re.S)
for m in re.finditer(r'\sid="([^"]+)"', body): where.setdefault(m.group(1), ([k for s, k in starts if s <= m.start()] or ['page'])[-1])
for l in (here / 'ids.txt').read_text().split('\n'):
    if not l.strip(): continue
    tab, i = l.split(); tab = 't-adv' if tab == 't-read' and i != 't-read' else tab
    if i not in where: no('lost address:', i)
    elif tab != 'page' and where[i] != tab: no('moved:', i, tab, '->', where[i])
print('lesson 0 ok' if not bad else f'{bad} problems'); raise SystemExit(bad > 0)
