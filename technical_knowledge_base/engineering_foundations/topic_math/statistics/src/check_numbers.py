"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b ÷ c = d" chain in digits in the lesson is worked out again at its printed precision; 2. numbers of the world's numbers.json and of
out/numbers.json are formatted and must be on the page; 3. facts stated in words are asserted; 4. the printed code is rerun."""
import contextlib, html, io, json, math, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
full = open(os.path.join(H, '../index.html')).read(); cut = full[full.index('id="t-read"'):full.index('id="rd-top"')]
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', cut, flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-'); page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', page)
load = lambda f: json.load(open(os.path.join(H, f)))
J = load('../../src/world/numbers.json'); W = {k: v['value'] for t in ('by_hand', 'grown') for k, v in J[t].items()}; N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, numbers=0, facts=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'√?\(?-?\d+(?:\.\d+)?[²]?(?:/\d+)?\)?[²]?'; ev = lambda t: eval(re.sub(r'√(\d[\d.]*)', r'(\1**.5)', re.sub(r'√\(', '1*S(', t)).replace('²', '**2').replace('×', '*').replace('÷', '/'), {'S': math.sqrt})
for l in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/√-])({num}(?: [×÷+-] {num})+) = (-?\d+(?:\.\d+)?)(?!\d|\.\d| [×÷]|²)', l):
        if l[:m.start()].rstrip()[-1:] in tuple('×÷+-/'): continue
        t = m.group(1)
        if t.count('(') != t.count(')'): continue
        v, w, d = ev(t), float(m.group(2)), len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - w) > .5 * 10 ** -d + 1e-9: print('  look:', m.group(0), v)     # printed inputs are rounded: read each of these
def on(v, d=0):
    done['numbers'] += 1
    if not re.search(rf'(?<![\d.]){re.escape(f"{v:.{d}f}")}(?![\d]|\.\d)', page): fail('NOT ON PAGE', f'{v:.{d}f}', v)
def fact(c, what):
    done['facts'] += 1
    if not c: fail('FALSE', what)
L = np.array([.40760596, 1.40760596, 2.40760596]); p = np.array([.25, .25, .5]); mu = float(p @ L); sd = W['truth.loss_sd'] if 'truth.loss_sd' in W else N['se']['1']
fact(abs(mu - W['truth.cross_entropy']) < 1e-6 and abs(W['truth.loss_variance'] - .6875) < 1e-9, 'the world agrees'); on(mu, 3); on(sd, 3); on(.6875, 4)
S = N['sentence']; [on(v, 2) for v in (S['mean'], S['median'], S['q25'], S['q75'], S['sum_of_printed'], 7.51, .27)]; fact(sum(v > S['mean'] for v in S['losses']) == 5, 'five above the mean')
fact(' '.join(S['words']) == 'the little boy was so excited as he bounced into the room .', 'the sentence'); fact(max(S['losses']) == S['losses'][8] and min(S['losses']) == S['losses'][10], 'bounced and the second the')
P = N['pile']; on(P['how_many']); on(P['mean'], 3); on(P['sd'], 3); [on(P['quantiles'][q], 2) for q in ('0.1', '0.25', '0.5', '0.75', '0.9', '0.99')]; on(100 * (1 - P['above_mean'])); on(P['mean_without_top_1_percent'], 3); on(P['median_without_top_1_percent'], 3); on(P['largest'], 1); on(P['quantiles']['0.5'], 3)
import grown
k14 = int((grown.loss > 14).sum()); fact(f'The {k14} losses above 14 ({100 * k14 / len(grown.loss):.2f}%) are not drawn; the largest is {P["largest"]:.1f}.' in page, 'caption: losses above 14')
T = N['tests']; A_, B_ = T['A'], T['B']; fact(A_['counts'] == [2, 6, 8] and B_['counts'] == [5, 5, 6], 'the two tests')
for t in (A_, B_): [on(t[k], 3) for k in ('mean', 'low', 'high')]
on(A_['s'], 3); on(A_['se'], 3); on(T['gap'] + 1e-9, 3); on(T['sd_of_gap'], 3); on(100 * T['chance_of_such_a_gap']); on(T['min'], 3); on(T['max'], 3); on(T['mean_of_100'], 3); on(2 * .6875 / 16, 4)
fact(T['caught'] == {'1': 1, '2': 2, '10': 10, '100': 98} and T['misses'] == [66, 85], 'caught'); 
for k in ('4', '16', '64', '256'): on(N['se'][k], 3)
[on(N['t'][k], 3) for k in N['t']]; C = N['coverage']; on(100 * C['16']['with_t'], 1); on(100 * C['16']['with_1.96'], 1); on(100 * C['4']['with_t'], 1); on(N['within_1.96']['16'], 3); on(N['half_width']['16'], 3)
n2 = N['words_for_second_decimal']; fact(round(n2, -3) == 106000 and round(n2 / 100, -1) == 1060 and round(math.sqrt(n2)) == 325, 'words for the second decimal')
fact(math.floor(.6875 / .0005) + 1 == 1376, '1,376 words'); fact(abs(N['pairs']['mean_sum_of_squares'] - .6875) < 1e-9 and np.allclose([N['pairs']['chance_of_gap'][k] for k in '012'], [6/16, 6/16, 4/16]), 'pairs'); on(float(np.repeat(L, A_['counts']).std()), 3)
b = N['boot_A']; on(b['sd'], 3); [on(v, 3) for v in b['q']]; on(b['first'][0]['mean'], 3); q = b['first'][0]['places']; fact((q.count(3), q.count(2), q.count(0)) == (1, 3, 5), 'first resample'); ms = [f['mean'] for f in b['first']]; on(min(ms), 3); on(max(ms), 3)
m4 = N['boot_400']; [on(v, 3) for v in (m4['median']['sample'], m4['median']['truth'], m4['median']['boot_sd'], m4['median']['true_sd'], *m4['median']['q'])]; on(100 * m4['how_often_median_interval_catches'], 1); on(m4['largest']['sample'], 2); on(m4['largest']['boot_sd'], 2); on(m4['largest']['true_sd'], 2); on(100 * m4['largest']['share_equal_to_sample']); on(m4['chance_a_point_is_in'], 2); fact(.48 < m4['fresh_larger'] < .54, 'half of the fresh tests')
G = N['stories']; on(G['how_many']); on(G['words_each']); [on(v, 2) for v in (G['easiest'], G['hardest'])]; [on(v, 3) for v in (G['sd_of_story_averages'], G['shuffled'], G['low'], G['high'])]; fact(f'2.950 ± {G["half_by_word"]:.4f}' in page and page.count(f'2.950 ± {G["half_by_story"]:.4f}') == 2, 'both intervals'); [on(round(v)) for q in (G['squares_by_word'], G['squares_by_story']) for v in (q, q ** .5)]; on(G['shortcut'], 4); on(G['ratio'], 2); fact(f"{G['shuffled']:.3f}" in full[full.index('dealt at random: sd'):][:40], 'the figure label of the shuffle'); on(G['by_word'], 4); on(G['by_story'], 4); need = (1.96 * grown.loss.std(ddof=1) / .005) ** 2; fact(round(need, -3) == 869000 and page.count('about 869000') == 2 and round(1.96 * 2.378 / .005) == 932 and '3.7 million' in page and round(G['stories_for_second_decimal'] * G['words_each'] / 1e6, 1) == 3.7, 'words needed'); on(__import__('scipy.stats').stats.t.ppf(.975, 3), 3); fact(round(G['words_worth'], -3) == 104000 and round(G['stories_for_second_decimal'], -2) == 18400 and page.count('about 18400') == 2, 'worth and stories needed'); on(sd / 32 ** .5, 3)
D = N['seeds']; fact(np.allclose(D['losses'], W['grown.held_out_loss']), 'seeds from the world'); [on(v, 4) for v in D['losses'] + [D['mean'], D['sd'], D['se'], D['half'], D['both'], 1.96 * G['by_story']]]; [on(v, 2) for k in ('3', '5') for v in D['sd_range'][k]]; fact(3 < G['by_story'] / D['sd'] < 4, 'three or four times')
M = N['batch']; fact(np.allclose(M['one'], W['eight.example_gradients_sat_dog']), 'eight slopes'); [on(v, 3) for v in M['one'] + W['eight.pair_gradients_sat_dog'] + [M['mean'], M['sd'], *M['se'].values()]]; on(100 * M['wrong_way_2']); on(100 * M['wrong_way_8']); fact(M['wrong_way_32'] < .001, 'almost none'); fact(np.allclose([(M['one'][i] + M['one'][i + 4]) / 2 for i in range(4)], W['eight.pair_gradients_sat_dog']), 'pairs first with fifth')
v8 = np.array(M['one']) - M['mean']; [on(v, 3) for v in v8]; on((v8 ** 2).sum(), 3); on((v8 ** 2).mean(), 3); on((v8 ** 2).mean() / 2, 3); on(2 * (v8 ** 2).mean(), 3); fact(' + '.join(f'{x:.3f}' for x in (2 * v8[0] ** 2, 2 * v8[2] ** 2, 3 * v8[4] ** 2, v8[7] ** 2)) in page, 'four squares'); K = N['noise_scale']; fact(round(K['batch'], -3) == 48000 and round(K['batch'] / 32, -2) == 1500, 'noise scale'); g_ = N['grown_batch']; r_ = [g_[k] / g_['length_of_whole_gradient'] for k in ('32', '2048')]; fact(round(r_[0]) == 39 and round(r_[1]) == 5, 'noise against gradient'); on(1.774 / .0459, 1); fact(abs(1501 / 376 - K['four_times']['32']) < .005 and abs(1.1 / 1.025 - K['four_times']['480000']) < .005, 'factors by hand'); on(2.378 / 203 ** .5, 3); on(g_['length_of_whole_gradient'], 4); on(N['seeds']['sd'], 5); on(N['seeds']['se'], 5); [on(K['four_times'][k], 2) for k in ('32', '480000')]; on(math.exp(-2) / (1 + math.e + math.exp(-2)), 3)
xA = np.repeat(L, A_['counts']); dA = xA - xA.mean(); on((dA ** 2).sum(), 2); on((dA ** 2).sum() / 15, 3); on((dA ** 2).sum() / 16, 3); [on(v, 3) for v in sorted(set(np.round(dA, 6)))]; [on(v, 6) for v in sorted(set(np.round(dA ** 2, 6)))]; fact('3.78125 + 0.84375 + 3.125 = 7.75' in page, 'sum of squares')
q = np.array([.66524096, .24472847, .09003057]); tot = 0.; tt = __import__('scipy.stats').stats.t.ppf(.975, 29); lg = math.lgamma
for a in range(31):
    for c in range(31 - a):
        x = np.repeat(L, [a, 30 - a - c, c]); tot += math.exp(lg(31) - lg(a + 1) - lg(c + 1) - lg(31 - a - c) + a * math.log(q[0]) + (30 - a - c) * math.log(q[1]) + c * math.log(q[2])) * (abs(x.mean() - q @ L) <= tt * x.std(ddof=1) / 30 ** .5)
fact(f'{100 * tot:.1f}' == '93.3' and full.count('93.3%') >= 2, 'A0 and A5: exact coverage at n = 30')
g = N['grown_batch']; [on(g[k], 3) for k in ('32', '128', '512', '2048')]; on(g['weights'])
E = N['log']; on(E['e_to_mean'], 1); on(E['mean_probability'], 3); on(E['median_probability'], 3); on(N['correlation']['model_and_rival'], 2); on(N['correlation']['next_word'], 3); [on(v, 3) for row in N['ema'] for v in row[2:]]
fact(abs(np.corrcoef([1, 2, 3, 4], [2, 1, 4, 5])[0, 1] - .85) < .005, 'correlation by hand'); u = .9 ** np.arange(2000) * .1; fact(abs((u ** 2).sum() - 1 / 19) < 1e-9, '1/19'); on(4.303 / 3 ** .5, 1)
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (c.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
cv = load('out/cv.json'); fact(all(.86 < c['covers_own_model'] < .875 for c in cv) and 'about 87%' in full, 'cross-validation about 87%'); fact('RLHF data selection' not in full and 'id="rd-s13"' not in full and 'only six values' not in full, 'old errors gone')
print(done, 'problems', bad); sys.exit(1 if bad else 0)
