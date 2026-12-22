"""Proves that the world's three implementations agree and that the files are what the scripts say. Run: python check_world.py   (CPU, about a minute)
1. by hand: NumPy (by_hand.py) = numbers.json = world.js (its own code, run by node) for every key, and = PyTorch for every key a library can compute.
2. the grown model: NumPy forward and backward = PyTorch's autograd on real held-out words, in float64; the saved losses are what the saved weights give; the weights are the ones in the logs; a repeated run gave the same weights.
3. the hand gradient against finite differences on the grown model.  4. the inventory's old numbers, typed in here by hand."""
import hashlib, json, os, subprocess, sys
os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np
import prepare, twin_torch
from build_numbers import load_model, clean
from by_hand import numbers
from model import grown_grads, grown_loss
import torch
torch.set_num_threads(4)
HERE, DATA = prepare.HERE, prepare.DATA
bad = n = 0


def same(name, a, b, tol=1e-11):
    """Largest difference allowed: tol, or tol times the size for numbers above 1."""
    global bad, n
    if isinstance(a, str) or isinstance(b, str):
        n += 1; ok = a == b; worst = 0
    else:
        a, b = np.asarray(a, float), np.asarray(b, float); n += a.size
        ok = a.shape == b.shape; worst = float(np.max(np.abs(a - b) / np.maximum(1, np.abs(b)))) if ok and a.size else 0; ok = ok and worst <= tol
    if not ok:
        bad += 1; print('MISMATCH', name, a, b)
    return worst


J = json.load(open(os.path.join(HERE, 'numbers.json')))
H = {k: v for k, (v, _) in numbers().items()}
js = json.loads(subprocess.run(['node', '-e', "require('./world.js');process.stdout.write(JSON.stringify(MW.numbers()))"], cwd=HERE, capture_output=True, text=True, check=True).stdout)
assert set(H) == set(J['by_hand']) == set(js), (set(H) ^ set(js), set(H) ^ set(J['by_hand']))
w1 = max(same('numbers.json ' + k, J['by_hand'][k]['value'], H[k]) for k in H); c1 = n
w2 = max(same('world.js ' + k, js[k], H[k]) for k in H); c2 = n - c1
T = twin_torch.numbers(); w3 = max(same('PyTorch ' + k, T[k], H[k]) for k in T); c3 = n - c1 - c2
print(f'by hand: {len(H)} keys. NumPy = numbers.json on {c1} numbers (worst {w1:.1e}); = world.js on {c2} (worst {w2:.1e}); = PyTorch on {c3} in {len(T)} keys (worst {w3:.1e})')

OLD = {'three.loss': 2.408, 'three.loss_bits': 3.473, 'three.grad_z': [.665, .245, -.910], 'three.grad_x': [-.245, 2.065], 'three.step_0_1.loss': 1.773, 'three.step_0_3.loss': .778, 'three.step_1.loss': .011, 'three.curvature_max': 1.855,
       'two.grad_h': [2.240, -.665, .665], 'two.step_0_1.loss': .728, 'truth.entropy_q': .832, 'truth.entropy_q_bits': 1.201, 'svd.singular_values': [2.449, 1], 'small_gaussian.log_evidence': -1.9305, 'small_gaussian.elbo': -3.1689, 'small_gaussian.gap': 1.2384}
for k, v in OLD.items():
    same('old page ' + k, H[k], v, 6e-4)
print(f'old pages: {len(OLD)} keys agree to the printed digits')

C, Y, S = prepare.load()['held']; pick = np.random.default_rng(5).choice(len(Y), 512, replace=False)
for name in ('grown_seed0', 'rival_seed0'):
    P = load_model(name); P = {k: P[k] for k in ('E', 'W1', 'W2')}
    a = same(name + ' losses', grown_loss(P, C[pick], Y[pick]), twin_torch.grown_loss(P, C[pick], Y[pick]))
    g, t = grown_grads(P, C[pick], Y[pick]), twin_torch.grown_grads(P, C[pick], Y[pick]); b = max(same(f'{name} gradient {k}', g[k], t[k]) for k in g)
    s = same(name + ' saved losses', np.load(os.path.join(DATA, f'data/losses_{name}.npy'))[pick], grown_loss(P, C[pick], Y[pick]), 2e-5)      # trained and scored in float32
    print(f'{name}: 512 held-out words, NumPy = PyTorch: losses (worst {a:.1e}), {sum(v.size for v in g.values()):,} gradient entries (worst {b:.1e}); saved float32 losses within {s:.1e}')
    if name == 'grown_seed0':
        f = lambda: grown_loss(P, C[pick], Y[pick]).mean(); r = np.random.default_rng(6); w = 0
        for k in ('E', 'W1', 'W2'):
            for i in np.argsort(-np.abs(g[k]).ravel())[r.integers(0, 2000, 4)]:
                p = P[k].ravel(); o = p[i]; p[i] = o + 1e-5; u = f(); p[i] = o - 1e-5; d = f(); p[i] = o; w = max(w, same(f'nudge {k} {i}', (u - d) / 2e-5, g[k].ravel()[i], 1e-7))
        print(f'nudging 12 weights of the grown model by 0.00001: finite differences match the gradient (worst {w:.1e})')
        P2, Q2 = {k: v.copy() for k, v in P.items()}, {k: v.copy() for k, v in P.items()}
        for i in range(5):
            c, y = C[pick[i * 100:i * 100 + 100]], Y[pick[i * 100:i * 100 + 100]]; g1, g2 = grown_grads(P2, c, y), twin_torch.grown_grads(Q2, c, y)
            P2 = {k: P2[k] - .5 * g1[k] for k in P2}; Q2 = {k: Q2[k] - .5 * g2[k] for k in Q2}
        print(f'five updates in both: weights agree (worst {max(same("five updates " + k, P2[k], Q2[k]) for k in P2):.1e})')
for m in ('grown', 'rival'):
    for s in range(5):
        k = f'{m}_seed{s}'; z = np.load(os.path.join(DATA, f'ckpt/{k}.npz')); h = hashlib.sha256(b''.join(z[t].tobytes() for t in ('E', 'W1', 'W2'))).hexdigest(); log = json.load(open(os.path.join(HERE, f'runs/{k}.json')))
        same('weights ' + k, h, log['weights_sha256']); same('held-out ' + k, J['grown'][{'grown': 'grown', 'rival': 'grown_rival'}[m] + '.held_out_loss']['value'][s], log['held_out_loss'], 1e-6)
again = json.load(open(os.path.join(HERE, 'runs/grown_seed0_again.json'))); same('repeat run', again['weights_sha256'], json.load(open(os.path.join(HERE, 'runs/grown_seed0.json')))['weights_sha256'])
print('ten checkpoints match their logs; training seed 0 twice gave the same weights, bit for bit' if not bad else '')
print(('FAIL' if bad else 'OK') + f': {n:,} numbers compared, {bad} mismatches'); sys.exit(bool(bad))
