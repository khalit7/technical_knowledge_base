"""Lesson 0's checks: the code and output on the page are the scripts' and still what they print; the tables and counts of the Reading tab are those of l0.json and world/numbers.json;
the move kept every address: each id of the page before the course (ids.txt, "tab id") is still on the page, in Advanced or its own tab.
usage: python lesson0/check_lesson.py   (from src/, after build.sh, with a Python that has torch and numpy; CPU only)"""
import html, json, math, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
here = Path(__file__).resolve().parent; src = here.parent; bad = 0
page = (src.parent / 'index.html').read_text(); t = page[page.index('<div class="tab" id="t-read"'):page.index('<div class="tab" id="t-adv"')]
def no(*a):
    global bad
    print(*a); bad += 1
plain = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
def pre(pid):
    s = re.search(rf'<pre[^>]*id="{pid}">(.*?)</pre>', t, re.S).group(1)
    return [l.rstrip() for l in html.unescape(re.sub(r'<[^>]+>', '', s)).strip().split('\n')]
for pid, f in (('l0-on', 'with_numpy.out'), ('l0-ot', 'with_torch.out'), ('l0-cb', 'batches.py'), ('l0-cn', 'with_numpy.py'), ('l0-ct', 'with_torch.py'), ('l0-c2', 'two_torch.py'), ('l0-bc', 'wrong_loss.py'), ('l0-bo', 'wrong_loss.out')):
    if pre(pid) != [l.rstrip() for l in (here / f).read_text().strip().split('\n')]: no('page differs from', f)
code = lambda f: [l.split('  #')[0].strip() for l in (here / f).read_text().split('\n')]
if pre('l0-fw')[0] not in code('two_torch.py'): no('l0-fw is not a line of two_torch.py')
for l in pre('l0-right'):
    if l.strip() not in code('two_numpy_right.py'): no('not a line of two_numpy_right.py:', l)
if pre('l0-np2') != [l for l in code('two_numpy_unchanged.py') if 'second' in l and 'import' not in l]: no('l0-np2 is not the lines of two_numpy_unchanged.py')
if pre('l0-pt2') != [l for l in code('two_torch.py') if 'second' in l and 'import' not in l]: no('l0-pt2 is not the lines of two_torch.py')
env = dict(os.environ, OMP_NUM_THREADS='4', CUDA_VISIBLE_DEVICES='', PYTHONDONTWRITEBYTECODE='1')
with tempfile.TemporaryDirectory() as d:   # a new folder with only what "Run it yourself" puts there
    shutil.copy(src / 'model/data.txt', Path(d) / 'alice.txt'); shutil.copy(here / 'batches.py', d)
    for f in ('with_numpy', 'with_torch', 'two_numpy_unchanged', 'two_numpy_right', 'two_torch', 'wrong_loss'):
        shutil.copy(here / f'{f}.py', d); r = subprocess.run([sys.executable, f + '.py'], cwd=d, env=env, capture_output=True, text=True)
        if r.stdout != (here / f'{f}.out').read_text() or r.returncode: no(f, 'prints something else now', r.stdout, r.stderr[-300:])
