"""One GRPO iteration on the bridge, token by token (lesson 8, section 4: "One GRPO iteration, step by step").
Needs torch and numpy (CPU); run with any Python that has them, from this folder:
    python grpo_walk.py        writes grpo_walk.json (make_l8_data.py puts it in the page)
check_l8.py recomputes every number in plain NumPy, without torch.
The group is the course world's four routes, sampled by the toy policy: section 4's example by hand. This is a run's first iteration, so the policy is still
the reference (the toy). beta = 0.1, eps = 0.2, step size 1, two gradient steps; an answer's token terms are summed, not divided by its length, as in the
page's training run, so the first step is the one worked by hand (R 0.30 to 0.383, J 0.0441 to 0.0455).
The code between the two marks is the code the page shows (build.sh leaves out the line that keeps the ratios).
"""
import json
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

import l8_numbers as L

HERE = Path(__file__).resolve().parent
g = json.loads((HERE / 'l8_numbers.json').read_text())['group']
answers = [[L.TOK.index(t) for t in r.split()] for r in g['routes']]
pres = [tuple(a[:t]) for a in answers for t in range(len(a))]
uniq = list(dict.fromkeys(pres))                       # the distinct prefixes: one row of logits each
row_, ans_ = [uniq.index(p) for p in pres], [i for i, a in enumerate(answers) for _ in a]
theta0 = torch.tensor(np.tile(np.log(L.TOY), (len(uniq), 1)), dtype=torch.float64)
row, ans, tok = torch.tensor(row_), torch.tensor(ans_), torch.tensor([k for a in answers for k in a])
logp_ref = torch.tensor(np.log(L.TOY), dtype=torch.float64)[tok]
score = torch.tensor([L.reward(a) for a in answers], dtype=torch.float64)
theta, track, tables = theta0.clone().requires_grad_(), [], []
# ---- the page's code
# 2. store: one pass of the policy
#    (logp_ref: the reference; score: the checker)
with torch.no_grad():
    logp_old = F.log_softmax(theta, -1)[row, tok]

# 3. judge, once: compare the answers with each other
A   = (score - score.mean()) / (score.std(unbiased=False) + 1e-8)
adv = A[ans]                # every token gets its answer's

# 4. learn: two gradient steps on the same answers
opt = torch.optim.SGD([theta], lr=1.0)
for step in range(2):
    logp  = F.log_softmax(theta, -1)[row, tok]
    ratio = (logp - logp_old).exp()
    gain  = torch.min(ratio * adv,
                      ratio.clamp(0.8, 1.2) * adv)
    log_q = logp_ref - logp
    kl    = log_q.exp() - 1 - log_q        # k3, per token
    loss  = -(gain - 0.1 * kl).sum() / 4   # 4 answers
    opt.zero_grad()
    loss.backward()
    track.append((ratio.tolist(), kl.tolist(), theta.detach().clone()))   # not shown on the page
    opt.step()
# ---- end of the page's code
lp = F.log_softmax(theta, -1)[row, tok].detach()
track.append(((lp - logp_old).exp().tolist(), ((logp_ref - lp).exp() - 1 - (logp_ref - lp)).tolist(), theta.detach().clone()))


def success(z):
    q = L.TablePolicy()
    for i, p in enumerate(uniq):
        q.table[p] = z[i].numpy().copy()
    return L.exact_success(q)


adv_ = adv.tolist()
n = [len(a) for a in answers]
p0 = np.array(L.TOY)
# the first row's slope for R if each answer's terms were divided by its length (the original objective)
slope_len = sum(A[i].item() / n[i] * ((answers[i][0] == 3) - p0[3]) for i in range(4)) / 4
rd = lambda v, k=4: [round(float(x), k) for x in v]
out = {'routes': [r.split() for r in g['routes']], 'row': row_, 'ans': ans_, 'logp': rd(logp_old), 'ref': rd(logp_ref), 'score': score.tolist(),
       'mean': score.mean().item(), 'std': score.std(unbiased=False).item(), 'adv': rd(A), 'ratio': [rd(t[0]) for t in track], 'kl': [rd(t[1]) for t in track],
       'flat': [[bool((a > 0 and q > 1.2) or (a < 0 and q < .8)) for a, q in zip(adv_, t[0])] for t in track],
       'first': [rd(F.softmax(t[2][0], -1)) for t in track], 'J': [success(t[2]) for t in track], 'slope_R_by_length': slope_len}
if __name__ == '__main__':
    (HERE / 'grpo_walk.json').write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, v)
