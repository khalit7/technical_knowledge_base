"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every arithmetic line of the prose is redone from the numbers printed in it, at the printed precision, and must be on the page;
2. every number from numbers.json or out/numbers.json is formatted and must be on the page;
3. the printed code and output are build_it.py and its real output (rerun here)."""
import html, json, math, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
raw = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div)\b)', ' <', raw)))).replace('−', '-').replace(',', '')
W = {k: v['value'] for k, v in json.load(open(os.path.join(H, '../../src/world/numbers.json')))['by_hand'].items()}
G = {k: v['value'] for k, v in json.load(open(os.path.join(H, '../../src/world/numbers.json')))['grown'].items()}
N = json.load(open(os.path.join(H, 'out/numbers.json')))
bad = done = 0


def on_page(v, d):
    global bad, done
    done += 1; s = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(s) + r'(?!\d)', page):
        bad += 1; print('NOT ON PAGE', s)


# (value recomputed from the printed inputs, printed result, decimals)
ln, e = math.log, math.exp
for v, printed, d in [
        (.5 + .1 + .8, 1.4, 1), (.5 * .1 * .8, .04, 2), (1 + .2 + 1.6, 2.8, 1), (2 / 3, .667, 3), (1.25 ** 4, 2.441, 3), (1.5 * 1.5, 2.25, 2),
        ((1 + 1 / 12) ** 12, 2.613, 3), (1.01 ** 100, 2.705, 3), (1.001 ** 1000, 2.717, 3), (e(.01), 1.01005, 5), (e(-1), .368, 3), (ln(7.389), 2, 0), (.693 + 1.099, 1.792, 3),
        (1.792 - .693, 1.099, 3), (2 * 1.099, 2.198, 3), (ln(9), 2.197, 3), (ln(.99), -.010, 3), (ln(.9), -.105, 3), (ln(.5), -.693, 3), (ln(.1), -2.303, 3), (ln(.01), -4.605, 3),
        (ln(.001), -6.908, 3), (2.4076 / .69315, 3.473, 3), (ln(5), 1.609, 3), (.693 + 2.303, 2.996, 3), (.693 - 2.303, -1.610, 3), (ln(.2), -1.609, 3), (7.389 + 2.718 + 1, 11.107, 3),
        (7.389 / 11.107, .665, 3), (2.718 / 11.107, .245, 3), (1 / 11.107, .090, 3), (1096.633 / 1648.475, .665, 3),
        (7.389 + 2.718 + .135, 10.242, 3), (7.389 / 10.242, .721, 3), (2.718 / 3.718, .731, 3), (.665 / (.665 + .245), .731, 3), (1 / 1.368, .731, 3), (ln(.731 / .269), 1.000, 3),
        (.881 + .731 + .5, 2.112, 3), (.693 + 2.303 + .223, 3.219, 3), (-ln(.04), 3.219, 3), (-ln(.8), .223, 3), (762.26 / 217, 3.513, 3), (.695 * .802, .557, 3), (762.26 / 2.3026, 331.04, 2),
        (ln(11.107), 2.408, 3), (2.408 - 2, .408, 3), (2.408 - 1, 1.408, 3), (1 - .001, .999, 3), (ln(2000), 7.601, 3), (e(2.950), 19.1, 1), (88000 ** .076, 2.376, 3), (8800 ** .076, 1.994, 3),
        (10 ** -.076, .839, 3), (2.718 + 1.649 + 1, 5.367, 3), (2.718 / 5.367, .506, 3), (1.649 / 5.367, .307, 3), (1 / 5.367, .186, 3), (2 / .693, 2.89, 2), (e(2), 7.39, 2), (e(-3.513), .030, 3),
        (e(3.513), 33.5, 1), (1 / .693, 1.443, 3), (ln(1000), 6.9, 1), (.576 + .140, .716, 3),
        (math.sqrt(2), 1.414, 3), (2 ** .01, 1.00696, 5), (ln(8), 2.079, 3), (2.079 / .693, 3.0, 0), (7.389 + 2.718, 10.107, 3), (ln(1 / 10.107), -2.313, 3), (e(2 - 1), 2.718, 3), (32 / 8, 4, 0), (-ln(.0000000443), 16.93, 2), (e(2.950), 19, 0), (ln(4), 1.386, 3), (7.389 + 2.718 + 2.718, 12.825, 3), (ln(12.825), 2.551, 3), (ln(e(2) + 2 * e(1)) - 1, 1.551, 3), (2 * -.5 * ln(2) * -1, .693, 3), (8.8e13 / 1e9, 88000, 0), (4 ** -.5, .5, 1)]:
    if abs(round(v, d) - printed) > 1e-9:
        bad += 1; print('ARITHMETIC', v, 'printed', printed)
    on_page(printed, d)
S, w = N['story'], N['worst_word']
for v, d in [*((x, 3) for x in W['three.q']), *((x, 3) for x in W['three.loss_if_word']), *((x, 3) for x in W['three.temperature_two.q']), *((x, 3) for x in W['three.exp_z'][:2]), (W['three.loss_bits'], 3),
             (S['sum'], 2), (S['mean'], 3), (S['first'][0][1], 3), (S['first'][0][2], 2), (S['first'][9][3], 3), (S['first'][9][4], 2), (S['first'][1][3], 3), (S['at']['50'][1], 2), (S['before_zero'][1], 2), (S['before_zero'][2], 2),
             (w['loss'], 2), (w['top'][0][1], 3), (w['share'], 10), (G['grown.held_out_loss'][0], 3), (G['grown.perplexity'], 1), *((x, 3) for x in N['shifted']['exp']), *((x, 3) for x in N['attention']['weights']), *((x, 3) for x in N['attention']['output']),
             *((N['sigmoid'][k], 3) for k in ('-2', '1', '2')), (N['curve'][0][1], 2), (N['curve'][-1][1], 2), (dict(N['curve'])[1289], 2), (dict(N['curve'])[11395], 2)]:
    on_page(v, d)
assert (S['words'], S['zero_at_word'], S['zero_word'], len(N['curve']), N['all_stories']['zero_in_64_bits'], N['all_stories']['zero_in_32_bits'], S['at']['50'][0]) == (217, 213, 'never', 38, 393, 2199, 1.43e-61)
assert 4.5 < w['loss'] / S['mean'] < 5.5 and .001 / w['share'] > 20000 and S['log10'] < -331 and w['word'] == 'moral' and w['top'][0][0] == 'lesson'
R = json.load(open(os.path.join(H, '../../src/world/runs/grown_seed0.json')))
on_page(R['held_out_at_start'], 3)
steps = [c['step_size'] for c in R['curve']]; assert steps[0] == 1.0 and abs(steps[-1] - .1) < 1e-4 and G['grown.parameters'] == 336384 and R['steps'] == 187824   # the step size ends ten times smaller
c = dict(N['curve']); half = R['steps'] // 2; assert '%.2f %.2f' % (c[29000], c[73804]) == '3.21 3.17' and half == 93912 and f'{half}' in page and all(q['step_size'] == 1 for q in R['curve'] if q['step'] <= half) and all(q['step_size'] < 1 for q in R['curve'] if q['step'] > half)
assert len(N['curve']) == len(R['curve']) and '336384 weights' in page and '187824 updates' in page
code = re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:]
out = subprocess.run([sys.executable, '-B', os.path.join(H, 'build_it.py')], capture_output=True, text=True, check=True).stdout
assert out == open(os.path.join(H, 'out/build_it.txt')).read(), 'the saved output is not the real one'
txt = html.unescape(re.sub(r'<[^>]+>', '', raw))
for c in code:
    assert c.strip() in re.sub(r'\r', '', txt), 'code differs from the page'
print(f'{done} numbers checked, problems {bad}; code and output match'); sys.exit(1 if bad else 0)
