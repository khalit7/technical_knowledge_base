"""The Reading tab's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits is worked out again at its printed precision; 2. numbers of out/numbers.json must be on the page;
3. claims in words are asserted; the printed code is rerun (block 3 trains for about ten seconds) and its output must be the real one."""
import contextlib, html, io, json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); full = open(os.path.join(H, '../index.html')).read()
cut = full[full.index('id="t-read"'):full.index('id="t-adv"')]; adv = html.unescape(re.sub(r'<[^>]+>', '', full[full.index('id="t-adv"'):full.index('id="t-more"')]))
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', cut, flags=re.S)
s = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', re.sub(r'[ \u00a0]+', ' ', s).replace('−', '-'))
for a, b in (('¾', '(3/4)'), ('¼', '(1/4)'), ('½', '(1/2)'), ('⅔', '(2/3)'), ('⅓', '(1/3)')): page = page.replace(a, b)
N, B, S = (json.load(open(os.path.join(H, 'out', f))) for f in ('numbers.json', 'blocks.json', 'seeds.json')); bad = 0; done = dict(chains=0, numbers=0, facts=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


def on(v, d=0):
    done['numbers'] += 1; t = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(t) + r'(?![\d]|\.\d)', page): fail('NOT ON PAGE', t)


def fact(c, t):
    done['facts'] += 1
    if not c: fail('FACT', t)


num = r'\(*-?\d+(?:\.\d+)?(?:/\d+)?²?\)*²?'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.)×÷+/-])(?<![×÷+-] )(-?{num}(?: [×÷+-] {num})+)((?: = -?\d+(?:\.\d+)?(?! [×÷+-]|[\d/]|\.\d))+)', line):
        e = m.group(1)
        if e.count('(') != e.count(')'): e = e + ')' * (e.count('(') - e.count(')')) if e.count('(') > e.count(')') else '(' * (e.count(')') - e.count('(')) + e
        try: v = eval(e.replace('²', '**2').replace('×', '*').replace('÷', '/'))
        except Exception as x: fail('UNREADABLE', m.group(0)); continue
        for w in re.findall(r'= (-?\d+(?:\.\d+)?)', m.group(2)):
            d = len(w.partition('.')[2]); done['chains'] += 1
            if abs(v - float(w)) > .6 * 10 ** -d: fail('ARITHMETIC', m.group(0), 'is', v)