L = json.loads((here / 'l0.json').read_text()); W = json.loads((src / 'world/numbers.json').read_text()); B = W['by_hand']; n = lambda x: f'{x:,}'
rows = [[plain(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S)]
Q = L['programs']; four = lambda k: [f'{v:.4f}' for v in Q[k].values()]; hit, miss = L['by hand']['h came: probability, loss before, loss after'], L['by hand']['e came: probability, loss before, loss after']
sg = lambda v, k: ('−' if v < 0 else '+') + f'{abs(v):.{k}f}'
want = [['NumPy, slope lines unchanged'] + four('two_numpy_unchanged'), ['PyTorch'] + four('two_torch')]
want += [[who, f'{a:.4f}', f'{b:.4f}', sg(b - a, 4), sg((b - a) / .01, 2)] for who, (_, a, b) in (("an 'h'", hit), ("an 'e'", miss))]
for r in want:
    if r not in rows: no('table row not on the page', r)
text = plain(re.sub(r'<style.*?</style>', ' ', t, flags=re.S)); M = L['move one number']; T2 = L['two tables, first step']; O = L['step 299, other starts']; G = L['small GPT']; C = L['lines of code']
wn = json.dumps(W)
facts = {f"from {M['loss before']:.4f} to {M['loss after raising it by 0.1']:.4f}: down, by 0.0013": round(M['loss before'] - M['loss after raising it by 0.1'], 4) == .0013, '−0.0134': M['backward'] == -.0134, '+0.0048: the wrong direction': M['old hand slope'] == .0048,
    f"{T2['of these, old hand slope has the wrong sign']} of {n(T2['numbers in rows that the batch used'])} slopes": 1, 'The largest difference is 0.00000004': round(L['one table, 300 steps']['largest difference of a slope'], 8) == 4e-8, 'The largest slope is about 0.04': round(L['one table, 300 steps']['largest slope'], 2) == .04,
    'One has 27 lines, the other 24': C['batches.py, without small_random'] + C['with_numpy.py'] == 27 and C['batches.py, without small_random'] + C['with_torch.py'] == 24, '−ln(1/43) = 3.7612': round(math.log(43), 4) == 3.7612 == Q['with_numpy']['0'], '−ln(1/3) = 1.10': round(math.log(3), 2) == 1.10,
    'to between 2.13 and 2.14 in six runs': all(2.125 <= v < 2.145 for v in O['nearly pass-through, unchanged']) and len(O['nearly pass-through, unchanged']) == 6, '2.22 to 2.24': all(2.215 <= v < 2.245 for v in O['nearly pass-through, right']), 'to about 20 to 35': all(19.9 < v < 35 for v in O['random, unchanged']) and len(O['random, unchanged']) == 5,
    f"NumPy reaches {Q['two_numpy_right']['299']} at step 299": 1, f"{G['tensors']} tensors": 1, n(G['numbers']): 1, n(G['numbers AdamW keeps for them']): 1, 
    '427 = 137 forward + 290 backward': L['small GPT, operator calls'] == {'forward': 142, 'backward': 295} , '1,329 characters, 43 different': len((src / 'model/data.txt').read_text()) == 1329,
    '1.16, which is slower. A step size of 20 gives 1.38': [round(v, 2) for v in L['step sizes, by hand: loss after one step'].values()] == [1.16, .89, 1.38], '/ 8 = 0.66': round(L['lowest loss on the nine characters'], 2) == .66,
    'with 1 the loss ends at 2.60, with 300 at 6.20': [round(v, 2) for v in L['step sizes, one table: loss at step 299'].values()] == [2.60, 2.12, 6.20] or [round(v, 2) for v in L['step sizes, one table: loss at step 299'].values()] == [2.60, 2.13, 6.20],
    "it now gives that 0.52. On the page an 'e' follows 39 of the 73 'h', which is 0.53": list(L["after an 'h'"].values())[1:] == [39, 73] and round(list(L["after an 'h'"].values())[0], 2) == .52,
    '(30 different characters in the batch × 43)': L['different characters in the first batch'] == 30, "With 1 or 2, PyTorch's last number was 2.2486": list(L['two_torch, step 299, by CPU threads'].values()) == [2.2486, 2.2486, 2.2439, 2.2439], 'at 29 after 30,000': int(L['step 29,999, step size 0.1, unchanged']) == 29, 'so with both at 0 all would stay 0': L['both tables at 0: largest slopes'] == [0, 0], 'NumPy does the same': L['the wrong loss in numpy'] == 10.5, '= −0.8': round(1 * .2 + 0 * .3 + 2 * -.5, 9) == -.8, '−ln(2/5) = 0.92': round(-math.log(.4), 2) == .92, '−ln(1/5) = 1.61': round(-math.log(.2), 2) == 1.61, '(4 × 0.92 + 1.61) / 8 = 0.66': round((4 * .92 + 1.61) / 8, 2) == .66, 'stands at 3.7584': L['step 299, step size 0.1, unchanged'] == 3.7584,
    '1×2 + 2×1 + 3×1 = 7': [sum(a * b for a, b in zip(r, c)) for r in ((1, 2, 3), (2, 2, 3)) for c in zip((1, 0, 2), (0, 1, 1), (1, -1, 1))] == [4, -1, 7, 5, -1, 9], '−1.50 / 8 = −0.1875': B['slopes, decimal'][0][0] == -.1875, '2.3272 instead of 2.3283': '2.3272' in wn and '2.3283' in wn,
    '10.40 / 8 = 1.30': round(sum(B['losses']), 2) == 10.40 and round(B['loss (mean of 8)'], 2) == 1.30, 'is now 0.89': '0.8886' in wn, 'a probability of 0.27 instead of 0.60': 1}
for f, true in facts.items():
    if f not in text: no('not on the page:', f)
    if not true: no('not what was measured:', f)
new = B['new table'][0]; s = sum(map(math.exp, new))
if round(math.exp(new[1]) / s, 2) != .27: no("probability of 'h' after the step")
start = {m.group(1): m.start() for m in re.finditer(r'<div class="tab" id="(t-[\w-]+)"', page)}; order = sorted(start, key=start.get) ; where = {}
for m in re.finditer(r'\sid="([^"]+)"', page): where[m.group(1)] = ([k for k in order if start[k] <= m.start()] or [''])[-1]
for l in (here / 'ids.txt').read_text().split('\n'):
    if not l: continue
    tab, i = l.split(); tab = tab if tab in start else ''; to = 't-adv' if tab == 't-read' and i != 't-read' else tab
    if where.get(i) != to: no('address moved or lost:', i, where.get(i))
if chr(8212) in t: no('em-dash')
print('problems', bad); sys.exit(1 if bad else 0)
