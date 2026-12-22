"""The Reading tab's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits is worked out again, at its printed precision;
2. numbers of the world's numbers.json and of out/numbers.json are formatted and must be on the tab;
3. facts that the text states in words are asserted; the printed code is rerun and its output must be the real one."""
import contextlib, html, io, json, math, os, re, sys, warnings
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; warnings.filterwarnings('ignore', message='reduction: .mean.')
full = open(os.path.join(H, '../index.html')).read(); cut = full[full.index('id="t-read"'):full.index('id="t-adv"')]
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', cut, flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-'); page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', page)
load = lambda f: json.load(open(os.path.join(H, f)))
W = load('../../src/world/numbers.json'); world = {k: v['value'] for k, v in W['by_hand'].items()}; N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, numbers=0, facts=0); ln = math.log


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?(?:/\d+)?\)?'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({num}(?: [×÷+-] {num})+) = (-?\d+(?:\.\d+)?(?:/\d+)?)(?!\d|\.\d| [×÷])', line):
        head = line[:m.start()].rstrip()
        if head[-1:] in '×÷+-/' and head[-1:]: continue
        v = eval(re.sub(r'(\d+)/(\d+)', r'(\1/\2)', m.group(1)).replace('×', '*').replace('÷', '/')); w = eval(m.group(2)); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - w) > (1e-9 if '/' in m.group(2) else .5 * 10 ** -d + 1e-9 + (.0015 if d else 0)): fail('ARITHMETIC', m.group(0), 'is', v)


def on(v, d=0):
    done['numbers'] += 1; s = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(s) + r'(?![\d]|\.\d)', page): fail('NOT ON PAGE', s)


def fact(c, s):
    done['facts'] += 1
    if not c: fail('FACT', s)


t = N['table']; fact(abs(t['I_bits'] - world['truth.mutual_information'] / ln(2)) < 1e-9 or abs(t['I'] - world['truth.mutual_information']) < 1e-9, 'the world agrees on the mutual information')
on(t['H_next'], 3); on(t['left_back'], 3); on(t['H_before_given'][0], 3); on(t['I_bits'], 3); on(t['I_bits'], 4); on(t['I'], 4); on(t['H_pair'], 1); on(-t['terms_bits'][0][0], 3); on(t['terms_bits'][0][2], 3); on(sum(t['terms_bits'][0]), 3)
fact(round(100 * t['I_bits'] / t['H_next']) == 4, 'about 4%'); fact(abs(t['I_bits'] * ln(2) - .042) < .0005, 'bits to nats')
for v in N['snow'].values(): on(v, 3)
on(N['square']['H_Y'], 3); w = N['whisper']
for k in ('H1', 'I1', 'H2', 'I2'): on(w[k], 3)
on(w['wrong2'], 2); on(w['more'][4][2], 3); on(w['more'][9][2], 3); fact(all(a[2] > b[2] for a, b in zip(w['more'], w['more'][1:])), 'never up')
for h, j, p, q, l in N['games2']: on(l, 3)
fact(abs(sum(p * l for h, j, p, q, l in N['games2']) - N['game']['2'][1]) < 1e-9, 'the nine games average to the loss at N = 2')
for k in ('2', '4', '8', '64'): on(N['list_alone'][k], 4)
fact(all(abs(N['list_alone'][k] + v[2] - t['I']) < 1e-9 for k, v in N['game'].items()), 'list alone plus saving is the whole'); on(N['sensor']['more']['224'][1], 2); on(N['sensor']['more']['4096'][1], 2); on(N['features'][0], 2)
fact(len(re.findall(r'1\.75 to 1\.88', page)) == 0, 'the two ends are never written as an interval')
L = N['six_lists']; fact([round(v[0], 9) for v in L.values()] == [3, 5, 9, 2, 7, 6] and [round(v[1], 9) for v in L.values()] == [6, 7, 9, 2, 5, 3], 'the six lists in 32nds')
fact([f'{abs(v[2]):.4f}' for v in L.values()] == ['0.0080', '0.0026', '0.0000', '0.0000', '0.0026', '0.0080'] and abs(sum(v[2] for v in L.values()) - N['list_alone']['2']) < 1e-12, 'what each list adds')
q = N['sensor']['near']; fact(.72 < q['224'] < .78 and .09 < q['16'] < .12, 'strangers near the first reading: 3 of 4 games, 1 of 10'); W = N['split']; fact([f'{W[k][1]:.4f}' for k in ('without', 'with')] == ['0.6931', '0.6718'], 'the place, without and with the word before')
fact([f'{u - v:.4f}' for u, v in zip(W['without'], W['with'])] == ['0.0212', '0.0213', '0.0425'], 'the savings of the pair rule')
fact(all(abs(N['list_alone'][k] * int(k) / 0.042475 - 1) < .03 for k in ('2', '4', '8', '64')), 'the list keeps about 1/N')
S = N['stories']; fact([{round(x, 2) for x in v} for v in S['parts'].values()] == [{1.94}, {1.9}], '1 and 2 million of the pairs')
fact(round(S['kinds']['real'][0], -3) == 155000 and round(S['kinds']['shuffled'][0], -4) == 530000 and S['kinds']['shuffled'][1] > .5, 'different pairs, real and shuffled')
fact(1 / 6.5 < N['twenty_unlinked'][2] <= N['twenty_unlinked'][1] < 1 / 5.5 and round(N['twenty_unlinked'][0], 3) in (.085, .086), 'unlinked sets of 20 that show 0.149 or more')
fact(N['stories']['train'][1] - N['stories']['train'][2] < N['stories']['saved'] and round(1.879 - .183, 3) == 1.696, 'subtracting goes below the certified value')
one = ln(2) + ln(4 / 7); on(one, 3); on(ln(2) + ln(3 / 7), 3); fact(3 < one / t['I'] < 3.3, 'three times the truth')
sv = [ln(2) - g[4] for g in N['games2']]; on(min(sv), 3); on(max(sv), 3)
for k in ('2', '4', '8', '64'):
    for v in N['game'][k]: on(v, 4)
