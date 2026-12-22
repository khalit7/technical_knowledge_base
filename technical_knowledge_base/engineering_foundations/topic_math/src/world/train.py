"""Trains one grown model with plain gradient descent on small batches (PyTorch, CPU, 8 threads, fixed seed).

    train.py <name> --hidden 128 --seed 0          e.g. grown_seed0, rival_seed0
Writes ckpt/<name>.npz (E, W1, W2 after training, and the starting weights), data/losses_<name>.npy (one held-out loss per word)
under ~/kb_data/math/world, and the log runs/<name>.json. No optimiser object: the update is the one line of lesson 0."""
import argparse, hashlib, json, os, time
import numpy as np, torch
import prepare
ap = argparse.ArgumentParser()
ap.add_argument('name'); ap.add_argument('--hidden', type=int, default=128); ap.add_argument('--seed', type=int, default=0)
ap.add_argument('--dim', type=int, default=32); ap.add_argument('--passes', type=float, default=6); ap.add_argument('--batch', type=int, default=128)
ap.add_argument('--step', type=float, default=1.0); ap.add_argument('--e0', type=float, default=0.02, help='spread of the starting word vectors: small, so that what is there at the end was learned'); ap.add_argument('--no-save', action='store_true')
a = ap.parse_args()
HERE, DATA, V, K = prepare.HERE, prepare.DATA, prepare.V, prepare.CONTEXT
torch.set_num_threads(8); torch.use_deterministic_algorithms(True)

d = prepare.load()
C, Y = (torch.from_numpy(np.ascontiguousarray(t)).long() for t in d['train'][:2])
Ch, Yh = (torch.from_numpy(np.ascontiguousarray(t)).long() for t in d['held'][:2])
r = np.random.default_rng(1000 + a.seed)                   # starting weights and the order of the examples both come from the seed
init = {'E': r.normal(0, a.e0, (V, a.dim)), 'W1': r.normal(0, np.sqrt(2 / (K * a.dim)), (a.hidden, K * a.dim)), 'W2': r.normal(0, 0.01, (V, a.hidden))}
P = {k: torch.tensor(v, dtype=torch.float32, requires_grad=True) for k, v in init.items()}
start = {k: v.detach().numpy().copy() for k, v in P.items()}


def scores(c):
    return torch.relu(P['E'][c].reshape(len(c), -1) @ P['W1'].T) @ P['W2'].T


@torch.no_grad()
def held(n=None):
    out = [torch.nn.functional.cross_entropy(scores(Ch[i:i + 8192]).double(), Yh[i:i + 8192], reduction='none') for i in range(0, n or len(Yh), 8192)]
    return torch.cat(out).numpy()


steps = int(a.passes * len(Y) / a.batch)
order = np.concatenate([r.permutation(len(Y)) for _ in range(int(np.ceil(a.passes)))])
log = {'name': a.name, 'args': {k: v for k, v in vars(a).items() if k not in ('name', 'no_save')}, 'parameters': int(sum(v.size for v in start.values())), 'steps': steps, 'curve': []}
t0, run, nrun = time.time(), 0.0, 0
# the curve's held-out points use the first 65,536 held-out words; the final number uses all of them
evals = set(np.unique(np.round(np.geomspace(1, steps, 40)).astype(int)).tolist())
log['held_out_at_start'] = float(held().mean())
for s in range(1, steps + 1):
    b = torch.from_numpy(order[(s - 1) * a.batch:s * a.batch])
    loss = torch.nn.functional.cross_entropy(scores(C[b]), Y[b])
    g = torch.autograd.grad(loss, list(P.values()))
    lr = a.step * (1 if s < steps / 2 else 0.1 ** ((s - steps / 2) / (steps / 2)))     # constant for half the run, then shrinks tenfold
    with torch.no_grad():
        for p, gp in zip(P.values(), g):
            p -= lr * gp
    run += float(loss.detach()); nrun += 1
    if s in evals:
        log['curve'].append({'step': s, 'train': round(run / nrun, 4), 'held_out': round(float(held(8 * 8192).mean()), 4), 'step_size': round(lr, 5)}); run, nrun = 0.0, 0
        print(s, log['curve'][-1], round(time.time() - t0, 1), flush=True)
L = held()
end = {k: v.detach().numpy() for k, v in P.items()}
log.update({'held_out_loss': float(L.mean()), 'seconds_rough': round(time.time() - t0), 'weights_sha256': hashlib.sha256(b''.join(end[k].tobytes() for k in ('E', 'W1', 'W2'))).hexdigest(),
            'torch': torch.__version__, 'threads': 8})
print({k: v for k, v in log.items() if k != 'curve'})
if not a.no_save:
    os.makedirs(os.path.join(DATA, 'ckpt'), exist_ok=True)
    np.savez(os.path.join(DATA, f'ckpt/{a.name}.npz'), **end, **{k + '_start': v for k, v in start.items()})
    np.save(os.path.join(DATA, f'data/losses_{a.name}.npy'), L.astype(np.float32))
    json.dump(log, open(os.path.join(HERE, f'runs/{a.name}.json'), 'w'), indent=1)
