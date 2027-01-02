"""noise_probe.py: what "reading nothing" scores in section 3's setup (cold reads v3, item 4). The linear probe on pure noise
(180 x 384 Gaussian, 10 draws) with the real labels and the same 5 folds by person, and the rule "answer the training
folds' commonest country" on the held-out fold. CPU. Usage: python noise_probe.py <out.json>"""
import json, sys
import numpy as np
import acts as A
from probe_lib import fit_linear, group_folds
from probes import K
c, t, rung, hop = A.labels(); kn = np.where((~hop) & (rung >= 100))[0]; y = c[kn]
folds = list(group_folds(np.arange(len(kn)), 5)); r = []
for seed in range(10):
    X = np.random.default_rng(seed).standard_normal((len(kn), 384)).astype(np.float32)
    r.append(float(np.mean([(fit_linear(X[tr], y[tr], K).predict(X[te]) == y[te]).mean() for tr, te in folds])))
maj = float(np.mean([(np.bincount(y[tr], minlength=K).argmax() == y[te]).mean() for tr, te in folds]))
json.dump(dict(noise=r, train_majority=maj), open(sys.argv[1], "w")); print(r, maj)
