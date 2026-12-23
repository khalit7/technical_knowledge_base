"""One RLHF iteration with PPO on the bridge, token by token (lesson 8, section 3: "One iteration, step by step"), and J before its gradient (section 1).
Needs torch and numpy (CPU); run with any Python that has them, from this folder:
    python rlhf_walk.py        writes rlhf_walk.json (make_l8_data.py puts it in the page) and prints the lines the page quotes
check_l8.py recomputes every number of the walk in plain NumPy, without torch.
The policy is the one of section 3's figure (run 0 of section 4's training after 60 steps); the reference is the toy; beta = 0.1; the checker sits in
the reward model's place. The critic starts at the exact value of every prefix under that policy, penalties included. The batch: two answers sampled
from that policy; the seed is the first whose two answers are the figure's greedy route and a failing answer of at most five tokens that starts D R.
The code between the two marks is the code the page shows (build.sh leaves out the line that keeps the ratios).
"""
import json
import math
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

import l8_numbers as L

HERE = Path(__file__).resolve().parent
BETA = 0.1
GREEDY = [1, 3, 1, 3, 1, 1, 3, 4]   # D R D R D D R END


def objective(pol, pre=(), s=None):
    """the exact average of (score + penalties) from a prefix on, under pol, with the toy as reference: what PPO maximises here"""
    s = L.START if s is None else s
    if pre not in pol.table:
        return L.default_value(L.TOY)(s, len(pre), False)
    if len(pre) == L.CAP:
        return 1.0 if s == L.D4 else 0.0
    p, v = pol.probs(pre), 0.0
    for a in range(5):
        nxt = (1.0 if s == L.D4 else 0.0) if a == 4 else objective(pol, pre + (a,), L.mv(s, a))
        v += p[a] * (-BETA * math.log(p[a] / L.TOY[a]) + nxt)
    return v


def prefixes(ans):
    return [tuple(ans[:t]) for t in range(len(ans))]


pol = L.TablePolicy()
pol.table = L.run(0, steps=60, snapshot=60)['snap']
seed = 0
while True:
    rng = np.random.default_rng(seed)
    a1 = L.sample(pol, rng)
    if a1 == GREEDY:
        a2 = L.sample(pol, rng)
        if L.reward(a2) == 0 and len(a2) <= 5 and a2[:2] == [1, 3] and a2[-1] == 4:
            break
    seed += 1
answers = [a1, a2]
pres = prefixes(a1) + prefixes(a2)
uniq = list(dict.fromkeys(pres))                       # the distinct prefixes: one row of logits and one value each
row_ = [uniq.index(p) for p in pres]
z0 = [np.log(pol.probs(p)).tolist() for p in uniq]


def cell(pre):
    s = L.START
    for k in pre:
        s = L.mv(s, k)
    return s


v0 = [objective(pol, p, cell(p)) for p in uniq]
n1, n = len(a1), len(pres)
track = []
theta0 = torch.tensor(z0, dtype=torch.float64)
V0 = torch.tensor(v0, dtype=torch.float64)
row, tok = torch.tensor(row_), torch.tensor(a1 + a2)
end = torch.tensor([0] * (n1 - 1) + [1] + [0] * (len(a2) - 1) + [1])
score = torch.tensor([0.] * (n1 - 1) + [L.reward(a1)] + [0.] * (len(a2) - 1) + [L.reward(a2)], dtype=torch.float64)
logp_ref = torch.tensor([math.log(L.TOY[k]) for k in a1 + a2], dtype=torch.float64)
theta, V = theta0.clone().requires_grad_(), V0.clone().requires_grad_()
# ---- the page's code
# 2. store: one pass of each network
#    (logp_ref: the reference; score: the checker)
with torch.no_grad():
    logp_old = F.log_softmax(theta, -1)[row, tok]   # policy
    val      = V[row]                               # critic

# 3. judge, once; the first line is the new one
rew = score - 0.1 * (logp_old - logp_ref)
adv, next_adv, next_val = torch.zeros(len(rew)), 0., 0.
for t in reversed(range(len(rew))):
    if end[t]:                      # an answer's last token:
        next_adv, next_val = 0., 0. # nothing comes after it
    adv[t] = rew[t] + next_val - val[t] + next_adv  # GAE
    next_adv, next_val = adv[t], val[t]
target = adv + val

# 4. learn: four epochs on the same rows
opt = torch.optim.SGD([{'params': [theta], 'lr': 5.0},
                       {'params': [V],     'lr': 2.0}])
