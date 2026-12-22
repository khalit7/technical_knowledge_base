"""Every number of the lesson that is not in the world's numbers.json, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py          about a minute; writes out/numbers.json, out/blocks.json, parts/20_js_gd_data.js
   ... compute.py grown                                                                               the grown model's runs, about 25 minutes; writes out/grown.json
   ... compute.py crossing                                                                            what happens above the grown model's limit, about 3 minutes; writes out/crossing.json"""
import contextlib, io, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
P = lambda f: os.path.join(HERE, f)

if sys.argv[1:] == ['crossing']:
    import time, torch
    from grown import tables, loss_on
    big = loss_on(20_000); lim = 2 / json.load(open(P('out/grown.json')))['trained']['power'][-1]; out = {'limit': lim}
    for name, eta, n in (('0.9 long', .9 * lim, 267), ('8.7', 8.7, 60), ('8.78', 8.78, 60), ('8.8', 8.8, 60), ('4.5', 4.5 * lim, 60), ('10.97', 10.97, 60), ('5', 5 * lim, 60), ('10.98', 10.98, 60), ('11', 11., 60), ('6', 6 * lim, 60)):
        w = [a.detach().clone().requires_grad_() for a in tables()]; L = []; seen = {}
        for k in range(n + 1):
            if name == '0.9 long' and k in (0, 60, 90, 267):   # the largest curvature on the way, by power iteration
                torch.manual_seed(0); u = [torch.randn_like(a) for a in w]
                for _ in range(30):
                    size = sum((a * a).sum() for a in u) ** .5; u = [a / size for a in u]; g = torch.autograd.grad(big(w), w, create_graph=True)
                    Hu = torch.autograd.grad(sum((a * b).sum() for a, b in zip(g, u)), w); seen[k] = sum((a * b).sum() for a, b in zip(u, Hu)).item(); u = Hu
            l = big(w); g = torch.autograd.grad(l, w); L.append(l.item())
            if not L[-1] < 1e6: break                      # it has run away
            w = [(a - eta * b).detach().requires_grad_() for a, b in zip(w, g)]
        out[name] = {'step': eta, 'loss': L, 'curvature': seen}; print(name, eta, len(L) - 1, L[-1], seen, flush=True)
    ws = tables(); v = [torch.ones_like(w) for w in ws]; t = [[], []]
    for _ in range(12):
        a = time.perf_counter(); torch.autograd.grad(big(ws), ws); b = time.perf_counter()
        g = torch.autograd.grad(big(ws), ws, create_graph=True); torch.autograd.grad(sum((x * y).sum() for x, y in zip(g, v)), ws); t[0].append(b - a); t[1].append(time.perf_counter() - b)
    out['gradient_length'] = sum((g * g).sum() for g in torch.autograd.grad(big(ws), ws)).item() ** .5
    out['product_over_gradient'] = float(np.median(t[1]) / np.median(t[0])); print(out['product_over_gradient']); json.dump(out, open(P('out/crossing.json'), 'w'), indent=1); sys.exit()

