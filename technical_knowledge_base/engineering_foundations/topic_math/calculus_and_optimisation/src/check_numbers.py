"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits on the page is worked out again, at its printed precision;
2. the numbers of the text must be on the page and follow from out/numbers.json, out/grown.json, the old runs in inputs/ or a calculation here;
3. the printed code and output must be the real ones (rerun here)."""
import contextlib, html, io, json, os, re, statistics as st, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-')
page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', page)
load = lambda f: json.load(open(os.path.join(H, f)))
world = {k: v['value'] for k, v in load('../../src/world/numbers.json')['by_hand'].items()}; N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, numbers=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?\)?'
expr = rf'\(?{num}(?: [×÷+-] {num})+\)?(?: [×÷+-] {num})*'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({expr}) = (-?\d+(?:\.\d+)?)(%?)(?!\d|\.\d| [×÷])', line):
        head = line[:m.start()].rstrip()                     # skip vectors, shapes and the tail of a longer formula
        if head[-1:] in '×÷+-/λ':
            continue
        if m.group(1).startswith('336384') or m.group(1) == '-1.11 - 2.1': continue   # in billions, checked below; two formulas side by side
        try: v = eval(m.group(1).replace('×', '*').replace('÷', '/'))
        except SyntaxError: continue
        if m.group(3): v *= 100
        d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - float(m.group(2))) > .5 * 10 ** -d + 1e-9 + (.002 if d else 0): fail('ARITHMETIC', m.group(0), 'is', v)


def has(s, *ok):
    """s is on the page, and every condition behind it holds"""
    done['numbers'] += 1
    if s not in page: fail('NOT ON PAGE', s)
    if not all(ok): fail('NOT TRUE', s)


near = lambda a, b, tol=5e-4: np.allclose(a, b, atol=tol, rtol=0)
G = load('out/grown.json'); r3 = lambda v, d=3: f'{v:.{d}f}'
# opening
fig = json.loads(re.search(r'GDD=(.*);', open(os.path.join(H, 'parts/20_js_gd_data.js')).read())[1])
for k, row in (('1', '1.628 1.267 1.193 1.068 1.040'), ('2', '1.628 1.274 1.157 1.048 1.040'), ('2.5', '1.628 1.390 1.218 1.197 1.204')):
    v = [fig['gap'][k][i] for i in (0, 1, 2, 10, 40)]; has(f'step {k}\n' if 0 else f'loss with step {k}', near(v, [float(x) for x in row.split()], 6e-4))
    for x in row.split(): has(x)
b = N['bounce']; has('between 1.204 and 1.202', near(b['losses'], [1.204, 1.202])); has('1.040', near(world['eight.loss_floor'], 1.040))
# 1
for d, s, q in ((.1, '3.63', '6.3'), (.01, '3.0603', '6.03'), (.001, '3.006003', '6.003')): has(s, near(3 * (1 + d) ** 2, float(s), 1e-9)); has(q, near((3 * (1 + d) ** 2 - 3) / d, float(q), 1e-9))
q = np.exp([2., 1, 0]); q /= q.sum(); has('0.090 × 0.910 = 0.082', near(q[2] * (1 - q[2]), .082))
# 2
for d, l in ((.1, '1.331 1.3 1.33'), (.01, '1.030301 1.03 1.0303')): assert near([(1 + d) ** 3, 1 + 3 * d, 1 + 3 * d + 3 * d * d], [float(x) for x in l.split()], 1e-9); [has(x) for x in l.split()]
o = N['one_update']; has('-0.496', near(o['slope'], .496)); has('0.192', near(o['gHg'], .192)); has('0.496 ÷ 0.192 = 2.58', near(o['bowl_bottom'], 2.58, 5e-3)); has('lowest at 1.46', near(o['real_lowest_at'], 1.46, 5e-3))
for e, l in ((.1, '1.579 1.580 1.580'), (.5, '1.380 1.404 1.409'), (1.5, '0.884 1.100 1.224'), (3, '0.139 1.004 1.545')):
    has(l.split()[0], near(next(x for x in o['rows'] if x[0] == e)[1:], [float(x) for x in l.split()], 6e-4)); [has(x) for x in l.split()]
# 3
for e, l in ((.1, '1, 0.6, 0.36, 0.216, 0.130'), (.4, '1, -0.6, 0.36, -0.216'), (.6, '1, -1.4, 1.96, -2.744, 3.842')): has(l, near([(1 - 4 * e) ** k for k in range(len(l.split(',')))], [float(x) for x in l.split(',')], 6e-4))
# 4
HS = np.array([[4., -4], [-4, 10]]); g = lambda a, b: HS @ [a, b]; f = lambda a, b: 2 * a * a - 4 * a * b + 5 * b * b
assert near(g(1, 1), [0, 6]) and near(g(2, 1), [4, 2]) and near(g(1, 2), [-4, 16]) and near(np.linalg.eigvalsh(HS), [2, 12], 1e-9) and near(HS @ [-1, 2], 12 * np.array([-1, 2])); has('14', f(1, 2) == 14 == f(1, 1) + 6 + 5); has('eigenvalues double too, to 2 and 12')
n = 336384; has('113 billion', near(n * n / 1e9, 113, .5)); has('453 GB', near(n * n * 4 / 1e9, 453, .6))
# 5
p = N['bowl']['0.21']['path']; has('(7.9, -1.1) → (6.24, 1.21) → (4.93, -1.33)', near(p[1:4], [[7.9, -1.1], [6.24, 1.21], [4.93, -1.33]], .005))
c = N['curvature_best']; has('0, 0, 0.097, 0.140, 0.668 and 0.970', near(c, [0, 0, .097, .140, .668, .970])); has('2 ÷ 0.9697 = 2.063', near(N['limit'], 2.063)); has('0.972, which gives 2.058', near([N['curvature_start'][-1], N['limit_start']], [.972, 2.058]))
t = N['limit_test']
for e, a, z in (('2.0', '0.000000', '0.000000'), ('2.06', '0.000007', '0.000000'), ('2.065', '0.000958', '0.000950'), ('2.07', '0.002903', '0.002903'), ('2.5', '0.164295', '0.164295')): has(a, near(t[e]['after']['1000'], float(a), 6e-7)); has(z, near(t[e]['after']['20000'], float(z), 6e-7))
has('0.97 near the middle, 0.53 at A and 0.54 at B', near([b['length'], b['curvature'][0], max(b['curvature']), b['curvature'][-1], b['mean_curvature']], [1.22, .53, .97, .54, .8], 5e-3) and b['back'] < 1e-12)
J = N['jumps']   # the walk at step 2.5: slope, length, average curvature, slope on arrival
for k, row in ((4, '0.079 0.963 -1.41 0.111'), (5, '0.111 0.958 -1.39 0.155'), (6, '0.155 0.947 -1.37 0.212'), (12, '0.475 0.807 -1.02 0.484'), (-1, '0.488 0.800 -1.00 0.488')): x = J[k]; has(row.replace(' ', '\n\n'), near([abs(x[0]), x[2], abs(x[3])], [float(y) for y in np.array(row.split())[[0, 1, 3]]], 6e-4) and near(1 - 2.5 * x[2], float(row.split()[2]), 5.1e-3) and near(abs((1 - 2.5 * x[2]) * x[0]), abs(x[3]), 1e-9))
has('five jumps later', len(J[7:12]) == 5); has('After four jumps the slope is 0.079', near(abs(J[4][0]), .079)); has('2.5 × 0.079 = 0.1975'); has('0.1975 × 0.963 = 0.190'); has('0.079 - 0.190 = -0.111'); has('1 - 2.5 × 0.963 = -1.41'); has('does not swing', near(N['jumps_from_outside'][:4], [1.34, 1.25, 1.23, 1.22], 5e-3) and near(N['jumps_from_outside'][4:], 1.22, 5e-3)); gap = [abs(J[-1][0]) - abs(x[0]) for x in J[10:15]]; has('closes about two thirds of the gap', all(.2 < b_ / a_ < .5 for a_, b_ in zip(gap, gap[1:]))); has('is 0.80, so the factor is 1 - 2.5 × 0.80 = -1'); has('= 2.74 per unit', near(3 / 6 ** .5 * 5 ** .5, 2.74, 5e-3)); has('7.5 × 0.25 = 1.875'); has('"cat dog cat": 0.94. The "dog" examples add 0.03', near(N['round_direction'], 1.875 / 2 + .03, 5e-3))
has('from 1.628 to 1.545', next(x for x in o['rows'] if x[0] == 3)[3] < o['rows'][0][1])
q_ = lambda M: (lambda e: e / e.sum(1, keepdims=True))(np.exp(XX @ M.T)); XX = np.array([[2, 1]] * 4 + [[0, 1]] * 4, float); YY = np.eye(3)[[0, 1, 2, 2, 0, 0, 1, 2]]; W0 = np.array([[1., 0], [0, 1], [1, -2]]); GG = lambda M: (q_(M) - YY).T @ XX / 8
A = W0.copy()
for _ in range(20000): A = A - 2.5 * GG(A)
Z = [q_(A - k * 1.25 * GG(A))[0, 2] for k in range(3)]; has('0.16 at A, 0.50 in the middle, at the lowest point, and 0.84 at B', near(Z, [.16, .5, .84], 5e-3)); has('0.25 in the middle and 0.13 at both ends', near([z * (1 - z) for z in Z], [.13, .25, .13], 5e-3)); x2 = np.linalg.eigvalsh(XX.T @ XX / 8)[-1]; has('as close as you like to 1.309', near([x2, x2 / 2], [2.618, 1.309])); has('the limit there is 1.53', near(4 / x2, 1.53, 5e-3)); assert near(XX.T @ XX / 8, [[2, 1], [1, 1]], 1e-12)
g0 = GG(W0); has('0.1724 + 0.0076 + 0.0000 + 0.0507 + 0.1681 + 0.0976', near(g0 ** 2, [[.1724, .0076], [0, .0507], [.1681, .0976]], 6e-5)); assert near(g0, [[.4152, .0874], [-.0053, .2251], [-.41, -.3124]], 6e-5); has('¼ × ln 4 + ¼ × ln 4 + ½ × ln 2 = 1.040', near(np.log(4) / 2 + np.log(2) / 2, 1.040))
assert [f(2, 1), f(1, 2), f(2, 2)] == [5, 14, 12]; has('12 - 5 - 14 + 3 = -4'); assert near(HS @ [-1, 2], [-12, 24]) and np.array([-1, 2]) @ HS @ [-1, 2] == 60
# 6
B_ = N['bowl']; has('44 updates', B_['0.1']['to_1_percent'] == 44); has('arrives after 23', B_['best']['to_1_percent'] == 23); has('about 230 updates', near(B_['steps_1_percent_ratio_100'], 230, 1)); has('Best step 1.876 (from unrounded curvatures), factor 0.819', near([N['best_step'], N['best_factor']], [1.876, .819]))
assert near(t['1.0']['after']['50'],  1e-5, 5e-7); has('by 0.0000000006 with step 1.876', near(t['1.876']['after']['50'], 6e-10, 5e-11)); has('0.00002 with step 2, and by 0.003 with step 2.06', near(t['2.0']['after']['50'], 2e-5, 5e-6) and near(t['2.06']['after']['50'], .003))
# 7
m = B_['momentum 0.2 0.5']; assert near([x[1] for x in m['path'][:5]], [1, -1, 0, .5, -.25], 1e-9); has('10, 8, 5.4, 3.02', near([x[0] for x in m['path'][:4]], [10, 8, 5.4, 3.02], 1e-9)); has('10, 8, 6.4, 5.12', near([x[0] for x in B_['0.2']['path'][:4]], [10, 8, 6.4, 5.12], 1e-9))
has('needs 12 updates to 1%', m['to_1_percent'] == 12); has('walk to 1% needs 10 updates', B_['momentum tuned']['to_1_percent'] == 10 and near(B_['tuned'], [.23, .27], .005)); has('takes 84 updates', B_['momentum 0.2 0.9']['to_1_percent'] == 84); has('that is 3.09', near(3 / c[-1], 3.09, .005))
me = N['momentum_eight']; has('within 0.000001 of the lowest', me['2.5, 0.5']['20'] < 1e-6); has('0.000007 above', near(me['3, 0.5']['20'], 7e-6, 5e-7) and me['3, 0.5']['20000'] < 1e-9); has('about 0.027 above', near(me['3.2, 0.5']['20000'], .027, 5e-4))
beta = lambda k: ((k ** .5 - 1) / (k ** .5 + 1)) ** 2; has('it is the best for about 1400', near(beta(1440), .9, 1e-3))
# 8
r = G['trained']; top = r['power'][-1]; has('the last three are 0.9109, 0.9109 and 0.9109', near(top, .911) and near(r['largest'][-1], top)); has('2 ÷ 0.911 = 2.2', near(2 / top, 2.2, .01))
for k, s, u, hi, end in (('0.5', '1.1', 0, 2.905, 2.722), ('0.9', '2.0', 0, 2.905, 2.626), ('1.1', '2.4', 24, 2.905, 2.608), ('1.5', '3.3', 30, 3.031, 2.572)):
    L = r['descent'][k]; has(s, near(float(k) * 2 / top, float(s), .05)); has(r3(end), sum(b > a for a, b in zip(L, L[1:])) == u and near([max(L), sum(L[-10:]) / 10], [hi, end]))
x = r['batches_of_128']; has('between 0.85 and 1.47, a limit between 1.4 and 2.4', len(x) == 20 and near([min(x), max(x), 2 / max(x), 2 / min(x)], [.85, 1.47, 1.4, 2.4], .05))
s = G['start']; has(f"the largest curvature is {r3(max(s['largest']))} and the most negative {r3(s['most_negative'])}", near(max(s['largest']), -s['most_negative'], .003) ); has('averages them and gives 0.031', near(s['power'][-1], .031))
has('give 0.909, 0.893, 0.773 and -0.469', near([r['nudged_by'][k] for k in ('0.001', '0.0001', '1e-05', '1e-06')], [.909, .893, .773, -.469])); has('0.1² = 0.908', near(r['from_three_losses']['0.1'], .908)); has('0.916 on 20000 other places and 0.843 on 4000', near([r['other_places']['20000'], r['other_places']['4000']], [.916, .843]))
C = load('out/crossing.json'); L = C['8.78']['loss']; d4 = L[-10:]; has('lie between 2.36 and 3.15', near([min(d4), max(d4)], [2.36, 3.15], 5e-3)); has('8.78\n\n4\n\n32\n\n4.315\n\nabout 2.7', sum(b > a for a, b in zip(L, L[1:])) == 32 and near([max(L), sum(d4) / 10], [4.315, 2.7], .01)); has('With step 8.7 the last one is 3.04, with 8.8 it is 2.47', near([C['8.7']['loss'][-1], C['8.8']['loss'][-1]], [3.04, 2.47], 5e-3))
l9 = C['0.9 long']['loss']; has('267 more updates at 0.9 times', len(l9) == 268 and near(267 * .9, 60 * 4, .5)); has('from 2.905 to 2.10', near(l9[-1], 2.10, 5e-3)); has('From update 118 on the loss rises now and then, by at most 0.003', next(k for k in range(1, 268) if l9[k] > l9[k - 1]) == 118 and max(b - a for a, b in zip(l9, l9[1:])) < .003); has('to 1.16, which makes the limit 1.72', near(2 / C['0.9 long']['curvature']['267'], 1.72, 5e-3), near(C['0.9 long']['curvature']['267'], 1.16, 5e-3))
has('just above it 24 did'); has('shoots up to 4.3'); has('Around 5 times the limit, a change of 0.01 in the step decides', all(max(C[k]['loss']) > 1e6 for k in ('10.97', '10.98')) and all(C[k]['loss'][-1] < 4 for k in ('5', '11')) and near(C['5']['step'], 10.98, .005)); l6 = C['6']['loss']; has('above a million after 9, where we stopped', len(C['6']['loss']) == 10 and C['6']['loss'][9] > 1e6 > C['6']['loss'][8]); has('it is above 10 after 5 updates', l6[5] > 10 > max(l6[:5]) and l6[-1] > 1e6 and min(l6[5:]) > 10); has('about as much as three gradients', 2 < C['product_over_gradient'] < 4)
# 9
e = N['eos']
for k, lim, mean, up in (('0.05', '40', '10.26', '0'), ('0.1', '20', '11.23', '0'), ('0.2', '10', '10.02', '1790'), ('0.3', '6.67', '6.70', '2411')): has(mean, near([e[k]['limit'], e[k]['late_mean']], [float(lim), float(mean)], .0051)); has(f'{up} of 6000' if up == '0' else {'1790': 'about 1800 of 6000', '2411': 'about 2400 of 6000'}[up], e[k]['rises'] == int(up))
has('after 975 updates', e['0.2']['first_at_limit'] == 975); z3 = load('inputs/eos_out.json')['runs']; ee = load('inputs/eos_early.json'); s3 = {int(t): x for t, x in ee['0.3'].items()}
has('below 6.67 from update 4, 5.6 at update 25'); has('starts above the limit, 8.6 against 6.67'); has('peaks at 8.2 and is back at 6.5 by update 250', near([s3[0]['sharp'], s3[25]['sharp'], s3[229]['sharp'], s3[250]['sharp']], [8.6, 5.6, 8.2, 6.5], .05) and s3[3]['sharp'] > 2 / .3 > s3[4]['sharp']); has('first dips, as with every step size', all(min(q['sharp'] for q in z3[k]['rec'] if q['step'] <= 600) < 6.3 < 8 < z3[k]['rec'][0]['sharp'] for k in z3))
has('At update 110 the sharpness is above 6.67 again', all((s3[t]['sharp'] > 2 / .3) == (t >= 110) for t in s3 if 4 <= t < 235)); has('less than a millionth of what it was at the start', s3[110]['along_steepest'] < 1e-6 * s3[0]['along_steepest']); push = ee.pop('first rise after a push at update 110'); has('forward to update 132', push['0.01'] == 132 and push['0'] == 224); has('up to about 0.35 more', near(max(s3[q['step']]['sharp'] - q['sharp'] for q in z3['0.3']['rec'] if q['step'] in (25, 50, 100, 150, 200, 225, 250)), .35, .02)); assert all(near(x['loss'], z3[k]['loss_each_step'][int(t)], 2e-5) for k in ee for t, x in ee[k].items() if int(t) < 1000)
has('10.02', True); has('10.06 and 6.73 on average', near([np.mean([x['sharp'] for t, x in ee[k].items() if int(t) >= 3000]) for k in ('0.2', '0.3')], [10.06, 6.73], 5e-3)); has('first 223 updates', e['0.3']['first_rise'] == 224); has('to 0.007', near(e['0.2']['loss_end'], .007))
z = load('inputs/eos_out.json')['runs']['0.2']; l = z['loss_each_step']; sh = {q['step']: q['sharp'] for q in z['rec']}; has('climbs from 0.020 to 0.050 and is back at 0.020', near([l[1476], max(l[1476:1540]), l[1536]], [.02, .05, .02], 6e-4)); has('from 10.6 to 9.7', near([ee['0.2'][k]['sharp'] for k in ('1475', '1525')], [10.6, 9.7], .05))
has('2 ÷ (1 + 100) = 0.0198')
# the printed code
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, code in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(code, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (code.strip(), out.getvalue().strip('\n')):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
print(done, 'problems', bad); sys.exit(1 if bad else 0)
