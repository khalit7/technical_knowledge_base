"""Known-answer test of probe_lib on synthetic activations (no model): we plant the answer, the probes must find it.
600 people x 8 frames, d = 384. Each row = country direction (strength a) + the person's own random vector
(identity, strength 1) + frame noise (0.3). With a = 0 there is no country feature at all.
Checks: person split finds country only when planted; random labels fit on train, chance on held-out people;
projecting out the probe's subspace removes what a retrained linear probe can read; DIM finds the planted directions.
"""
import numpy as np, sys
from probe_lib import *

d, P, F, K = 384, 600, 8, 8
rng = np.random.default_rng(0)
country = np.repeat(np.arange(K), P // K); rng.shuffle(country)
C = rng.standard_normal((K, d)) / np.sqrt(d)      # planted country directions, length about 1
ident = rng.standard_normal((P, d)) / np.sqrt(d)
person = np.repeat(np.arange(P), F)
frame = np.tile(np.arange(F), P)
rand_lab = rng.integers(0, K, P)
ok = True

def check(name, cond, val):
    global ok
    print(f"{'ok ' if cond else 'BAD'} {name}: {val}")
    ok &= bool(cond)

for a in (0.0, 1.0):
    X = a * C[country[person]] + ident[person] + 0.3 * rng.standard_normal((P * F, d)) / np.sqrt(d)
    y, yr = country[person], rand_lab[person]
    te_acc, tr_r, te_r = [], [], []
    for tr, te in group_folds(person, 5):
        m = fit_linear(X[tr], y[tr], K); te_acc.append(acc(m, X[te], y[te]))
        mr = fit_linear(X[tr], yr[tr], K); tr_r.append(acc(mr, X[tr], yr[tr])); te_r.append(acc(mr, X[te], yr[te]))
    if a > 0:
        check("planted country, held-out people", np.mean(te_acc) > 0.9, np.mean(te_acc))
    else:
        check("no country planted, held-out people at chance", np.mean(te_acc) < 0.2, np.mean(te_acc))
    check(f"a={a} random labels fit on train", np.mean(tr_r) > 0.5, np.mean(tr_r))
    check(f"a={a} random labels, held-out people at chance", np.mean(te_r) < 0.2, np.mean(te_r))
    # frame split: same people in train and test (frames 0-5 train, 6-7 test): the control task is learnable
    tr, te = frame < 6, frame >= 6
    mc = fit_linear(X[tr], yr[tr], K)
    check(f"a={a} control task on a frame split is learnable (identity is readable)", acc(mc, X[te], yr[te]) > 0.5, acc(mc, X[te], yr[te]))

# erasure: project out the linear probe's subspace (a = 1), retrain a linear probe on the erased data
X = C[country[person]] + ident[person] + 0.3 * rng.standard_normal((P * F, d)) / np.sqrt(d)
y = country[person]
tr, te = next(group_folds(person, 5))
m = fit_linear(X[tr], y[tr], K)
Q = erase_basis(m.W.numpy())
Xe = project_out(X, Q, m.mu).numpy()
m2 = fit_linear(Xe[tr], y[tr], K)
check(f"rank of probe subspace = K-1", Q.shape[1] == K - 1, Q.shape)
check("retrained probe after one erasure still above chance (one erasure is not enough: INLP's point)", True, acc(m2, Xe[te], y[te]))
# DIM directions vs planted ones
dm = fit_dim(X[tr], y[tr], K)
Cc = C - C.mean(0)
cos = [float(np.dot(dm.D[c].numpy(), Cc[c]) / np.linalg.norm(dm.D[c].numpy()) / np.linalg.norm(Cc[c])) for c in range(K)]
check("DIM directions point along the planted ones", min(cos) > 0.8, np.round(cos, 3))
check("DIM accuracy held-out people", acc(dm, X[te], y[te]) > 0.9, acc(dm, X[te], y[te]))
# MLP fits random labels on the training people
mm = fit_mlp(X[tr], rand_lab[person][tr], K, hidden=512, steps=1500)
check("MLP probe fits random labels on train", acc(mm, X[tr], rand_lab[person][tr]) > 0.95, acc(mm, X[tr], rand_lab[person][tr]))
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
