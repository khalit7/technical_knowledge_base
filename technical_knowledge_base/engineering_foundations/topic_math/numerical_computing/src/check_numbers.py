"""The Reading tab's numbers, code and figure data against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. numbers of out/numbers.json (compute.py) and the world's numbers.json, formatted, must be on the page; 2. the printed code and output are build_it.py and its real output (rerun here)."""
import html, json, math, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); N = json.load(open(H + '/out/numbers.json')); W = json.load(open(H + '/../../src/world/numbers.json'))['by_hand']; V = lambda k: W['float.' + k]['value']
built = open(H + '/../index.html').read(); raw = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', built, flags=re.S); raw = raw[raw.index('id="t-read"'):raw.index('id="t-adv"')]
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d)\b)', ' <', raw)))).replace('−', '-').replace(',', '')
bad = done = 0


def on(*ts):
    global bad, done
    for t in ts:
        done += 1
        if not re.search(r'(?<![\d.])' + re.escape(t) + r'(?!\d)', page): bad += 1; print('NOT ON PAGE', t)


f = lambda v, d=3: f'{v:.{d}f}'; near = lambda a, b, r: abs(a - b) <= r * abs(b)
assert V('loss_fp32_hex') == N['hex32'] == '401a1637' and near(V('loss_fp32'), N['stored']['fp32'], 1e-9)
on('2.40625', '2.408203125', '2.40760589', '26.09', '208.69', '1709623.3', '0.82', '0.20380298'); S = N['stored']; assert S['bf16'] == 2.40625 and S['fp16'] == 2.408203125 and f(S['fp32'], 8) == '2.40760589' and [f(N['fraction'][k], 2) for k in ('toy', 'bf16', 'fp16')] == ['0.82', '26.09', '208.69']
assert N['finfo']['fp16']['max'] == 65504 and N['store999'] == 1000 and N['gaps']['bf16']['1000.0'] == 4; on('65504', '0.00098', '0.0078')
t = N['tenths']; assert [t[k]['equal'] for k in ('fp16', 'bf16', 'fp32', 'fp64')] == [False, True, True, False]
R = re.findall(r"\['(\w+)',([\d.]+),([\d.]+),'", built)[:4]
for k, a, b in R: done += 1; bad += not (float(a) == t[k]['exact_sum_in_gaps_above_lower_neighbour'] and abs(float(b) - t[k]['three_in_gaps']) < .01)
on(f(N['big']['cat']['stable']), f(N['big']['dog']['stable']), f(N['big']['sat']['stable']), f(V('big_scores_q')[0])); assert [N['big'][w]['naive'] for w in ('cat', 'dog', 'sat')] == ['nan', 'nan', 'inf'] == [N['big'][w]['naive'] for w in ('cat', 'dog')] + ['inf'] and N['q_minus_y_sat'] == ['nan', 'nan', -1.0] and N['big_q64'] == N['big_q'] == ['nan', 'nan', 0.0] and N['big']['sat']['log_softmax'] == 'inf'
on('1.65 × 1038', '4.49 × 1038', '3.40 × 1038', '88.7', '709.8', '11.09'); assert near(N['exp']['88'], 1.65e38, .01) and near(N['exp']['true89'], 4.49e38, .01) and [round(v, 1) for v in V('largest_exp_argument')] == [11.1, 88.7, 709.8] and len(str(int(1000 * math.log10(math.e)) + 1)) == 3 and int(1000 * math.log10(math.e)) + 1 == 435
v = N['var']; assert v['one'] == -8 and v['mean_sq'] == 100003992 and v['sq_mean'] == 100004000 and f(v['two'], 5) == '0.00668' and v['sqrt'] == 'nan'; on('100003992', '100004000', '0.00668', '0.00667', '-0.1006', '0.0996')
assert N['ones_stop'] == dict(fp16=2048, bf16=256, fp32=16777216) and N['toy']['order'] == [8, 10] and N['toy']['ones'][7:] == [8] * 5; on('16777216', '2048', '256')
l = N['losses']; on('1319683.5', '34432', '5952', f(l['fp16']['mean']), f(l['bf16']['mean']), f(l['exact']['mean'], 4), str(l['fp16']['unchanged']), str(l['exact']['words'])); assert l['fp32']['total'] == 1319683.5
o = N['orders']; assert o['different'] == 19 and round(o['low']) == 1319632 and int(o['high']) == 1319686; on('1319632', '1319687'); on(*[f(N['threads'][k], 4) for k in ('1', '2', '4', 'exact')], f(N['half_mean']['fp16']))
y = N['yesno']; assert y['naive'] == 'inf' and y['bceloss'] == 100 and y['logits'] == 30 and y['other_side'] == 30 and round(y['one_from'], 2) == 16.64; on('16.64')
p = N['spread']; assert sum(isinstance(c, str) for r in p['e'] for c in r) == 2 and sum(c == 'nan' for r in p['grad'] for c in r) == 4 and all(c == 'nan' for r in p['q_next'] + p['W_after'] for c in r) and N['anomaly']['sat'] == 'DivBackward0'
g = N['grown']; assert round(g['total_inf'] / 447290, 2) == .91 and round(g['over'], 2) == .66 and round(1 / (1 - g['bf16']['same'])) == 67 and round(1 / (1 - g['fp16']['same']), -1) == 660 and round(g['max'], 1) == 30.2 and round(g['abs'], 6) == 9e-6; on('30.2', '-0.00079870', '-0.00079862')
s = N['smol']; assert round(s['lost']['0.0001']['bf16'], 3) == .838 and s['lost']['0.0001']['fp32'] == 0 and round(s['median'], 3) == .107; on('83.8%', '8.2%', '0.107', '0.00049')
assert near(N['nudge']['cube_root']['float32'], .005, .02) and near(N['nudge']['cube_root']['float64'], 6e-6, .02)
assert N['from_fp64'] == dict(torch_differs=5, numpy_differs=0, torch_is_via_fp32=True) and N['half_sum']['fp16'] == 'inf' and round(N['tol_text']['parts_abs_sum'], 1) == 7.3; on('7.3')
G = N['nudge']['grown']; best = lambda k: G[k]['exps'][min(range(len(G[k]['median'])), key=G[k]['median'].__getitem__)]; assert best('float32') in (-2, -1.75) and best('float64') == -4.75 and G['float32']['weights'] == 400 and round(G['float32']['median'][G['float32']['exps'].index(-5)], 2) == .09
assert N['std222'] == dict(forward=0, grad=['nan'] * 3, name='VarBackward0'); on('0.01002'); assert f(N['var']['torch'], 5) == '0.01002' and f(N['var']['torch0'], 5) == '0.00668'
assert round(N['bf16_scores_loss'], 3) == .693 and N['fp16_edge'][:2] == [65504, 'inf'] and N['fp16_edge'][2] > 0 == N['fp16_edge'][3] and N['toy']['edge'] == [14, 'inf']; on('0.693')
assert round(N['nudge_len'], 4) == .0014 and round(N['yes_minus30'], 13) == 1e-13 and [round(N['rtol_in_eps'][k]) for k in ('float32', 'bfloat16', 'float16')] == [11, 2, 1]; on('0.14%', '1319683.6')
assert (512 / 128, 512 / 1024, round(.0625 / 128, 5), round(.03125 / 128, 5), 67108864 / 8388608, 32768 / 1024, 4096 / 128, 2 * 8388608) == (4, .5, .00049, .00024, 8, 32, 32, 16777216) and .03125 / 256 > 1e-4 > .015625 / 256
assert N['losses']['fp16_after_32768'] == dict(reached_at=33112, losses=414178, moved=52, steps=[0, 32]) and 32768 + 52 * 32 == 34432; assert near(N['var126_slope'][2], 2, 1e-6) and (2 - 1 / 1024) * 2 ** 15 == 65504; on('33112', '414178', '52', '0.00098')
C = dict((round(k, 2), v) for k, v in json.loads(re.search(r'FLD=(.*?);\n', open(H + '/parts/20_js_fl_data.js').read())[1])['nudge']['float64']); assert all(near(C[-k], .0123 * 100.0 ** -k, .01) for k in (1, 2)) and all(near(a, b, .1) for a, b in ((1.19e-7 / .002, 6e-5), (1.19e-7 / .02, 6e-6), (1.19e-7 / .2, 6e-7), (.0123 * .002 ** 2, 5e-8), (.0123 * .02 ** 2, 5e-6), (.0123 * .2 ** 2, 5e-4)))
assert near(math.log(65504), 11.09, 1e-3) and near(math.log(3.4028e38), 88.7, 1e-3)
B_ = N['nudge']['by_slope']; assert B_['error_by_third'][0] > B_['error_by_third'][1] > B_['error_by_third'][2] and B_['median_slope'] < .05 and near((2.1 ** 3 - 1.9 ** 3) / .2, 12.01, 1e-9) and near((2.01 ** 3 - 1.99 ** 3) / .02, 12.0001, 1e-9) and round(1 / (2 * 1e-5 ** .5)) == 158; on('12.01', '12.0001', '9.261', '6.859', '0.000000125', '158')
on('0.00012', '0.000082', '0.00316'); p_ = [l for l in open(H + '/out/build_it.txt') if l.startswith('10^-3')][0]; assert 'off by 8.2e-05' in p_ and near(1.19e-7 / 1e-3, .00012, .01) and round(1e-5 ** .5, 5) == .00316
c = N['combined']; assert c['naive_e'] == ['inf', 7, 1] and c['stable'] == [1, .375, .0625] and c['total'] == 1.5 and c['loss'] == c['true_stored'] == .375 and f(c['true']) == '0.349'
real = subprocess.run([sys.executable, '-B', 'build_it.py'], cwd=H, capture_output=True, text=True).stdout; done += 1
if real != open(H + '/out/build_it.txt').read(): bad += 1; print('rerun prints something else than out/build_it.txt')
code = re.split(r'# --- \d+\n', open(H + '/build_it.py').read())[1:]; strip = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
for i, k in enumerate(code, 1): done += 1; bad += strip(re.search(rf'data-code="{i}">(.*?)</pre>', built, re.S)[1]) != k.strip()
outs = ''.join(strip(x) + '\n' for x in re.findall(r'data-out="\d+">(.*?)</pre>', built, re.S)); done += 1; bad += re.sub(r'\s+', ' ', outs) != re.sub(r'\s+', ' ', real)
print('checks', done, 'problems', bad); sys.exit(bool(bad))
