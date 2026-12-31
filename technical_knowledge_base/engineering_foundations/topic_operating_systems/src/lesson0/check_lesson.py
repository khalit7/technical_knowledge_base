"""Lesson 0's checks: the code and output shown are the files'; every sum in the text holds for the kept runs; the sentences that quote a run stand on the page;
the move kept every address: each id of the page before the course (ids.txt, "tab id") is still there, the old Reading tab's in Advanced (without those that the clean-up of 2026-12-31 removed with their blocks).
usage: python3 lesson0/check_lesson.py   (from src/, after build.sh)"""
import html, json, re
from pathlib import Path
here = Path(__file__).resolve().parent; src = here.parent; bad = 0
page = (src.parent / 'index.html').read_text(); t = page[page.index('id="t-read"'):page.index('id="t-adv"')]
def no(*a):
    global bad
    print(*a); bad += 1
text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<style.*?</style>', ' ', t, flags=re.S))))
text = re.sub(r' ([.,;:)])', r'\1', text); out = lambda n: (here / 'out' / (n + '.txt')).read_text()
for pid, f in (('l0-ac', 'alone.py'), ('l0-ao', 'out/alone.txt'), ('l0-pc', 'power.py'), ('l0-po', 'static/power.txt'), ('l0-wo', 'static/wrong.txt'), ('l0-ko', 'static/killed.txt')):
    s = html.unescape(re.sub(r'<[^>]+>', '', re.search(rf'<pre[^>]*id="{pid}">(.*?)</pre>', t, re.S).group(1))).strip()
    if s != (here / f).read_text().strip(): no('page differs from', f)
a = re.findall(r'(\w+): my list is at (0x\w+) and holds (\d+)', out('alone')); b = re.findall(r'computing for ([\d.]+) s', out('alone'))
if len({x[1] for x in a}) != 1 or {x[0]: x[2] for x in a} != {'trainer': '11', 'evaluator': '22'} or b != ['1.50', '1.50']: no('the puzzle has another result', a, b)
sw = [int(x) for x in re.findall(r'stopped by the kernel (\d+)', out('switches'))]
if len(sw) != 6 or not all(500 <= x <= 510 for x in sw): no('stops outside 500 to 510', sw)
if len(set(out('terminals').split())) != 2: no('two starts gave one address')
if out('power').count("a.txt: 0 bytes, ''\nb.txt: 5 bytes, 'hello'") != 3: no('power cuts')
K = 'start workers steps save end'.split(); C = out('count'); T = out('time')
calls = [json.loads(re.search(rf'^{k} (.*)$', C, re.M).group(1))['calls'] for k in K]; ms = [int(re.search(rf'^{k} (\d+) ms', T, re.M).group(1)) for k in K]
for s in ('1.50 + 1.50 = 3.00 s', '1.5 / 500 = 0.003 s', '3 / 3 = 1 s each', f'{calls[0]:,} + {calls[1]:,} = {sum(calls[:2]):,} calls. That is {round(100*sum(calls[:2])/sum(calls))}% of all', f'about {round(calls[2]/1500)*10} calls per step',
          f'about {round(calls[2], -3):,} calls in {ms[2]} ms, and {calls[4]} calls in {ms[4]} ms'):
    if s not in text: no('not on the page:', s)
if json.loads(re.search(r'^workers (.*)$', C, re.M).group(1))['processes started'] != 2: no('processes started')
starts = sorted((m.start(), m.group(1)) for m in re.finditer(r'<div class="tab" id="(t-[\w-]+)"', page)); where = {}
for m in re.finditer(r'\sid="([^"]+)"', page): where.setdefault(m.group(1), ([k for s, k in starts if s <= m.start()] or ['page'])[-1])
for l in (here / 'ids.txt').read_text().split('\n'):
    if not l.strip(): continue
    tab, i = l.split(); tab = 't-adv' if tab == 't-read' and i != 't-read' else tab
    if i not in where: no('lost address:', i)
    elif tab != 'page' and where[i] != tab: no('moved:', i, tab, '->', where[i])
print('lesson 0 ok' if not bad else f'{bad} problems'); raise SystemExit(bad > 0)
