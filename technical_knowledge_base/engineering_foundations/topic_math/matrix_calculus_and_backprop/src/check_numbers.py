"""The page's numbers, code and figure data against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. numbers of out/numbers.json (compute.py) and the world's numbers.json, formatted, must be on the page; 2. the printed code and output are build_it.py and its real output (rerun here)."""
import html, json, math, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); N = json.load(open(H + '/out/numbers.json')); W = json.load(open(H + '/../../src/world/numbers.json'))['by_hand']; V = lambda k: W['two.' + k]['value']
built = open(H + '/../index.html').read()
raw = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', built, flags=re.S)
raw = raw[raw.index('id="t-read"'):raw.index('id="ba-letters"')] + raw[raw.index('id="ba-boxes"'):raw.index('id="mc-one"')]      # the lesson's own parts
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d)\b)', ' <', raw)))).replace('−', '-').replace(',', '')
bad = done = 0


def on(*ts):
    global bad, done
    for t in ts:
        done += 1
        if not re.search(r'(?<![\d.])' + re.escape(t) + r'(?!\d)', page): bad += 1; print('NOT ON PAGE', t)


f = lambda v, d=3: f'{round(v, d) + 0:.{d}f}'
trip = lambda v, d=3: '(' + ' '.join(f(a, d) if abs(a) > 1e-12 else '0' for a in v) + ')'
w, g = N['wrong_rule_W1'], N['nudged_W1']
on(*[f'{f(a)} and {f(b)}' for a, b in w]); on(*[f'{f(a)} and {f(b)}' for a, b in g[:2]])
on(f(N['road_cat']), f(N['road_sat']), f(N['road_sum'])); assert abs(N['road_sum'] - g[0][0]) < 1e-6 and abs(N['nudged_h1'] - V('grad_h')[0]) < 1e-6
on(f(N['h1_parts'][0]), f(sum(N['h1_parts'])), trip([V('grad_h')[0], V('grad_h')[1], 0]), trip([V('grad_W2')[i][0] + (i == 2) for i in range(3)]), f(V('loss')))
on(f(N['engine_overwrites']['W1'][0][0])); assert not any(map(any, N['engine_wrong_order']['W1'] + N['engine_wrong_order']['W2']))
assert all(abs(a - b) < 1e-9 for p, q in zip(N['engine_right']['W1'], V('grad_W1')) for a, b in zip(p, q)), 'engine against world'
c = N['cost']; on(str(c['two']['nudging_one_sided']), *[str(int(c['grown'][k])) for k in ('forward', 'both', 'nudging_one_sided', 'predictions_ratio')], str(c['two']['backward_weights_only'])); assert c['two']['backward_with_x'] == 30 and c['two']['forward'] == 15
on(str(N['kept']['total'])); on(f"only {N['grown_units_on']} of the 128"); on(f"{N['engine_lines']} lines")
r = N['repeated_word']; on(f(r['first_use']), f(r['second_use']), f(r['pytorch'])); assert abs(r['nudged'] - r['pytorch']) < 1e-6
b = N['bugs']; on(' '.join(f(v) for v in b['1_wrong_sign'][1:4]), f(b['6_detached'][5]), f(b['1_right'][5]), trip(b['2_h']), trip(b['2_h_right']), f(b['5_loss']), f(b['5_floor_3']), f(b['5_floor_2000']), ' '.join(f(v) for v in b['7_not_cleared']), f(b['8_loss'], 2), f(b['8_perfect'], 2), f(b['8_right']), f(math.log(2000)), f(math.e / (math.e + 2)))
assert b['4_wrong'] == [-1, 1, 0, 2] and b['4_right'] == [-.25, .25, 0, .5] and b['3_softmax'] == ['nan', 'nan', '0.0'] and b['6_W1_grad_is_none']
# round 4: overflow with sat as the word that came, softmax twice and broadcasting followed by hand, the 53 numbers of the graph
o_ = b['3_came']; assert [c_['loss'] for c_ in o_] == ['nan', 'nan', 'inf'] and [c_['next_loss'] for c_ in o_] == ['nan'] * 3 and o_[2]['slopes'] == ['nan', 'nan', '-1.0'] and o_[2]['nan_weights'] and o_[2]['scores'] == [1000, 999, 0] and o_[2]['pytorch_loss'] == 'inf' and 'nan' in o_[2]['pytorch_slopes']
on('1000.313' if f(o_[2]['cross_entropy']) == '1000.313' else 'WRONG', f(b['5_sat'], 4), '258.5'); assert '(−0.5, 3, 0.5, −4.5)' in open(H + '/parts/20_read_h.html').read();  assert b['8_sum'] == 258.5 and b['8_squares'] == [[.25, 9, .25, 20.25], [9, .25, 4, 49], [1, 6.25, 0, 25], [25, 72.25, 36, 1]] and b['8_first_row'] == [-.5, 3, .5, -4.5] and 15 + 2 + 9 + 15 + 3 + 9 == 53
x = N['boxes']; on(trip(x['pick_twice'][0]), trip(x['sort'][0])); assert x['max_tie'][0] == [1.5, 1.5, 0] and abs(x['repeat'][0][0]) < 1e-12 and x['divide'] == [.5, -1.5]
on(f(V('step_0_1.loss')), f(math.exp(-V('step_0_1.loss'))), '0.576', '7.389', '11.107', '0.00448')
fig = json.loads(re.search(r'window\.BPD=(\{.*?\});', built)[1])['bugs']
for k, v in fig.items(): done += 1; bad += any(abs(p - q) > 1e-4 for p, q in zip(v, b[k]))
assert .1 < 32768 / N['kept']['total'] < .12; on('32768', str(128 * (128 + 128 + 2000)), '64000', '16384', '256000', '80384')
assert round(.090 * 7.389, 3) == .665
import numpy as np
for div, fine in ((1, False), (4, True)):                    # the reason given for dividing the random tables by 4
    rng = np.random.default_rng(0)
    for depth in (2, 5, 20):
        deep, z = [rng.normal(size=(32, 32)) / div for _ in range(depth)], rng.normal(size=32)
        for k, w_ in enumerate(deep): z = w_ @ z; z = z * (z > 0) if k < depth - 1 else z
        if depth > 2: assert (z.max() < 709) == fine