if sys.argv[1:] == ['grown']:
    import torch
    from scipy.sparse.linalg import LinearOperator, eigsh
    from grown import tables, loss_on
    out = {}; flat = lambda ts: torch.cat([t.reshape(-1) for t in ts])

    def cut(v, ws):
        o = []; i = 0
        for w in ws: o.append(v[i:i + w.numel()].reshape(w.shape)); i += w.numel()
        return o

    def grad(loss, ws): return torch.autograd.grad(loss(ws), ws)

    def hv(loss, ws, v):
        g = torch.autograd.grad(loss(ws), ws, create_graph=True)
        return flat(torch.autograd.grad(sum((a * b).sum() for a, b in zip(g, cut(v, ws))), ws))

    def power(loss, ws, n=25, seed=0):
        v = torch.tensor(np.random.default_rng(seed).normal(size=sum(w.numel() for w in ws))); est = []
        for _ in range(n): v = v / v.norm(); h = hv(loss, ws, v); est.append((v @ h).item()); v = h
        return est, v / v.norm()
    big = loss_on(20_000)
    for when in ('', '_start'):
        ws = tables(when); r = out['trained' if not when else 'start'] = {'loss': big(ws).item()}
        r['power'], v = power(big, ws, 25 if not when else 40)
        if not when:
            r['share_by_table'] = [(a * a).sum().item() for a in cut(v, ws)]; h = hv(big, ws, v)
            d = 1e-5; up, dn = ([(w + s * d * a).detach().requires_grad_() for w, a in zip(ws, cut(v, ws))] for s in (1, -1))
            r['nudged'] = (v @ (flat(grad(big, up)) - flat(grad(big, dn))) / (2 * d)).item(); r['residual'] = (h - v * (v @ h)).norm().item()
            line = lambda d: big([w + d * a for w, a in zip(ws, cut(v, ws))]).item()
            r['from_three_losses'] = {str(d): (line(d) + line(-d) - 2 * line(0)) / d ** 2 for d in (.03, .1, .3)}      # an independent check of v^T H v
            r['nudged_by'] = {}
            for d in (1e-3, 1e-4, 1e-5, 1e-6):              # relu corners inside the nudge spoil this one
                up, dn = ([(w + s * d * a).detach().requires_grad_() for w, a in zip(ws, cut(v, ws))] for s in (1, -1)); r['nudged_by'][str(d)] = (v @ (flat(grad(big, up)) - flat(grad(big, dn))) / (2 * d)).item()
            r['other_places'] = {str(n): power(loss_on(n, s), ws, 20)[0][-1] for n, s in ((4000, 0), (20000, 1))}
            r['batches_of_128'] = [power(loss_on(128, 100 + s), ws, 25)[0][-1] for s in range(20)]
            lim = 2 / r['power'][-1]; r['descent'] = {}
            for f in (.5, .9, 1.1, 1.5, 2, 4):
                q = [w.detach().clone().requires_grad_() for w in ws]; L = []
                for _ in range(61):
                    l = big(q); g = torch.autograd.grad(l, q); L.append(l.item()); q = [(a - f * lim * b).detach().requires_grad_() for a, b in zip(q, g)]
                r['descent'][str(f)] = L; print(f, 'rises', sum(b > a for a, b in zip(L, L[1:])), 'max', max(L), 'end', L[-1], flush=True)
        print(when, {k: v for k, v in r.items() if k != 'descent'}, flush=True); json.dump(out, open(P('out/grown.json'), 'w'), indent=1)
        op = LinearOperator((len(v),) * 2, matvec=lambda x: hv(big, ws, torch.tensor(np.asarray(x).ravel())).numpy(), dtype=float)
        r['largest'] = eigsh(op, k=2, which='LA', tol=1e-4, return_eigenvectors=False).tolist(); r['most_negative'] = float(eigsh(op, k=1, which='SA', tol=1e-3, return_eigenvectors=False)[0])
        print(r['largest'], r['most_negative'], flush=True); json.dump(out, open(P('out/grown.json'), 'w'), indent=1)
    sys.exit()

world = {k: v['value'] for k, v in json.load(open(P('../../src/world/numbers.json')))['by_hand'].items()}
blocks = {}; space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(P('build_it.py')).read())[1:], 1):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): exec(compile(c, 'build_it.py', 'exec'), space)
    assert not err.getvalue(), err.getvalue()
    blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(P('out/blocks.json'), 'w'), indent=1)
lg, hessian, W = space['loss_and_gradient'], space['hessian'], space['W']; L = lambda w: float(lg(w)[0]); G = lambda w: lg(w)[1]
floor = world['eight.loss_floor']; best = np.array(world['eight.W_best']); n = {}
assert np.allclose(L(W), world['eight.loss']) and np.allclose(G(W), world['eight.gradient'])


def run(step, k, w=W, beta=0.0):
    w = w.copy(); v = np.zeros_like(w); o = [L(w)]
    for _ in range(k): v = beta * v + G(w); w = w - step * v; o.append(L(w))
    return np.array(o), w


