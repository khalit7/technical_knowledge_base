"""Every number of this lesson that is not in the world's numbers.json, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py     (writes out/numbers.json and out/blocks.json)"""
import contextlib, io, json, math, os, re, sys, warnings
import numpy as np
import torch
import torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
WORLD = os.path.join(HERE, '../../src/world')
num = json.load(open(os.path.join(WORLD, 'numbers.json')))
W0 = {k: v['value'] for k, v in num['by_hand'].items()}

blocks = {}
for key, f in (('p', 'puzzle.py'), ('b', 'build_it.py')):
    space = {}
    for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, f)).read())[1:], 1):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            exec(compile(c, f, 'exec'), space)
        assert not err.getvalue(), err.getvalue()           # the page says: no error and no warning
        blocks[f'{key}{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)

n = {}
W, X = np.array(W0['three.W'], float), np.array(W0['matrices.X'], float); x = X[0]
soft = lambda z: np.exp(z) / np.exp(z).sum(-1, keepdims=True)
pred, truth = torch.tensor([[1.], [2.], [3.]]), torch.tensor([1., 2., 3.])
n['mse_wrong'] = ((pred - truth) ** 2).mean().item(); n['mse_always_two'] = ((torch.full((3, 1), 2.) - truth) ** 2).mean().item()
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always'); F.mse_loss(pred, truth); n['mse_loss_warning'] = str(w[0].message)
for name, f in (('singular_error', lambda: torch.linalg.solve(torch.tensor([[1., 1.], [2., 2.]]), torch.tensor([1., 1.]))), ('product_error', lambda: torch.tensor(X) @ torch.tensor(W)),
                ('broadcast_error', lambda: torch.ones(2, 3) / torch.ones(2))):
    try:
        f()
    except RuntimeError as e:                               # torch.linalg.LinAlgError is one too
        n[name] = str(e)
n['W_star_x'] = (W * x).tolist()
n['outer'] = np.outer(W0['three.grad_z'], x).tolist()
W1, W2 = np.array([[.5, 0], [0, 1], [1, -3]]), np.array([[2., 0, 1], [0, 1, 0], [-1, 1, 0]])
assert np.allclose(W1, W0['two.W1']) and np.allclose(W2, W0['two.W2'])
two = lambda v: W2 @ np.maximum(W1 @ np.array(v, float), 0)
n['two'] = {'product': (W2 @ W1).tolist(), 'hidden': (W1 @ x).tolist(), 'no_relu': (W2 @ W1 @ x).tolist(), 'relu': two(x).tolist(), 'relu_parts': [two([1, 0]).tolist(), two([1, 1]).tolist()]}
S, T = np.array([[2., 0], [0, 1]]), np.array([[0., -1], [1, 0]])
n['orders'] = {'turn_after_stretch': (T @ S).tolist(), 'stretch_after_turn': (S @ T).tolist(), 'half_turn': (T @ T).tolist()}
P = np.array([[1/4, 1/4, 1/2], [1/2, 1/4, 1/4]])
best = np.linalg.solve(X, np.log(P)).T
mean_loss = lambda w: float(-(P * np.log(soft(X @ w.T))).sum(1).mean())
n['best'] = best.tolist(); n['best_loss'] = [mean_loss(W), mean_loss(best)]
assert np.allclose(best - best.mean(0), W0['eight.W_best']) and abs(mean_loss(W) - W0['eight.loss']) < 1e-9 and abs(mean_loss(best) - W0['eight.loss_floor']) < 1e-9
assert np.allclose(np.linalg.inv(X), W0['matrices.X_inverse']) and np.allclose(X @ W.T, W0['matrices.scores_both'])
n['batch3_no_keepdims'] = (lambda e: (e / e.sum(-1)).sum(-1).tolist())(np.exp(np.array([[2., 1, 0], [0, 1, -2], [0, 0, 0]])))
n['multiply_adds'] = {'grown_one_word': 128 * 128 + 2000 * 128, 'gpt2_768_on_1024': 1024 * 768 * 768, 'lora_two_steps': 768 * 8 * 2, 'lora_product_first': 768 * 8 * 768, 'full': 768 * 768, 'attention_einsum': 2 * 8 * 128 * 128 * 64}
Q = soft(X @ W.T); n['sat'] = {'q': Q[:, 2].tolist(), 'both': float(Q[:, 2].prod()), 'losses': (-np.log(Q[:, 2])).tolist(), 'sum': float(-np.log(Q[:, 2]).sum())}
A3, r3 = np.array([[1., 1, 1], [2, 1, -1], [1, -1, 2]]), np.array([6., 1, 5])
n['three_by_three'] = {'solution': np.linalg.solve(A3, r3).tolist(), 'det': float(np.linalg.det(A3))}
A, B = np.array([[1., 2], [3, 4]]), np.array([[5., 6], [7, 8]]); n['old'] = {'PQ': (A @ B).tolist(), 'QP': (B @ A).tolist(), 'det_A': float(np.linalg.det([[3, 0], [4, 5]]))}
import grown
_in = grown.E[grown.last_four(['the little dog', 'once upon a', 'lily was very'])].reshape(3, 128)      # W1 without its transpose: no error, nonsense
n['forgotten_transpose'] = [grown.words[i] for i in (np.maximum(_in @ grown.W1, 0) @ grown.W2.T).argmax(1)]
n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
print(json.dumps(n, indent=0)); print('\n'.join(k + ':\n' + b['out'] for k, b in blocks.items()))