for epoch in range(4):
    logp  = F.log_softmax(theta, -1)[row, tok]
    ratio = (logp - logp_old).exp()
    policy_loss = -torch.min(ratio * adv,
                             ratio.clamp(0.8, 1.2) * adv).mean()
    value_loss  = 0.5 * ((V[row] - target) ** 2).mean()
    opt.zero_grad()
    (policy_loss + value_loss).backward()
    track.append(ratio.tolist())   # not shown on the page: keeps the ratios for the figure
    opt.step()
# ---- end of the page's code
track.append((F.log_softmax(theta, -1)[row, tok] - logp_old).exp().tolist())
new = L.TablePolicy()
new.table = dict(pol.table)
for i, p in enumerate(uniq):
    new.table[p] = theta[i].detach().numpy().copy()
A = adv.tolist()
flat = [[bool((a > 0 and q > 1.2) or (a < 0 and q < .8)) for a, q in zip(A, t)] for t in track]

# section 1: J on the bridge, a nudge of one logit, and the gradient at the first token's row
toy = L.TablePolicy()
J0 = L.exact_success(toy)


def Jz(z):
    q = L.TablePolicy()
    q.table[()] = np.array(z, float)
    return L.exact_success(q)


z = np.log(L.TOY)
h = 1e-5
fd = [(Jz(z + h * np.eye(5)[k]) - Jz(z - h * np.eye(5)[k])) / (2 * h) for k in range(5)]
f = L.default_value(L.TOY)
after = [f(L.mv(L.START, k), 1, False) for k in range(4)] + [0.0]    # J given the first token
formula = [L.TOY[k] * (after[k] - J0) for k in range(5)]              # E[r (onehot - p)] at the first row
assert np.allclose(fd, formula, atol=1e-8)
nudged = {L.TOK[k]: Jz(z + 0.5 * np.eye(5)[k]) for k in (1, 3, 4)}
# every winning answer, by length
wins = {}


def rec(pre, s, p):
    if len(pre) == L.CAP or (pre and pre[-1] == 4):
        if s == L.D4:
            wins.setdefault(len(pre), []).append(p)
        return
    for k in range(5):
        rec(pre + (k,), s if k == 4 else L.mv(s, k), p * L.TOY[k])


rec((), L.START, 1.0)
assert abs(sum(sum(v) for v in wins.values()) - J0) < 1e-12
rd = lambda v, n=4: [round(float(x), n) for x in v]
out = {'seed': seed, 'beta': BETA, 'lr': 5.0, 'lr_v': 2.0, 'epochs': 4, 'n1': n1, 'tok': [L.TOK[k] for k in a1 + a2], 'row': row_, 'prefixes': [[L.TOK[k] for k in p] for p in uniq],
       'cell': [L.world.cname(L.G1, cell(tuple((a1 if i < n1 else a2)[:(i if i < n1 else i - n1) + 1][:-1]) if (a1 + a2)[i] == 4 else tuple((a1 if i < n1 else a2)[:(i if i < n1 else i - n1) + 1]))) for i in range(n)],
       'z0': z0, 'v0': v0, 'logp': rd(logp_old), 'ref': rd(logp_ref), 'val': rd(val), 'score': score.tolist(), 'rew': rd(rew), 'adv': rd(adv), 'target': rd(target),
       'ratio': [rd(t) for t in track], 'flat': flat, 'V1': rd(V.detach()), 'P0first': rd(np.exp(z0[0])), 'P1first': rd(F.softmax(theta[0], -1).detach()),
       'success': [L.exact_success(pol), L.exact_success(new)], 'objective': [objective(pol), objective(new)],
       'J': {'J0': J0, 'after_first': after, 'grad': formula, 'fd': fd, 'nudged_half': nudged, 'wins': {str(k): [len(v), sum(v)] for k, v in sorted(wins.items())}}}
if __name__ == '__main__':
    (HERE / 'rlhf_walk.json').write_text(json.dumps(out, indent=1))
    for k in ('seed', 'tok', 'cell', 'logp', 'ref', 'val', 'rew', 'adv', 'target', 'V1', 'P0first', 'P1first', 'success', 'objective', 'J'):
        print(k, out[k])
    for k, (t, c) in enumerate(zip(out['ratio'], flat)):
        print('after', k, ' '.join('%.2f%s' % (q, '*' if x else ' ') for q, x in zip(t, c)))