# ---- one update from W: what the line, the bowl and the real loss say
g = G(W); H = hessian(W); gg = float((g * g).sum()); gHg = float(g.ravel() @ H @ g.ravel()); real = lambda e: L(W - e * g)
n['one_update'] = {'slope': gg, 'gHg': gHg, 'curvature_along_g': gHg / gg, 'bowl_bottom': gg / gHg, 'rows': [[e, L(W) - e * gg, L(W) - e * gg + e * e * gHg / 2, real(e)] for e in (.1, .2, .5, 1, 1.5, 2, 3, 5)]}
fine = np.linspace(0, 6, 60001); vals = [real(e) for e in fine[::20]]; n['one_update']['real_lowest_at'] = float(fine[::20][int(np.argmin(vals))])
# ---- curvatures
for k, w in (('start', W), ('best', best)):
    c = np.linalg.eigvalsh(hessian(w)); n['curvature_' + k] = c.tolist(); assert np.allclose(np.sort(c)[2:], np.sort(world['eight.curvature_' + k]), atol=1e-8)
c = np.array(n['curvature_best']); n['limit'] = 2 / c[-1]; n['limit_start'] = 2 / n['curvature_start'][-1]; n['ratio'] = c[-1] / c[2]; n['best_step'] = 2 / (c[-1] + c[2]); n['best_factor'] = (c[-1] - c[2]) / (c[-1] + c[2])
v = np.linalg.eigh(hessian(best))[1]; n['steepest_direction'] = v[:, -1].reshape(3, 2).round(3).tolist(); n['hessian_best'] = hessian(best).round(4).tolist()
# ---- the limit, tested by running
n['limit_test'] = {}
for e in (1.0, 1.876, 2.0, 2.05, 2.06, 2.065, 2.07, 2.1, 2.5, 3, 5, 20):
    o, w = run(e, 20_001); n['limit_test'][str(e)] = {'after': {str(k): float(o[k] - floor) for k in (10, 50, 100, 1000, 20000, 20001)}, 'max_late': float(o[-2000:].max()), 'min_late': float(o[-2000:].min())}
# ---- the bounce at 2.5: opposite gradients, and the curvature between the two ends
_, a = run(2.5, 20_000); b = a - 2.5 * G(a); u = (b - a).ravel() / np.linalg.norm(b - a)
along = lambda t: float(u @ hessian(a + t * (b - a)) @ u); t = np.linspace(0, 1, 2001); f = [along(x) for x in t[::20]]
n['bounce'] = {'losses': [L(a), L(b)], 'back': float(abs(b - 2.5 * G(b) - a).max()), 'sum_of_gradients': float(abs(G(a) + G(b)).max()), 'length': float(np.linalg.norm(b - a)), 'slope_ends': [float(G(a).ravel() @ u), float(G(b).ravel() @ u)], 'curvature': [along(x) for x in (0, .25, .5, .75, 1)], 'mean_curvature': float(np.trapezoid(f, t[::20]))}
# ---- the jumps of step 2.5 growing: from 0.02 beside the bottom, along the steepest direction
n['far_above'] = {}
for e in (5, 10, 50):
    l = run(e, 5000)[0]; n['far_above'][str(e)] = [float(np.max(l)), float(np.min(l[-1000:]))]
w = best + .7 * v[:, -1].reshape(3, 2); n['jumps_from_outside'] = []
for _ in range(60): n['jumps_from_outside'].append(float(np.linalg.norm(2.5 * G(w)))); w = w - 2.5 * G(w)
w = best + .02 * v[:, -1].reshape(3, 2); n['jumps'] = []
for _ in range(60):
    m = w - 2.5 * G(w); size = float(np.linalg.norm(m - w)); d = (m - w) / size; s0, sa = float((G(w) * d).sum()), float((G(m) * d).sum()); n['jumps'].append([s0, size, (sa - s0) / size, sa]); w = m
e6 = np.kron(np.array([-1, -1, 2]) / 6 ** .5, np.array([2, 1]) / 5 ** .5); n['round_direction'] = float(e6 @ hessian(best) @ e6)
# ---- momentum on the eight examples
n['momentum_eight'] = {f'{e}, {bt}': {str(k): float(run(e, 20_001, beta=bt)[0][k] - floor) for k in (10, 20, 50, 20000, 20001)} for e, bt in ((1.876, 0), (1.876, .5), (2.5, .5), (3, .5), (3.2, .5))}


