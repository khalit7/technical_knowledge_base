"""Lesson 0's checks: the page's code and output are the script files; the scripts still print that output; the tables of sections 1, 2, 4 and 7
are the numbers of l0.json; every decimal in the Reading tab is known.
usage: CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1 <python with numpy, torch and scikit-learn> lesson0/check_lesson.py   (from src/)"""
import html, json, math, re, subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent; src = here.parent; bad = 0
page = (src.parent / 'index.html').read_text()
t = page[page.index('<div class="tab" id="t-read"'):page.index('<div class="tab" id="t-more"')]
for pid, f in (('l0-pt', 'torch_loop.py'), ('l0-pto', 'torch_loop.out'), ('l0-sk', 'sklearn_same.py'), ('l0-sko', 'sklearn_same.out')):
    got = html.unescape(re.search(rf'<pre[^>]*id="{pid}">(.*?)</pre>', t, re.S).group(1))
    if got.strip() != (here / f).read_text().strip(): print('page differs from', f); bad += 1
for f in ('torch_loop', 'sklearn_same'):
    r = subprocess.run([sys.executable, str(here / (f + '.py'))], capture_output=True, text=True)
    if r.stdout.strip() != (here / (f + '.out')).read_text().strip(): print(f, 'prints something else now', r.stderr[-300:]); bad += 1
L = json.loads((here / 'l0.json').read_text()); N = json.loads((src / 'world/numbers.json').read_text())
plain = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
rows = [[plain(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S)]
def expect(label, row):
    global bad
    if row not in rows: print('table row not on the page:', label, row); bad += 1
# the lookup code and the eight rows
seen = eval(re.search(r'seen = (\{.*?\})', html.unescape(t), re.S).group(1)); eight = []
for r in rows:
    if len(r) == 4 and re.fullmatch(r'\d+ \d \d', ' '.join(r[1:])): eight.append((r[0], int(r[1]), int(r[2]), int(r[3])))
if len(eight) != 8 or seen != {(h, m): y for _, h, m, y in eight}: print('the lookup table is not the eight rows', eight); bad += 1
expect('cuts', ['mistakes'] + [str(sum((h >= c) != y for _, h, m, y in eight)) for c in range(1, 11)])
minus = lambda x, d: f'{x:.{d}f}'.replace('-', '−')
tot = 0
for who, h, m, y in eight:
    q = 1 / (1 + math.exp(-(.5 * h + m - 7))); tot += (q - y) * h
    expect('training ' + who, [who, f'{q:.4f} − {y} = {minus(q - y, 4)}', str(h), minus((q - y) * h, 3)])
expect('sum', ['Sum', '', '', minus(tot, 3)]); expect('slope', ['Average, the slope', '', '', f'{minus(tot, 3)} ÷ 8 = {minus(tot / 8, 3)}'])
C = {k: L['training'][k]['losses'] for k in ('0', '1', '20000')}
for label, ix in (('Hugo', [7]), ('Omar', [1]), ('Lena', [2]), ('Rosa', [4]), ('The other four together', [0, 3, 5, 6])): expect('costs ' + label, [label] + [f'{sum(c[i] for i in ix):.3f}' for c in C.values()])
expect('costs average', ['Average of the eight, the loss'] + [f'{sum(c) / 8:.3f}' for c in C.values()])
walk0 = [f'{v:.3f}' for v in (-math.log(3 / 8), -math.log(5 / 8), -(3 * math.log(3 / 8) + 5 * math.log(5 / 8)) / 8)] + [f'{sum(c[i] for i in (0, 3, 5, 6)):.3f}' for c in C.values()]
if not (0.878 * 9 + 1.111 * 2 - 6.945 - 3.18 < .005): print("Nadia's sum"); bad += 1
P = L['percent']
for label, k in (('Lookup table (says "not urgent" when a message is not in it)', 'lookup table'), ('Always "not urgent"', 'always not urgent'), ('The new line: six weights and a base', 'the line'), ('The best possible: our own rule', 'best possible')):
    expect(k, [label] + [('100%' if v == 100 else f'{v:.1f}%') for v in P[k]])
known = set()
def walk(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v): known.update(f'{abs(v):.{d}f}' for d in range(1, 5))
    elif isinstance(v, dict): [walk(u) for u in v.values()]
    elif isinstance(v, list): [walk(u) for u in v]
walk(L); w1, w = L['training']['1']['w'], L['training']['20000']['w']; s = lambda w, h, m: w[0] * h + w[1] * m + w[2]; p = lambda z: 1 / (1 + math.exp(-z))
for a, h, m, y in eight:
    q = p(.5 * h + m - 7); walk([q, q - y, -math.log(q if y else 1 - q)] + [f(s(v, h, m)) for v in (w1, w) for f in (p, lambda z: z)])
walk([tot, tot / 8, s(w, 6, 3), p(s(w, 6, 3)), math.exp(-.5), 1 + math.exp(-.5), math.exp(-2.5), 1 + math.exp(-2.5), 1 - .378, 1 - .119, math.log(2), .5, .2, 2.5, .3])
for col in (1, 2): walk([sum((p(.5 * h + m - 7) - y) * (m if col == 1 else 1) for _, h, m, y in eight) / k for k in (1, 8)])
nud = [math.log(1 + math.exp(-z)) for z in (-.5, -.41)]
if [f'{nud[0]:.3f}', f'{nud[1]:.3f}', f'{nud[0] - nud[1]:.3f}', f'{.01 * 9 * (1 - p(-.5)):.3f}'] != ['0.974', '0.919', '0.055', '0.056'] or f'{p(2):.3f}' != '0.881': print('the nudge or the softmax example'); bad += 1
known |= {'0.01', '0.41', '0.919', '0.055', '0.056'} | set(walk0) | {'3.18', '5.421', '4.1', '4.9', '2.58'}   # the sum of the eight losses is checked next; 4.1 and 4.9 are example cuts; 2.58 is Omar's loss at two decimals
losses = [round(-math.log(p(z) if y else 1 - p(z)), 6) for _, h, m, y in eight for z in [.5 * h + m - 7]]
if f'{sum(losses):.3f}' != '5.421' or f'{sum(losses) / 8:.3f}' != '0.678': print('loss sum'); bad += 1
txt = plain(re.sub(r'<pre.*?</pre>|<script.*?</script>|<style.*?</style>|<p class="l0-src">.*?</p>', ' ', t, flags=re.S))
nums = set(re.findall(r'(?<![\w.])\d+\.\d+(?![\w.]*\.\d)', txt)); miss = sorted(nums - known, key=float)
print(len(nums), 'distinct decimals; not known:', ' '.join(miss) or 'none'); bad += len(miss)
print('problems', bad); sys.exit(1 if bad else 0)