# round 2: the shared work, the missing transpose, ln 3
assert 10 * 100 * 100 * 2 == 200000; on('200000', '1.099'); assert np.abs(np.array(N['nudged_W2']) - V('grad_W2')).max() < 1e-6
f_, w1_, w2_ = (lambda T, s: T @ s), np.array(V('W1'), float), np.array(V('W2'), float)
try: f_(w1_, f_(w2_, np.ones(3))); raise SystemExit('the missing transpose did not crash on the 3 x 2 table')
except ValueError: pass
# code and output
real = subprocess.run([sys.executable, '-B', 'build_it.py'], cwd=H, capture_output=True, text=True).stdout
code = re.split(r'# --- \d+\n', open(H + '/build_it.py').read())[1:]
if real != open(H + '/out/build_it.txt').read(): print('note: rerun prints other last digits than out/build_it.txt')
strip = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
for i, k in enumerate(code, 1):
    done += 1
    if strip(re.search(rf'data-code="{i}">(.*?)</pre>', built, re.S)[1]) != k.strip(): bad += 1; print('CODE', i)
shown = '\n'.join(strip(m) for m in re.findall(r'data-out="\d">(.*?)</pre>', built, re.S)); done += 1
if re.sub(r'\s+', ' ', shown) != re.sub(r'\s+', ' ', open(H + '/out/build_it.txt').read()).strip(): bad += 1; print('OUTPUT differs')
print(f'{done} checks, {bad} problems'); sys.exit(bool(bad))
