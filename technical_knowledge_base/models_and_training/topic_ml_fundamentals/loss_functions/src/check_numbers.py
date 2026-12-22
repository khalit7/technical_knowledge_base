"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B src/check_numbers.py
1. every "a × b + c = e" chain written in digits in the Reading tab is worked out again, at its printed precision;
2. every table by hand is computed again here, and the inbox averages are compared with out/numbers.json (made by compute.py) and the world's numbers.json;
3. facts that the text states in words are asserted, and the printed code and output must be the real ones (rerun here)."""
import contextlib, html, io, json, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
s = open(os.path.join(H, '../index.html')).read(); body = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', s[s.index('id="t-read"'):s.index('id="t-adv"')], flags=re.S)
clean = lambda t: re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', re.sub(r'[ \u00a0]+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).replace('−', '-'))
page = clean(re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', body))
load = lambda f: json.load(open(os.path.join(H, f))); W = load('../../src/world/numbers.json')['measured']['losses']; N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, rows=0, facts=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(*-?\d+(?:\.\d+)?\)*'; expr = rf'{num}(?: [×÷+-] {num})+'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({expr}) = (-?\d+(?:\.\d+)?)(?!\d|\.\d| [×÷+-] ?\d|/|%)', line):
        if line[:m.start()].rstrip()[-1:] in ('×', '÷', '+', '-', '/', '√') or m.group(1).count('(') != m.group(1).count(')'): continue
        v = eval(m.group(1).replace('×', '*').replace('÷', '/')); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - float(m.group(2))) > .5 * 10 ** -d + 1e-9 + (2e-3 if '0.693' in m.group(1) or '0.731' in m.group(1) else 0): fail('ARITHMETIC', m.group(0), 'is', v)
rows = [[c.strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', body, re.S)]; rows = [[clean(c).strip().replace('+', '') for c in r] for r in rows]


def row(*want):                                              # a table row of the page: text as it is, a number at the precision printed there
    done['rows'] += 1
    for r in rows:
        if len(r) != len(want): continue
        ok = True
        for a, b in zip(r, want):
            if isinstance(b, str): ok &= a == b
            else:
                try: ok &= abs(float(a) - b) <= .5 * 10 ** -len(a.partition('.')[2]) + 1e-9
                except ValueError: ok = False
        if ok: return
    fail('NO SUCH ROW', want)


sg = lambda z: 1 / (1 + np.exp(-z)); ln = np.log
for b in ('-8', '-8.1', '-8.5', '-9.5', '-10.5'): row(b, *map(float, N['base'][b]))
for e in (1, 7, -11, 374): row(e, e * e, 2 * e, abs(e), np.sign(e))
t = np.array([22, 24, 54, 60, 435.])
for g in (40, 54, 119): row(g, ((t - g) ** 2).mean(), abs(t - g).mean())
x, y = np.array([1, 2, 3, 4, 4.]), np.array([24, 22, 54, 60, 435.])
for n, w, b in (('14 × x + 5 (before)', 14, 5), ('80 × x - 105', 80, -105), ('15 × x + 9', 15, 9)): r = y - w * x - b; row(n.replace('+ ', ' ') if 0 else n.replace('+', ''), w + b, 4 * w + b, (r ** 2).mean(), abs(r).mean())
for e in (5, 20, 360): row(e, e * e / 2, e * e / 2 if e <= 20 else 20 * (e - 10), min(e, 20))
I = {k: v['mean'] for k, v in N['inbox'].items()}
for n, k in (('squared error', 'squared'), ('absolute error', 'absolute'), ('Huber loss, δ about 11', 'Huber'), ('squared error, after repairing the bad records', 'squared, clean times')): row(n, *I[k])
for z in (-6, -2.5, 0, 3): q = sg(z); row(z, q, -ln(q), 1 - q, (1 - q) ** 2, 2 * (1 - q) ** 2 * q)
for k in ('1', '10', '100', '1000'): row(int(k), N['walk']['cross-entropy'][k][0], N['walk']['squared'][k][0])
for n, k in (('no weights, q above ½', 'plain'), ('weight 5, q above ½', 'weight 5'), ('no weights, q above 1/6', 'plain from 1/6')): v = I[k]; row(n, v[1], v[0], v[3]); assert round(v[4], 2) == .18
for q in (.5, .9, .99): row(q, 1 - q, .9 - q)
for n, sm, k in (('all right', 0, 'clean'), ('20% wrong', 0, 'wrong'), ('20% wrong', .1, 'wrong, smoothing 0.1'), ('20% wrong', .2, 'wrong, smoothing 0.2'), ('20% wrong', .4, 'wrong, smoothing 0.4')): row(n, sm, *I[k][:3])
# Lukasik et al. 2020: ImageNet 70.86, 71.55 (LS), 73.35 (FC) in Table 2; CIFAR-10, ResNet-32 80.44 to 83.95 in Table 7
for a, m in zip(x, y): row(a, m, 14 * a + 5, m - 14 * a - 5, 2 * (m - 14 * a - 5))
for m in (-1, 0, 2, 3): row(m, max(0, 1 - m), 1 if m < 1 else 0, ln(1 + np.exp(-m)), sg(-m))


def fact(ok, what):
    done['facts'] += 1
    if not ok: fail('FACT', what)


e = y - 80 * x + 105; fact(list(e) == [49, -33, -81, -155, 220] and e.sum() == 0 and (e * x).sum() == 0, 'squared line rests')
e = y - 20 * x + 5; c = np.clip(e, -20, 20); fact(list(e) == [9, -13, -1, -15, 360] and c.sum() == 0 and (c * x).sum() == 0, 'Huber line rests')
fact(list(y - 14 * x - 5) == [5, -11, 7, -1, 374], 'errors before'); fact(t.sum() == 595 and 5 * 54 == 270, 'sums')
L = N['inbox']['left open']['mean']; fact(round(L[1]) == 743 and 7.4 < L[2] < 7.9 and round(1 - L[4], 2) == .04 and abs(L[0] / 1500 - .01) < .002, 'open tickets')
fact([round(I[f'Huber {d}'][0], 1) for d in (10, 20, 40, 80)] == [1.2, 1.0, 1.0, 1.2] and round(I['huber threshold of scikit-learn'] if np.isscalar(I['huber threshold of scikit-learn']) else I['huber threshold of scikit-learn'][0]) == 11, 'Huber thresholds')
fact(min((np.maximum(0, 0) + abs(y - w * x - b).sum(), w, b) for w in range(0, 31) for b in range(-10, 21))[0] == 392, 'absolute line'); fact(min((abs(y[:4] - w * x[:4] - b).sum(), w, b) for w in range(0, 31) for b in range(-10, 21)) == (20, 12, 12), 'absolute line on the four')
q = sg(-6); fact(round(1 / q) == 404 and round(q * (1 - q), 5) == .00247 and 195 < (1 - q) / (2 * (1 - q) ** 2 * q) < 210, 'at -6')
fo = lambda q: -.9 * (1 - q) ** 2 * ln(q) - .1 * q * q * ln(1 - q); fact((round(fo(.9), 3), round(fo(.69), 3)) == (.187, .088), 'focal average price')
fact(round(-ln(.9) * .01, 5) == .00105 and round(-ln(.1) * .81, 3) == 1.865 and round(ln(.1) / ln(.9)) == 22 and 1765 < ln(.1) * .81 / (ln(.9) * .01) < 1775, 'focal')
g = np.linspace(.001, .999, 9981); fact(round(g[np.argmin(-(.9 * (1 - g) ** 2 * ln(g) + .1 * g ** 2 * ln(1 - g)))], 2) == .69, 'focal optimum')
a = 1 + sg(1); b = 2 - sg(1); fact((round(a, 3), round(b, 3), round(a - b, 3), round(-ln(sg(a - b)), 3)) == (1.731, 1.269, .462, .489), 'pair')
fact(all(abs(np.array(W['absurd_times'][k]['mean']) - I[k]).max() < .01 for k in ('squared', 'Huber', 'absolute')) and np.allclose(W['weighting_the_rare_class']['plain']['mean'], I['plain'][:5], atol=1e-3), "the world's own numbers")
fig = re.search(r'const IN=\{(.*?)\};', s).group(1); F = {k: json.loads('[' + re.sub(r'(?<![\d])\.', '0.', v) + ']') for k, v in re.findall(r'(\w+):\[(.*?)\]', fig)}
near = lambda a, b, d: all(abs(u - v) <= .5 * 10 ** -d + 1e-9 for u, v in zip(a, b))
fact(near(F['dist'], [I[k][0] for k in ('squared', 'absolute', 'Huber', 'squared, clean times')], 1) and near(F['recall'], [I[k][1] for k in ('plain', 'weight 5', 'plain from 1/6')], 3) and near(F['precision'], [I[k][0] for k in ('plain', 'weight 5', 'plain from 1/6')], 3) and near(F['meanq'], [I[k][2] for k in ('wrong', 'wrong, smoothing 0.1', 'wrong, smoothing 0.2', 'wrong, smoothing 0.4')], 3), 'numbers of the figures')
z8 = dict(Nadia=5, Lena=3, Hugo=2, Omar=1, Rosa=-2, Ines=-3, Victor=-4, Tom=-5); wrong = lambda d: [k for k, v in z8.items() if (v - d > 0) != (k in ('Nadia', 'Lena', 'Omar'))]
fact(wrong(0) == ['Hugo'] and wrong(1.5) == ['Hugo', 'Omar'] and wrong(2.5) == ['Omar'], 'who is wrong')
e = y - 15 * x - 9; pl = np.where(e == 0, .5, np.sign(e)); fact(list(e) == [0, -17, 0, -9, 366] and pl.sum() == 0 and (pl * x).sum() == 0, 'absolute line rests')
q6, q59 = sg(-6), sg(-5.9); fact((round(q6, 5), round(q59, 5), round(q59 - q6, 5), round((q59 - q6) / .1, 4), round(2 * (1 - q6), 3), round(1 / q6)) == (.00247, .00273, .00026, .0026, 1.995, 404), 'two factors')
row('squared error', '2 × (1 - q) = 1.995', q6 * (1 - q6), 2 * (1 - q6) ** 2 * q6); row('cross-entropy', '1 ÷ q = 404', q6 * (1 - q6), 1 - q6)
far = N['one far wrong label']; fact([round(v[0], 2) for v in far.values()] == [.86, -.03], 'one far wrong label')
fact([round(I[k][4], 3) for k in ('wrong, smoothing 0.1', 'wrong, smoothing 0.2', 'wrong, smoothing 0.4', 'wrong')] == [.409, .414, .419, .407], 'smoothing undone')
fact(all((I[f'wrong, smoothing {s}'][1] - I[f'wrong, smoothing {s}'][4]) / (I[f'wrong, smoothing {s}'][1] - I['wrong'][1]) > .8 for s in ('0.1', '0.2', '0.4')), 'four fifths')
fact(round(I['weight 5 and plain from 1/6 decide alike'][0], 2) == .94 and round(I['wrong'][3], 2) == .76 and round(I['wrong'][0], 2) == .85, 'alike; sureness')
rr = [v[1] for v in N['inbox']['plain']['each']]; fact((round(min(rr), 2), round(max(rr), 2)) == (.07, .19), 'range of recall')
fact(round(-.9 * ln(.9) - .1 * ln(.1), 3) == .325 and round(sg(-2), 3) == round(1 - round(sg(2), 3), 3) == .119 and (60 + 435) / 2 == 247.5, 'floor, sigmoid(-2), mean at 40 words')
fact(I['the same with the three made-up clues'][0] > .99, 'alike with the made-up clues')
h = I['hinge and cross-entropy, made-up clues']; fact((round(h[0], 3), round(h[1], 3)) == (.897, .901) and max(v[3] for v in N['inbox']['hinge and cross-entropy, six clues']['each']) == 0, 'hinge against cross-entropy')
env = {}
for k in B:
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(B[k]['code'], env)
    if out.getvalue() != B[k]['out']: fail('OUTPUT DIFFERS', k)
    for which in ('code', 'out'):
        m = re.search(rf'<pre [^>]*data-{which}="{k}">(.*?)</pre>', s, re.S); done['facts'] += 1
        if html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).rstrip() != B[k][which].rstrip(): fail('PAGE DIFFERS', k, which)
print(done, 'problems', bad); sys.exit(bool(bad))