g = [N['game'][str(2 ** i)] for i in range(1, 7)]; fact(all(a[1] < b[1] and a[2] < b[2] < t['I'] for a, b in zip(g, g[1:])), 'the loss rises, the bound tightens, below the truth')
s = N['sensor']; on(s['I'], 2); on(s['narrower'], 1); on(s['noise'], 5); fact(abs(ln(s['narrower']) - s['I']) < 1e-9 and 223 < math.exp(s['I']) < 224, 'ln of narrower; more than 224 candidates')
for k in ('2', '16', '256', '1024'): on(s['runs'][k][0], 2); on(s['runs'][k][1], 2); fact(s['runs'][k][1] < min(s['runs'][k][0], s['I']), 'below the ceiling and the truth')
on(s['runs']['16'][2], 3); on(N['clip'][0], 1); fact(N['clip'][1] == 15, '15 bits'); on(ln(64), 3)
c = N['coins']; fact(len(c) == 16 and sum(c) / 16 == .25 and c.count(1.0) == 4, 'two coins')
on(N['dice']['100'][0], 2); on(N['dice']['1000'][0], 3); on(N['dice']['10000'][0], 3); on(81 / 2000, 4); fact(N['shown_100'] == [0, 5, 35], 'the shown throws')
for k, d in (('100', 3), ('1000', 3), ('10000', 3)): on(N['shown_throws'][k], d)
for v, w in zip(N['twenty_exact'], N['twenty']['20']): on(v, 3); fact(abs(v - w) < .004, 'the simulated 20 moments agree with the exact value')
r = N['stories']; on(r['common'], 3); on(r['last'], 3); on(r['saved'], 3); on(r['saved_bits'], 3); on(r['held'][1], 3); on(r['train'][1], 3); on(r['train'][2], 3); fact(8.9 < r['train'][0] / r['held'][0] < 9, 'nine times the data')
fact(max(r['held'][2:]) - min(r['held'][2:]) < .002, 'the shuffled value hardly depends on the shuffle')
fact(N['versions']['torch'].startswith('2.15.0') and N['versions']['numpy'] == '2.5.5', 'versions')
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, src in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(src, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (src.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
print(done, 'problems', bad); sys.exit(1 if bad else 0)