# ---- the bowl (a^2 + 10 b^2) / 2 from (10, 1)
def bowl(step, beta=0., k=400):
    w = np.array([10., 1]); vel = np.zeros(2); o = [w]
    for _ in range(k): vel = beta * vel + np.array([1., 10]) * w; w = w - step * vel; o.append(w)
    return np.array(o)


def first(o, part):                                           # after how many updates it is, and stays, that close
    far = np.flatnonzero(np.linalg.norm(o, axis=1) >= np.linalg.norm(o[0]) / part); return int(far[-1] + 1) if far[-1] + 1 < len(o) else None


assert np.allclose(bowl(.1)[:13], world['bowl.path_step_0_1']) and np.allclose(bowl(2 / 11)[:13], world['bowl.path_step_best'])
s1, s10 = 1, 10 ** .5; hb = ((2 / (s1 + s10)) ** 2, ((s10 - s1) / (s10 + s1)) ** 2)
n['bowl'] = {k: {'path': bowl(*a)[:9].round(6).tolist(), 'to_1_percent': first(bowl(*a), 100), 'to_a_thousandth': first(bowl(*a), 1000)} for k, a in
             {'0.05': (.05,), '0.1': (.1,), 'best': (2 / 11,), '0.19': (.19,), '0.2': (.2,), '0.21': (.21,), 'momentum 0.2 0.5': (.2, .5), 'momentum tuned': hb, 'momentum 0.2 0.9': (.2, .9), 'momentum 0.29 0.5': (.29, .5), 'momentum 0.31 0.5': (.31, .5)}.items()}
n['bowl']['tuned'] = hb
r100 = [2 / 101, 99 / 101]; n['bowl']['ratio_100_factor'] = r100[1]; n['bowl']['steps_1_percent_ratio_100'] = float(np.log(100) / -np.log(r100[1])); n['bowl']['steps_1_percent_ratio_10'] = float(np.log(100) / -np.log(9 / 11))
# ---- sharpness during training: the runs of inputs/eos.py
E = json.load(open(P('inputs/eos_out.json')))['runs']; n['eos'] = {}
for k, r in E.items():
    s = [(q['step'], q['sharp']) for q in r['rec']]; q = r['loss_each_step']; up = [i + 1 for i, (x, y) in enumerate(zip(q, q[1:])) if y > x]
    n['eos'][k] = {'limit': 2 / float(k), 'start': s[0][1], 'first_at_limit': next((t for t, x in s if t and x >= 2 / float(k)), None), 'late_mean': float(np.mean([x for t, x in s if t >= 3000])), 'end': s[-1][1], 'rises': len(up), 'first_rise': up[0] if up else None, 'steps': len(q), 'loss_end': q[-1], 'at': {str(t): x for t, x in s if t in (25, 125, 825, 975)}}
json.dump(n, open(P('out/numbers.json'), 'w'), indent=1)
fig = {'gap': {k: run(float(k), 40)[0].round(5).tolist() for k in ('1', '2', '2.5')}, 'long': {k: [[i, float('%.4g' % max(run(float(k), 1000)[0][i] - floor, 1e-16))] for i in sorted({int(round(10 ** (j / 12))) for j in range(37)})] for k in ('1', '2', '2.06', '2.07', '2.5')},
       'one': [[round(float(e), 3), round(real(e), 5)] for e in np.linspace(0, 4, 81)], 'bounce': [[round(float(x), 3), round(along(x), 4)] for x in np.linspace(0, 1, 41)], 'mom': {k: run(e, 40, beta=bt)[0].round(6).tolist() for k, e, bt in (('plain', 2.5, 0), ('momentum', 2.5, .5))}}
if os.path.exists(P('out/grown.json')): fig['grown'] = {k: [round(x, 4) for x in v] for k, v in json.load(open(P('out/grown.json')))['trained']['descent'].items() if k in ('0.9', '1.5', '4')}
open(P('parts/20_js_gd_data.js'), 'w').write('// written by src/compute.py; do not edit by hand. gap: the loss of the eight examples after 0, 1, 2 ... updates, by step; long: its height above the lowest loss; one: the loss after one update, by step.\nwindow.GDD=' + json.dumps(fig, separators=(',', ':')) + ';\n')
print(json.dumps(n, indent=None)[:9000]); print('\n'.join(k + ':\n' + c['out'] for k, c in blocks.items()))
