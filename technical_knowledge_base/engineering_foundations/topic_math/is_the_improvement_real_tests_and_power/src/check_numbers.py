"""The lesson's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b ÷ c = d" chain in digits is worked out again at its printed precision; 2. every number of out/numbers.json that the lesson uses is
formatted and must be on the page; 3. facts stated in words are asserted; 4. the printed code is rerun."""
import contextlib, html, io, json, math, os, re, sys
import numpy as np
from scipy import stats
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
full = open(os.path.join(H, '../index.html')).read(); cut = full[full.index('id="t-read"'):full.index('id="rd-s7"')]
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', cut, flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-'); page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', page)
load = lambda f: json.load(open(os.path.join(H, f)))
N = load('out/numbers.json'); B = load('out/blocks.json'); bad = 0; done = dict(chains=0, numbers=0, facts=0)
def fail(*a):
    global bad
    bad += 1; print(*a)
num = r'√?\(?-?\d+(?:\.\d+)?[²]?(?:/\d+)?\)?[²]?'; ev = lambda t: eval(re.sub(r'√(\d[\d.]*)', r'(\1**.5)', re.sub(r'√\(', '1*S(', t)).replace('²', '**2').replace('×', '*').replace('÷', '/'), {'S': math.sqrt})
for l in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/√-])({num}(?: [×÷+-] {num})+) = (-?\d+(?:\.\d+)?)(%?)(?!\d|\.\d| [×÷]|²)', l):
        if l[:m.start()].rstrip()[-1:] in tuple('×÷+-/'): continue
        t = m.group(1)
        if t.count('(') != t.count(')'): continue
        v, w, d = ev(t) * (100 if m.group(3) else 1), float(m.group(2)), len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - w) > .5 * 10 ** -d + 1e-9: print('  look:', m.group(0), v)     # printed inputs are rounded: read each of these
def on(v, d=0, k=1):
    done['numbers'] += 1; s = f'{v:.{d}f}'
    if len(re.findall(rf'(?<![\d.]){re.escape(s)}(?![\d]|\.\d)', page)) < k: fail('NOT ON PAGE', s, v)
def fact(c, what):
    done['facts'] += 1
    if not c: fail('FALSE', what)
