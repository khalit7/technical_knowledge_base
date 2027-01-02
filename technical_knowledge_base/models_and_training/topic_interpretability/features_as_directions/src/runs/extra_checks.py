"""extra_checks.py: numbers asked for by the expert review (2027-01-02), per seed, from saved activations (CPU):
- name_frame2: probe at the name, the "Q: Which country does" frame alone, the 180 people, 5 folds by person, after block 6;
- name_frame0: the bare name at the start of a document (frame 0, nothing before it), the 180, after blocks 1 to 6;
- name_frame2_all: the same frame and block over all 600 people (5 folds by person);
- twohop_chance: agreement expected by chance between the probe's answers and magpie's on the two-hop half
  (sum over countries of the product of the two answer shares), beside the observed agreement;
- heldout_agree_sel: on the 180, agreement of the held-out probe (5 folds) with magpie's own answer, after block 6.
Usage: python extra_checks.py <seed> <out.json>"""
import json, sys, os
import numpy as np
import acts as A
from probe_lib import fit_linear, group_folds
from probes import K
s = int(sys.argv[1]); L2 = os.path.expanduser("~/kb_data/interp/l2")
c, t, rung, hop = A.labels(); kn = np.where((~hop) & (rung >= 100))[0]; th = np.where(hop)[0]
Xn = np.load(f"{L2}/acts_s{s}_final.npz")["X"]; Xq = np.load(f"{L2}/answer_s{s}_final.npz")["Xq"]
beh = json.load(open(os.path.join(os.path.dirname(__file__), f"../data/behaviour_s{s}_final.json"))); mp = np.array(beh["country_pred"])
folds = list(group_folds(np.arange(len(kn)), 5))
X = Xn[kn, 2, 6]; a = np.mean([(fit_linear(X[tr], c[kn][tr], K).predict(X[te]) == c[kn][te]).mean() for tr, te in folds])
f0 = {b: float(np.mean([(fit_linear(Xn[kn, 0, b][tr], c[kn][tr], K).predict(Xn[kn, 0, b][te]) == c[kn][te]).mean() for tr, te in folds])) for b in range(1, 7)}
fa = list(group_folds(np.arange(len(c)), 5)); Xa = Xn[:, 2, 6]
a_all = np.mean([(fit_linear(Xa[tr], c[tr], K).predict(Xa[te]) == c[te]).mean() for tr, te in fa])
lin = fit_linear(Xq[kn, 6], c[kn], K); pred = lin.predict(Xq[th, 6])
pp = np.bincount(pred, minlength=K) / len(th); pm = np.bincount(mp[th], minlength=K) / len(th)
ho = np.zeros(len(kn), int)
for tr, te in folds: ho[te] = fit_linear(Xq[kn[tr], 6], c[kn][tr], K).predict(Xq[kn[te], 6])
out = dict(name_frame0=f0, name_frame2=float(a), name_frame2_all=float(a_all), twohop_agree=float((pred == mp[th]).mean()), twohop_chance=float(pp @ pm), heldout_agree_sel=float((ho == mp[kn]).mean()))
json.dump(out, open(sys.argv[2], "w")); print(out)
