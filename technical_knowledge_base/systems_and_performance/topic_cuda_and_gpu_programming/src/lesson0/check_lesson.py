"""Lesson 0's checks: the numbers of the Reading tab are the measured ones (lesson0/out, world/runs) or follow by hand; code and output shown are the files';
every id of the page before the course (ids.txt, "tab id") is still on the page, in Advanced or its own tab.
usage: python3 lesson0/check_lesson.py   (from src/, after build.sh)"""
import html, re, statistics as st
from pathlib import Path
here = Path(__file__).resolve().parent; src = here.parent; bad = 0
page = (src.parent / 'index.html').read_text(); t = page[page.index('id="t-read"'):page.index('id="t-adv"')]
def no(*a):
    global bad
    print(*a); bad += 1
def ok(c, *a):
    if not c: no(*a)
plain = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
text = plain(re.sub(r'<style.*?</style>', ' ', t, flags=re.S)); out = lambda f: (here / 'out' / f).read_text(); run = lambda f: (src / 'world/runs' / f).read_text()
pre = lambda i: html.unescape(re.sub(r'<[^>]+>', '', re.search(rf'<pre[^>]*id="{i}">(.*?)</pre>', t, re.S).group(1))).strip()
for i, f in (('l0-tw', 'twin.py'), ('l0-to', 'twin.out'), ('l0-sq', 'squares.cu')): ok(pre(i) == (here / f).read_text().strip(), 'page differs from', f)
ok(pre('l0-so') in out('squares.txt'), 'printed output differs from squares.txt')
sq = lambda s: re.sub(r'\s+', '', re.sub(r'//.*', '', s))
ok(sq(pre('l0-kc')) in sq((here / 'squares.cu').read_text()), 'the kernel shown is not the one in squares.cu')
def rows(i): return [[plain(c) for c in re.findall(r'<td>(.*?)</td>', r, re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', re.search(rf'<table[^>]*id="{i}">(.*?)</table>', t, re.S).group(1), re.S)]
num = lambda s: float(s.replace(',', '')); near = lambda shown, v: abs(num(shown) - v) <= .5
med = lambda f, p, k=None: st.median([float(x) for x in re.findall(p, out(f), re.M)][:k])
W = [r[2] for r in rows('l0-wt') if r]; M = [r[1] for r in rows('l0-mt') if r]
for s, p in zip(W, (r'one core, one chain: ([\d.]+)', r'1 thread, one chain: ([\d.]+)', r'261120 threads, one chain each: ([\d.]+)')): ok(near(s, med('workers.txt', p)), 'workers', s)
P = [med('squares.txt', rf'^ *{p} +([\d.]+) us', 3) for p in ('copy there, waited for', 'kernel, waited for', 'copy back')]
for s, v in zip(M, P): ok(near(s, v), 'parts', s, v)
for r in rows('l0-st'):
    if r:
        n = r[0]
        ok(near(r[1], med('steps.txt', rf'^steps +{n} \| loops +([\d.]+)')) and near(r[2], med('steps.txt', rf'^steps +{n} \|.*?copy back +([\d.]+)')), 'steps', r)
ten = out('squares.txt').split('\n10 numbers')[1]; ok(re.search(r'already on the card +2\.4', ten), 'ten numbers')
e = out('empty.txt'); near1 = lambda b, v: abs(st.median(float(x) for x in re.findall(rf' {b} thread blocks of 256 \| a kernel that does nothing ([\d.]+)', e)) - v) < .051
ok(near1(391, 2.4) and near1(3907, 4.3), 'empty launches'); emp = lambda b: [float(x) for x in re.findall(rf'nothing, +{b} thread blocks of 256: ([\d.]+)', e)]
ok(all(abs(st.median(emp(b)) - v) < .051 for b, v in ((391, 2.4), (2000, 2.4), (3907, 4.3))) and st.median(emp(8000)) > 5, 'empty launches by blocks'); ok(min(emp(10) + [float(x) for x in re.findall(r' 1 thread blocks of 256 \| a kernel that does nothing ([\d.]+)', e)]) > 1, 'a small launch')
W4 = [re.findall(p, e) for p in (r'the squares \| no copy just before ([\d.]+)', r'the squares \| no copy.*?after a copy ([\d.]+)', r'nothing \| no copy.*?after a copy ([\d.]+)')]; ok([st.median(map(float, w)) for w in W4] == [6.7, 15.6, 15.2], 'right after a copy', W4)
ok(all(float(x) < .001 for x in re.findall(r'calls: ([\d.]+)', e)), 'loop for ten')
ok(all(5 < float(x) < 6 for x in re.findall(r'loop on the processor +([\d.]+)', out('squares.txt').split('\n10 numbers')[0].split('\n100000 numbers', 1)[1])), 'loop for 100,000')
ok(abs(med('one_core.txt', r', ([\d.]+) us for each chain') - .596) < .0015, 'one core per chain')
for launch in ('86016', '62208', '18720', '18048'): ok(f'first to come: {launch} ' in out('order.txt').split('\n\n')[1], 'order', launch)
ok(len(re.findall(r'^10 threads.*first to come: 0 1 2 3 4 5 6 7 8 9 ', out('order.txt'), re.M)) == 12, 'ten threads in order')
ok('forward with the loss 65 | backward 136 | optimiser 15 | together 216' in out('launches.txt'), 'training step'); ok([st.median(int(x) for x in re.findall(rf'{k} kernel (\d+)', out('big.txt'))) for k in ("PyTorch's", 'our')] == [1408, 1407] and '1,408 µs and ours 1,407' in text, 'big.py')
facts = {'58 − 4.45 = 53.55': 58 - 4.45 - 53.55, '447 − 4.45 = 443': round(447 - 4.45) - 443, '443 / 53.55 = 8.3': round(443 / 53.55, 1) - 8.3, '847 / 152 = 5.6': round(847 / 152, 1) - 5.6, '202 + 16 + 244 = 462': 0, '443 + 4.45 = 447': round(443 + 4.45) - 447, '3,907 × 256 = 1,000,192': 3907 * 256 - 1000192, '1,000,000 / 256 = 3,906.25': 1e6 / 256 - 3906.25, '152.5 / 256 = 0.596': round(152.5 / 256, 3) - .596,
  '0.596 × 261,120 = about 155,600': round(.596 * 261120, -2) - 155600, '155,600 / 16 = about 9,700': round(155600 / 16, -2) - 9700, 'about 11 times': round(9700 / 847) - 11, '= 0.000139 s': round(4e6 / 28.7e9, 6) - .000139, '= 1.14 µs': round(8e6 / 7e12 * 1e6, 2) - 1.14, '6,222 / 851': round(6222 / 851) - 7, '13 times faster': round(58 / 4.45) - 13}
for f, d in facts.items(): ok(f in text, 'not on the page:', f); ok(abs(d) < 1e-6, 'does not follow:', f)
starts = sorted((m.start(), m.group(1)) for m in re.finditer(r'<div class="tab" id="(t-[\w-]+)"', page)); where = {}
for m in re.finditer(r'\sid="([^"]+)"', page): where.setdefault(m.group(1), ([k for s, k in starts if s <= m.start()] or [''])[-1])
for l in (here / 'ids.txt').read_text().split('\n'):
    if not l.strip(): continue
    tab, i = l.split(); tab = {'-': '', 't-read': 't-adv'}.get(tab, tab)
    if i not in where: no('lost address:', i)
    elif tab and i != 't-read' and where[i] != tab: no('moved:', i, tab, '->', where[i])
print('lesson 0 ok' if not bad else f'{bad} problems'); raise SystemExit(bad > 0)