says = lambda *t: [fact(x in page, 'on the page: ' + x) for x in t]
T = N['truth']; W = N['twenty']; [on(v, 3) for q in ('model_losses', 'rival_losses', 'gains') for r in T[q] for v in (r if q == 'gains' else [r[1] if r is T[q][1] else r[0], r[2]])]
[on(T[k], 3) for k in ('gain', 'sd_gain', 'var_gain', 'var_model', 'var_rival', 'var_sum', 'sd_unpaired', 'covariance')]
for q in ('model', 'rival', 'gain'): [on(W[q][k], 3) for k in ('mean', 'low', 'high')]
fact([(n, round(v, 3)) for n, v in W['classes']] == [(8, -.144), (3, .856), (6, -.059), (3, .941)], 'the table of gains'); on(W['as_far']); on(W['patterns']); on(W['p_flip'], 3, 3); on(W['p_one_side'], 3); on(W['p_t'], 3); on(W['t'], 2); on(W['se'], 3); on(W['multiplier'], 3); on(W['half'], 3); on(W['gain']['s'], 3)
fact(W['flipped_first'] == 12 and W['far_of_ten'] == 0 and W['far_of_1000'] == 83, 'coins'); [on(v, 3) for v in (W['rounds'][0], min(W['rounds']), max(W['rounds']))]; [on(W['unpaired'][k], 3) for k in ('se', 'low', 'high')]; on(W['unpaired']['p'], 2)
on(100 * N['flip_false_alarm_same_shape'], 1); fact(2 ** 100 > 1e30, '100 words'); fact(round(.36 * 25) == 9 and round(100 * 5 / 85) == 6, '200 ideas')
P = N['power']; [on(100 * P[k]['found']) for k in ('10', '20', '24', '40')]; fact(100 - round(100 * P['20']['found']) == 32, '32 in 100 miss'); on(P['24']['multiplier'], 2); on(P['10']['gain_when_found'], 3); on(100 * P['10']['wrong_side'], 1); fact(.79 < P['unpaired_135'] < .82, 'unpaired simulation')
D = N['needed']; on(D['sum'], 3); on(D['z80'], 3); on(D['paired'], 1); fact(math.ceil(D['paired']) == 24 and math.ceil(D['unpaired']) == 135 and math.ceil(D['sentences']) == 197, 'words needed'); on(100 * D['power_100_sentences']); on(D['bonferroni_line'], 2); on(D['bonferroni_words_factor'], 1); on(D['more_90'], 3); fact(abs((D['more_90'] / D['sum']) ** 2 - 1.34) < .005, '1.34')
F, A, S = N['first20'], N['all'], N['sets']; on(F['words']); [(on(F[q]['mean'], 3), on(F[q]['half'], 3)) for q in ('model', 'rival', 'gain')]; on(F['gain']['by_word'], 4); on(F['gain']['by_story'], 4); on(F['gain']['low'], 3); on(F['gain']['high'], 3); on(F['gain']['p'], 3, 2)
on(A['words']); on(A['stories']); on(A['gain']['mean'], 4); on(A['gain']['by_word'], 5); on(A['gain']['by_story'], 5); fact(round(100 * A['ratio_gain']) == 109 and A['ratio_loss'] > 2, '9% more, and more than double'); on(A['sd_gain'], 3); on(A['sd_unpaired'], 3); fact(round(A['words_needed'], -1) == 5480 and round(A['words_needed_unpaired'], -3) == 118000 and round(A['stories_needed']) == 32 and round(A['stories_needed_unpaired'], -2) == 2500 and round(A['words'] / A['stories']) == 203, 'needed on the grown pair')
fact((S['how_many'], S['found'], S['below_zero'], S['found_unpaired']) == (109, 64, 4, 0) and round(100 * S['found'] / 109) == 59 and round(100 * S['found_32_stories']) == 78, 'the 109 sets')
M = N['many']; fact(M['shown'] == [2, 1, 2] and all(c > 0 for r in M['shown_calls'] for c in r), 'winners'); [on(v, 3) for v in M['shown_best']]; on(M['best'], 3); fact(round(M['best_against_real_gain'], 1) == 2.5 and round(M['at_least_one'], 2) == .64 and round(M['one_minus'], 2) == .64, 'twenty rivals'); on(M['bonferroni'], 3); fact(round(.95 ** 20, 2) == .36 and round(100 * (1 - .95 ** 30)) == 79, '0.95 to the power')
K = N['peek']; [on(100 * v, 1) for v in K['rates'].values()]; fact(K['shown_crossing'] == 2 and K['shown_at_end'] == 1 and round(100 * K['independent_ten']) == 40, 'looks')
Q, Z = N['right']['first20'], N['right']['all']; [on(Q[k]) for k in ('both', 'neither', 'only_rival', 'only_model')]; [on(Z[k]) for k in ('only_rival', 'only_model')]; on(100 * Q['acc_model'], 1); on(100 * Q['acc_rival'], 1); on(Q['z'], 2); on(Q['p'], 2); on(Z['z'], 1); on(100 * Z['gain'], 2); on(Z['only_rival'] - Z['only_model']); fact(round(100 * Q['by_story'] / Q['by_word']) == 110, '10% larger'); fact(abs(stats.chi2.sf(225 / 45, 1) - .025) < .0005, '30 against 15')
C, V = N['table'], N['five']; [on(C[k]['loss'], 4) for k in C]; [(on(C[k]['gain'], 4), on(C[k]['half'], 4)) for k in C]; on(C['A']['p'], 3); fact(N['pairs_beyond'] == 6, 'six of ten pairs'); on(V['mean_model'], 4); on(V['mean_rival'], 4); on(V['sd_model'], 5); on(V['sd_rival'], 5); on(V['gain'], 4); on(V['se'], 5); on(V['half'], 4); on(V['two_runs'], 4); on(V['multiplier_8'], 3); on(V['welch_df'], 1); fact(round(V['welch_half'], 4) == round(V['half'], 4), 'Welch, same interval'); [on(v, 1) for v in V['perplexity']]; fact(round(404480 / 336384, 1) == 1.2, '20% more weights'); fact(min(V['model']) > max(V['rival']), 'all below')
O = N['problem']; [on(O[k], 3) for k in ('model', 'even', 'habit', 'gain1', 'sd1', 'gain2', 'sd2')]; fact(math.ceil(O['n1']) == 18 and round(O['n2']) == 272, 'the combined problem'); says('0.0589', '-0.288', '0.405')
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (c.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
on(N['twenty']['unpaired']['multiplier'], 3); _z = [math.exp(v) for v in (2, 1, 0)]; _r = [math.exp(v) for v in (2, 1, 1)]
on(_z[2] / sum(_z), 3); on(_r[2] / sum(_r), 3); on(-math.log(_z[2] / sum(_z)), 3); on(-math.log(_r[2] / sum(_r)), 3)
on(W['model']['s'] ** 2, 3); on(W['rival']['s'] ** 2, 3); on(T['sd_unpaired'] / 20 ** .5, 3); on(W['unpaired']['df'])
for f_, g_ in ((1/4, T['gains'][0][0]), (1/4, T['gains'][0][2]), (3/8, T['gains'][1][0]), (1/8, T['gains'][1][2])): on(g_ - T['gain'], 3); on((g_ - T['gain']) ** 2, 3)
fact(abs(sum(p_ * v_ for p_, v_ in ((1/4, T['gains'][0][0]), (1/4, T['gains'][0][2]), (3/8, T['gains'][1][0]), (1/8, T['gains'][1][2]))) - T['gain']) < 1e-12, 'frequencies')
Y = A['story_sd']; on(Y['gain'], 4); on(Y['model'], 3); on(Y['rival'], 3); on(A['model']['by_story'], 5); on(A['rival']['by_story'], 5); on(math.hypot(Y['model'], Y['rival']), 3)
fact(round(A['stories_needed_unpaired'] / A['stories_needed']) == 79 and round(D['unpaired'] / D['paired']) == 6 and round((A['sd_unpaired'] / A['sd_gain']) ** 2) == 22, 'factors 79, 6, 22')
fact(round(A['words_needed'] * A['stories'] / A['words']) == 27 and round(A['words_needed_unpaired'] * A['stories'] / A['words'], -1) == 580, 'the shortcut'); fact(round(1.96 * 0 + 14 / 4775 * 100, 1) == .3, '0.3 points')
on(V['half_paired_by_seed'], 4); fact(round(W['wilcoxon_p'], 2) == 1 and round(D['power_100_t'], 2) == .51 and round(D['power_10_z'], 2) == .35, 'Wilcoxon, 51%, 35%')
q_ = N['seeds']; on(q_['sd_of_difference'], 4); fact(math.ceil(q_['formula']) == 9 and q_['t_needed'] == 10 and q_['t_two_wide'] > .99, 'seeds needed'); fact(round(V['corr_by_seed'], 2) == .91, '0.91')
P_ = ((1/8, 1/8, 1/4), (1/4, 1/8, 1/8)); [on((v - T['model_mean']) ** 2, 3) for row_ in T['model_losses'] for v in row_]; on(T['model_mean'], 3); on(T['rival_mean'], 3)
fact(abs(sum(p * v for a_, b_ in zip(P_, T['model_losses']) for p, v in zip(a_, b_)) - T['model_mean']) < 1e-9, 'the model in eighths'); fact(round(A['words_needed_unpaired'], -2) in (118200, 118100, 118400) and round((2.802 * 3.365 / .0274) ** 2, -2) == 118400, '118,400 from the printed numbers')
on(Y['plain'], 4); fact(S['significantly_below'] == 0, 'none significantly below 0')
fact(round(stats.t.ppf(.975, 31), 2) == 2.04 and math.ceil((2.802 * Y['plain'] / .0274) ** 2) == 34 and round(A['stories_needed_unpaired'], -1) in (2520, 2530) and round(2530 / 32) == 79, 'line for 32 stories; 34; 79'); fact(round(F['gain']['by_story'] / F['gain']['by_word'], 2) == 1.15, '15%'); fact(round(.0029 / V['sd_model'], 1) == 1.5, '1.5 seed spreads'); fact(stats.norm.cdf(-1.96 - .274 / (.475 / 24 ** .5)) < 1e-5, 'lower line')
print(done, 'problems', bad); sys.exit(1 if bad else 0)
