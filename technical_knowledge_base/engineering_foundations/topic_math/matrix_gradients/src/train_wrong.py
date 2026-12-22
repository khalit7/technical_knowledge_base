"""What a wrong product does over 100 learning steps: only the grown model's first table is trained, on the 128 texts of build_it.py's last blocks,
with a step of 0.1, once per candidate. Run inside src/ (CPU): CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B train_wrong.py   writes out/train_wrong.json"""
import contextlib, io, json, re
g = {}
with contextlib.redirect_stdout(io.StringIO()):
    for block in re.split(r'# --- \d+\n', open('build_it.py').read())[1:]: exec(block, g)
X, W2, came, loss = g['X'], g['W2'], g['came'], g['loss']
rules = {'G.T @ X': lambda G: G.T @ X, 'G.T @ X.T': lambda G: G.T @ X.T, 'G @ X': lambda G: G @ X, 'X.T @ G': lambda G: X.T @ G}
out = {}
import numpy as np
cos = lambda a, b: float((a * b).sum() / np.linalg.norm(a) / np.linalg.norm(b))
b = json.load(open('out/numbers.json'))['batch']; G2 = np.array(b['G']); X2 = np.array([[2., 1], [0, 1]])
out['cosine'] = {'opening': cos(G2.T @ X2, G2.T @ X2.T)} | {k: cos(g['G'].T @ X, r(g['G'])) for k, r in rules.items()}; print(out['cosine'])   # wrong slopes against the right ones
for name, rule in rules.items():
    W1 = g['W1'].copy(); trace = [float(loss(W1))]
    for _ in range(100):
        S = X @ W1.T; A = S * (S > 0); Q = g['softmax'](A @ W2.T)
        G, _, _ = g['table_back'](g['loss_back'](Q, came), A, W2)
        W1 -= .1 * rule(g['relu_back'](G, S)); trace.append(float(loss(W1)))
    out[name] = [round(v, 6) for v in trace]; print(name, trace[0], min(trace), trace.index(min(trace)), trace[-1])
json.dump(out, open('out/train_wrong.json', 'w'))
