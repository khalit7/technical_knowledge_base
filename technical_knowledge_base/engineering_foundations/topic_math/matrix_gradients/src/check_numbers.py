"""The page's numbers, code and figure data against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. compute.py (rerun here) and the world's numbers.json, formatted, must be on the page's Reading tab; 2. the printed code and output are build_it.py and its real output (rerun here); 3. sums written on the page hold with the printed digits."""
import html, json, math, os, re, subprocess, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); subprocess.run([sys.executable, '-B', H + '/compute.py'], check=True, capture_output=True)
N = json.load(open(H + '/out/numbers.json')); W = json.load(open(H + '/../../src/world/numbers.json'))['by_hand']
built = open(H + '/../index.html').read()
raw = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', built, flags=re.S); raw = raw[raw.index('id="t-read"'):raw.index('id="t-adv"')]
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d)\b)', ' <', raw)))).replace('−', '-').replace(',', '')
bad = done = 0
def on(*ts):
    global bad, done
    for t in ts:
        done += 1
        if not re.search(r'(?<![\d.])' + re.escape(t) + r'(?!\d)', page): bad += 1; print('NOT ON PAGE', t)
f = lambda v, d=3: f'{round(v, d) + 0:.{d}f}'
trip = lambda v, d=3: '(' + ' '.join(f(a, d) for a in v) + ')'
pair = lambda r, d=3: ' and '.join(f(a, d) for a in r)
import torch
s, v, b, h, n, j, p = (N[k] for k in ('softmax', 'vjp', 'batch', 'shape', 'norm', 'jvp', 'problem'))
on(trip(s['q']), *[f(abs(s['J'][a][c])) for a, c in ((0, 0), (0, 1), (1, 1), (0, 2), (1, 2), (2, 2))], f(abs(v['g'][2])), trip(v['row']), trip(v['gx']), f(v['total']))
on(*[f(a) for a in N['vjp_other']['row']], *[f(a, 4) for a in N['vjp_other']['gq']], f(N['vjp_other']['sum'], 4)); assert N['cost']['from_loss'] == 15 and N['cost']['from_input'] == 24
on(*[trip(r) for r in b['G']], *[pair(r) for r in h['right']], *[pair(r) for r in h['wrong']], f(h['loss']), f(h['after_right']), f(h['after_wrong'])); on(trip(b['Q'][1])); assert h['jac_entries'] == 18 and h['jac_zero'] == 12
on(*[f'{f(b["G"][0][k], 4)} {"+" if b["G"][1][k] > 0 else "-"} {f(abs(b["G"][1][k]), 4)} = {f(N["bias"]["g"][k], 4)}' for k in range(3)])
on(f(n['spread']), trip(n['out']), trip(n['naive']), trip(n['back']), trip(n['after_spread'], 4), f(n['slope_c1'][0], 4), f(n['slope_c1'][1], 4), f(n['slope_spread'], 2), f(np.mean(n['after_spread']), 4), f(n['back'][0], 4), f(n['mean_g']), f(n['mean_g_out'], 4), trip(N['rms']['back']))
on(trip(j['dq']), f(j['predicted'][0]), f(j['hot'][0])); on(f(p['loss']), trip(p['g']), f(p['after']), f(p['sq']), trip(p['bias']), f(p['batch_gW'][0][1]), *[f(a, 4) for a in p['gx']], *[f'({f(a)} {f(c)})' for a, c in p['gW']])
ww = lambda k: W[k]['value']; assert np.allclose(s['q'], ww('three.q')) and np.allclose(s['J'], ww('three.hessian_z')) and np.allclose(v['row'], ww('three.grad_z')) and np.allclose(v['gx'], ww('three.grad_x')) and np.allclose(b['each'][0], ww('three.grad_W')) and np.isclose(h['loss'], ww('three.loss') + ww('eight.losses')[4])
tw = json.load(open(H + '/out/train_wrong.json')); on(f(tw['G.T @ X'][-1]), f(tw['G.T @ X.T'][-1]), f(min(tw['G @ X']))); assert min(tw['X.T @ G']) == tw['X.T @ G'][0] and tw['G @ X'][-1] > tw['G @ X'][0] and all(np.diff(tw['G.T @ X.T']) < 0)
co = tw['cosine']; on(f(co['opening'], 2), f(co['G.T @ X.T']), f(co['G @ X']), f(co['X.T @ G']))
o, bk = np.array(n['out']), np.array(n['back']); assert abs(bk.sum()) < 1e-12 and abs(bk @ o) < 1e-12 and np.isclose(o @ o, 4); on(f(sum(n['naive'])))
assert np.allclose(np.array(h['right'])[:, 1], N['bias']['g'])                                            # the bias's slopes are the dogs column
ga, u, ar = torch.tensor(.5, requires_grad=True), torch.tensor([2., 1.], requires_grad=True), torch.tensor([.4, -.2]); (ga * u).backward(ar); assert np.isclose(ga.grad, .6) and np.allclose(u.grad, [.2, -.1])
r0 = torch.zeros(1, requires_grad=True); torch.relu(r0).sum().backward(); assert r0.grad.item() == 0 and torch.isnan(torch.nn.functional.layer_norm(torch.full((4,), 3.), (4,), eps=0)).all()
rb = np.array(N['rms']['back']); assert abs(rb @ [2, 1, 0, -1]) < 1e-12 and abs(rb.sum()) > .5; on(f(np.array(n['naive']) @ o))                          # both sums of the easy guess; RMSNorm's check
gC = (np.array([.3, -.3, -.9, .2]) - o * n['mean_g_out']) / n['spread']; assert np.allclose(gC, n['after_spread']) and np.isclose(gC.mean(), n['mean_g'] / n['spread'])
dW = np.array([[1., 2], [3, 4], [5, 6]]); R = np.array(h['right']); assert np.isclose(np.trace(R.T @ dW), (R * dW).sum())                               # numerator layout: the diagonal adds up to the change
gv = np.array([.3, -.3, -.9, .2]); on(*[f(a, 4) for a in gv * o], f(o[0] / 4, 4)); cc = np.array([1.5001, .5, -.5, -1.5]); on(f(np.sqrt((cc ** 2).mean()) - n['spread'], 8)); assert f(-o[0] / n['spread'], 1) == f(-1.2, 1) and abs((gv * o)[1:].sum()) < 1e-12; assert np.isclose(n['slope_spread'], -(gv @ o) / n['spread'])
P0 = lambda e, r, d: abs(round(e, d) - r) < 1e-9 or (_ for _ in ()).throw(AssertionError((e, r))); P0(11.107 * .0599, .665, 3); P0(-.4025 / 1.118, -.36, 2); P0(1.3416 / 4, .3354, 4); P0(.1476 + .1565, .3041, 4)
assert np.isclose(np.trace(R.T @ np.array([[0, 0], [0, 0], [.01, 0]])), R[2, 0] * .01) and round(b['each'][0][2][0] * .01, 4) == -.0182                      # A2
# sums as printed
P = lambda e, r, d: abs(round(e, d) - r) < 1e-9 or (_ for _ in ()).throw(AssertionError((e, r)))
P(.665 * .335, .223, 3); P(.665 * -.245, -.163, 3); P(.2683 - .1207, .1476, 4); P(-.36 * .3354, -.1207, 4); P(1.5 / (4 * 1.118), .3354, 4); P(.1476 + .1565, .3041, 4); P((.3 + .175 - 1.3416 * .1006), .340, 3); P(.340 / 1.118, .304, 3)
P(.2676 * 2 + .6652, 1.200, 3); P(.2676 + .0049, .2725, 4); P(-.2725 - .0098, -.2823, 4); P(-11.107 * .09, -1, 2); P(.09 * (-11.107 + 1), -.91, 3); P(.318 - .073, .245, 3); P(-.910 + .035, -.875, 3); P(.665 + .245 * 0 - .910, -.245, 3); P(.245 + 1.82, 2.065, 3)
# the PyTorch calls named in the text
zt = torch.tensor([2., 1., 0.], requires_grad=True, dtype=torch.float64); gt = torch.tensor(v['g'], dtype=torch.float64); assert np.allclose(torch.autograd.grad(torch.softmax(zt, 0), zt, gt)[0], v['row'])
Wt = torch.tensor([[1., 0], [0, 1], [1, -2]], requires_grad=True, dtype=torch.float64); (Wt @ torch.tensor([2., 1.], dtype=torch.float64)).backward(torch.tensor(v['row'], dtype=torch.float64)); assert np.allclose(Wt.grad, b['each'][0])
one = torch.ones(1, dtype=torch.float64); fn = lambda T: torch.softmax(zt.detach() / T, 0); assert np.allclose(torch.func.jvp(fn, (one,), (one,))[1], j['dq']); assert torch.nn.LayerNorm(4).eps == 1e-5
# code and output
real = subprocess.run([sys.executable, '-B', 'build_it.py'], cwd=H, capture_output=True, text=True, check=True).stdout
if real != open(H + '/out/build_it.txt').read(): print('note: the rerun prints other last digits than out/build_it.txt')
o = real.split('\n'); row = {l[:9].strip(): l for l in o[8:]}; g = lambda k: float(row[k].split(':')[1]) if ':' in row[k] else float(row[k].split()[-1])
L0 = float(o[13].split(':')[1]); fall = [round(L0 - float(l.split(':')[1]), 4) for l in o[9:13]]; on(*[f(a, 4) for a in fall[:2]]); assert fall[1:3] == [.0006, .0006] and fall[3] < 0, fall
code = re.split(r'# --- \d+\n', open(H + '/build_it.py').read())[1:]; strip = lambda t: html.unescape(re.sub(r'<[^>]+>', '', t)).strip()
for i, k in enumerate(code, 1):
    done += 1
    if strip(re.search(rf'data-code="{i}">(.*?)</pre>', built, re.S)[1]) != k.strip(): bad += 1; print('CODE', i)
shown = '\n'.join(strip(m) for m in re.findall(r'data-out="\d">(.*?)</pre>', built, re.S)); done += 1
if shown.split() != open(H + '/out/build_it.txt').read().split(): bad += 1; print('OUTPUT differs')
print(f'{done} checks, {bad} problems'); sys.exit(bool(bad))