o = N['one']; [on(v, d) for v, d in ((o['cand'][0], 3), (o['share'][0], 4), (o['share'][1], 4), (o['noise'], 4), (o['clean'], 3), (abs(o['score']), 4), (o['spread'], 3), (o['next'], 3), (o['top'][1], 3))]
[on(abs(v), 3) for k in ('path', 'cleans', 'noises') for v in o[k]]; fact(abs(o['score'] - o['slope']) < 1e-8, 'the slope of ln q'); on(o['spread'] + (o['cand'][0] - o['noise']) ** 2, 3)
for k in ('3', '6', '20', '100'): on(N['steps'][k]['drawn'], 3); on(N['steps'][k]['near'], 3); fact(abs(N['steps'][k]['drawn'] - N['steps'][k]['long']) < .003, 'draws agree with the exact border')
fact(N['ddim_same'] < 1e-12, 'the step is DDIM'); fact(abs(N['wide_start'] - 1 / 3) < 1e-3, 'the walk is right from a wide start with many steps'); on(N['random']['100'], 3)
fact([v[-1] > 2.5 for v in N['picture'].values()].count(True) == 2 and all(min(abs(v[-1] + 5), abs(v[-1] - 10)) < .1 for v in N['picture'].values()), 'of the six, four and two')
k = N['kl']; [on(k[a], d) for a, d in (('true', 1), ('model', 3), ('kl', 3), ('noise_dist', 4), ('var', 0), ('weight', 1))]; fact(abs(k['kl'] - k['again']) < 1e-12, 'one KL, two ways'); on(N['entropy'], 3)
[on(N['bound'][b][3], 3) for b in N['bound']]; fact(all(v[3] > N['entropy'] for v in N['bound'].values()), 'the bound holds'); on(N['bound']['6'][0], 3); on(N['bound']['6'][2], 4)
W = N['ddpm']; fact(all(abs(W[t]['weight'] / W[t]['ho'] - 1) < .02 for t in ('100', '200', '500', '1000')), 'the two choices of variance agree from step 100 on')
g = N['guide']; on(g['cond_share'][0], 4); on(g['cond_share'][1], 4); on(abs(g['cond']), 4); on(abs(g['sizes']['3']['noise']), 4); [on(g['sizes'][a][b], 3) for a in '123' for b in ('target', 'share')]
[on(g['sizes'][a]['clean'], 3) for a in '13']; on(g['sizes']['3']['target_clean'], 2); fact(f"{N['d7']['guided']:.3f}" in adv and f"{N['d7']['true']:.3f}" in adv, 'the check of D7')
f = N['flow']; on(f['place'], 3); on(f['vel'][0], 3); on(-f['vel'][1], 1); on(abs(f['avg']), 3); on(f['long'], 3); fact(abs(f['avg'] - f['diff']) < 1e-12 and f['near'] > .999, 'speed = noise minus clean'); b = N['border']; [on(b[a]) for a in ('own', 'guess', 'expect')]; on(N['part']['kl'], 3)
fact(round(min(r[3] for r in S), 3) == .333 and round(max(r[3] for r in S), 3) == .342, 'five seeds'); text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (c.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
# the exercise's answer
np, bg, wb = space['np'], space['best_guess'], space['walk_back']; sh = space['share']
def with_shares(x, sd, p): space['share'] = p; r = bg(x, sd); space['share'] = sh; return r
guided = lambda x, sd: bg(x, sd) + 3 * (with_shares(x, sd, np.array([.4, .6])) - bg(x, sd)); r = float((wb(guided, [*np.geomspace(1000, .3, 1500), 0], n=20_000) > 2.5).mean()); fact(abs(r - .902) < .01, f'the exercise gives {r}'); r = float((wb(guided, [*np.geomspace(64, .5, 100), 0]) > 2.5).mean()); on(r, 3); fact(abs(r - .871) < .001, f'the exercise with hundred gives {r}')
# round 1: the crossing counts, the tops, the ends of the ladder, the two powers, the losses
o = N['one']; w = np.array(o['share']); on(sum(w * o['cand']) * 10, 2); fact(abs(round(515 * 1.275 * .01, 2) - 6.57) + abs(round(485 * .6 * .01, 2) - 2.91) < 1e-9, 'crossings')
D, P = np.array([-5., 10.]), np.array([2/3, 1/3]); xs = np.linspace(-20, 25, 450001); q = lambda s, P=P: (P * np.exp(-((xs[:, None] - D) / s) ** 2 / 2)).sum(1)
top = xs[q(8).argmax()]; fact(round(top, 1) == -3.3, 'top at level 8'); on(-top, 1); fact(abs(xs[q(8, np.array([.5, .5])).argmax()] - 2.5) < 1e-3, 'equal pauses'); mid = (xs > 0) & (xs < 8); on(xs[mid][q(4)[mid].argmin()], 2)
on(100 / 128 , 2); on(100 / 8192, 3); y = np.array([.25, .75]); a, b3 = (w * y).sum(), (w * y ** 3).sum(); on(a, 4); on(a ** 3, 3); on(b3, 3); on(a ** 3 / b3, 2)
fact(abs(N['steps']['100']['long'] - 1/3) < .002, '100 steps within 0.002'); l = json.load(open(os.path.join(H, 'out/loss.json'))); on(l['lowest'], 3); on(l['network'], 3)
# round 2: the step solved in one line, and why fewer long pauses come out
fact(all(abs((v - 10) / 16 + (v - 5.2) / 48 - (v - 8.8) / 12) < 1e-12 for v in (-3., 0., 7.)), 'the true step in one line')
def ng(x, s, p=P):
    e = (np.asarray(x)[..., None] - D) / s; l = -e ** 2 / 2 + np.log(p); v = np.exp(l - l.max(-1, keepdims=True)); return (v * e).sum(-1) / v.sum(-1)
p3, p1 = P * y ** 3 / (P * y ** 3).sum(), P * y / (P * y).sum(); sharp = lambda x, s: ng(x, s, p3); push = lambda x, s: ng(x, s) + 3 * (ng(x, s, p1) - ng(x, s)); on(-5 - 8 * float(push(-5., 8.)), 2); on(-5 - 8 * float(sharp(-5., 8.)), 2)
v = np.linspace(-30, 30, 60001); ps = P * np.exp(-((v[:, None] - D) / 8) ** 2 / 2); ps /= ps.sum(1, keepdims=True); ra = (ps * y).sum(1) ** 3 / (ps * y ** 3).sum(1)
def ends_long(f, lad=[*np.geomspace(2000, .3, 6000), 0]):
    lo, hi = -9e4, 9e4
    for _ in range(45):
        m = (lo + hi) / 2; x = m
        for a_, b_ in zip(lad, lad[1:]): x = x - (a_ - b_) * f(x, a_)
        lo, hi = (lo, m) if x > 2.5 else (m, hi)
    return 1 - .5 * (1 + math.erf(m / 2000 / math.sqrt(2)))
import math
on(ends_long(lambda x, s: max(push(x, s), sharp(x, s))), 3); on(ends_long(lambda x, s: min(push(x, s), sharp(x, s))), 3)
# round 3: the bound of the chain x_0, x_4, x_8 for the pause 10; the heights at -5; the border at level 8; where the guided walk ends
z = np.linspace(-9, 9, 2401); h = np.exp(-z * z / 2); h /= h.sum(); u = 10 + 4 * z; r = P * np.exp(-((u[:, None] - D) / 4) ** 2 / 2)
parts = [(h * np.log(r[:, 1] / r.sum(1))).sum(), -100 / 128, -1.5 * (h * (z - ng(10 + 8 * z, 8.)) ** 2).sum()]; [on(-v_, 3) for v_ in parts]; on(-sum(parts), 2); on(math.exp(sum(parts)), 3)
hh = math.exp(-(15 / 8) ** 2 / 2); on(hh, 4); on(13.5 * hh / (1 + 13.5 * hh), 3); on(13.5 * hh, 2); on(5.2 - 8 * float(push(5.2, 8.)), 2)
def border8(f):
    lo, hi = -30., 30.
    for _ in range(22):
        m = (lo + hi) / 2; x = m; lad = [*np.geomspace(8, .3, 20000), 0]
        for a_, b_ in zip(lad, lad[1:]): x = x - (a_ - b_) * f(x, a_)
        lo, hi = (lo, m) if x > 2.5 else (m, hi)
    return m
on(-border8(sharp), 2); on(-border8(push), 2); g_ = np.random.default_rng(0).standard_normal(20000) * 2000; l_ = [*np.geomspace(2000, .3, 1500), 0]
for a_, b_ in zip(l_, l_[1:]): g_ = g_ - (a_ - b_) * push(g_, a_)
fact(np.minimum(abs(g_ + 5), abs(g_ - 10)).max() < .01, 'the guided walk ends at the pauses')
# round 4: the chain 10, 8.8, 5.2 by hand, and the table of the true step
f8 = P * np.exp(-((8.8 - D) / 4) ** 2 / 2); la = math.log(f8[1] / f8.sum()); on(f8[1] / f8.sum(), 4); on(-la, 3); tp = (4.8 ** 2 - 5.2 ** 2) / 128; on(-tp, 3); on(-(la + tp - N['kl']['kl']), 2)
for t_ in (10, 8.8, 7, 5.2): a_, b_ = math.exp(-(t_ - 10) ** 2 / 32), math.exp(-(t_ - 5.2) ** 2 / 96); on(a_, 3); on(b_, 3); on(a_ * b_, 3)
# the small model's own probability of a 10, by integration over x8 and x4
g8 = np.linspace(-60, 60, 2401); g4 = np.linspace(-60, 60, 2401)
sh = lambda v, s: 1 / (1 + 2 * np.exp(((v - 10) ** 2 - (v + 5) ** 2) / (2 * s * s)))
m4 = .75 * (-5 + 15 * sh(g8, 8)) + .25 * g8
d4 = np.exp(-(g4[None] - m4[:, None]) ** 2 / 24) / math.sqrt(24 * math.pi); d8 = np.exp(-g8 ** 2 / 128) / math.sqrt(128 * math.pi)
p10 = float((d8[:, None] * d4 * sh(g4, 4)[None]).sum() * .05 ** 2); print('model p(10)', round(p10, 4)); on(p10, 3)
# the same for 100 levels from 64 to 2
g_ = np.linspace(-400, 400, 6401); L_ = np.geomspace(64, 2, 100); d_ = np.exp(-g_ ** 2 / 2 / 64 ** 2) / (64 * math.sqrt(2 * math.pi)); pl = lambda v, s: 1 / (1 + 2 * np.exp(np.clip(((v - 10) ** 2 - (v + 5) ** 2) / (2 * s * s), -700, 700)))
for a_, b_ in zip(L_, L_[1:]):
    r_ = b_ ** 2 / a_ ** 2; m_ = (1 - r_) * (-5 + 15 * pl(g_, a_)) + r_ * g_; v_ = b_ ** 2 * (1 - r_)
    d_ = (d_[:, None] * np.exp(-(g_[None] - m_[:, None]) ** 2 / 2 / v_)).sum(0) * .125 / math.sqrt(2 * math.pi * v_)
on(float((d_ * pl(g_, 2)).sum() * .125), 3)
print(done, 'problems', bad); sys.exit(1 if bad else 0)
