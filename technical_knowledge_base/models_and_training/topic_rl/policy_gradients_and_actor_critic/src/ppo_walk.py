"""One PPO iteration on the fog in PyTorch, move by move (lesson 5, section 7: "The PPO algorithm, step by step").
Needs torch and numpy (CPU); run with any Python that has them, from this folder:
    python ppo_walk.py        writes ppo_walk.json (make_data.py puts it in the page) and prints the lines the page quotes
The batch: section 3's episode (seed 25) and the random policy's episode of seed 79, both from the course engine.
The policy is the random one (all logits 0); the critic starts at that policy's exact values, one per observation.
Own random numbers only; fog_pg.py and fog_pg.json are not touched. The code between the two marks is the code the page shows.
"""
import json, os, sys
import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'src', 'world'))
import world as W

g = W.stage6(); OBS = ['UL', 'UD', 'U', 'UR']; ACTS = ['up', 'down', 'left', 'right']
CO = {s: OBS.index(W.obs(g, s)) for s in g['live']}
U = json.load(open(os.path.join(HERE, 'fog_pg.json')))['uniform']['V']


def episode(seed):
    r = W.Rng(seed); s = W.cidx(g, 'a1') if r() < .5 else W.cidx(g, 'e1'); rows = []
    while True:
        a = min(3, int(r() * 4)); n, rw, dn, _ = W.result(g, s, a)
        rows.append((W.cname(g, s), CO[s], a, float(rw), int(dn)))
        if dn:
            return rows
        s = n


def J(th, part=None):
    """The policy's exact value: the average of V(a1) and V(e1); part='e1' gives that cell's value alone."""
    P = F.softmax(th.detach().double(), -1).numpy(); L = list(g['live']); ix = {s: i for i, s in enumerate(L)}
    A = np.eye(len(L)); b = np.zeros(len(L))
    for s in L:
        for a in range(4):
            for q, ns, rw, dn, _ in W.outcomes(g, s, a):
                b[ix[s]] += P[CO[s], a] * q * rw
                if not dn:
                    A[ix[s], ix[ns]] -= P[CO[s], a] * q
    V = np.linalg.solve(A, b)
    if part:
        return float(V[ix[W.cidx(g, part)]])
    return float(.5 * (V[ix[W.cidx(g, 'a1')]] + V[ix[W.cidx(g, 'e1')]]))


rows = episode(25) + episode(79)
track = []
# ---- the page's code (the tensors are checked against the engine's rows below)
theta = torch.zeros(4, 4, requires_grad=True)                        # the policy: 16 logits
V     = torch.tensor([-11.4, -9.8, -4.2, -11.4], requires_grad=True) # the critic: 4 values

obs  = torch.tensor([3, 3, 1, 2,   0, 1, 0])
act  = torch.tensor([3, 2, 2, 1,   3, 2, 1])
rew  = torch.tensor([-1., -1., -1., 10.,   -1., -1., -10.])
done = torch.tensor([0, 0, 0, 1,   0, 0, 1])
with torch.no_grad():
    val      = V[obs]
    logp_old = F.log_softmax(theta, -1)[obs, act]

adv, last = torch.zeros(7), 0.
for t in reversed(range(7)):
    next_val = 0. if done[t] else val[t + 1]
    delta    = rew[t] + next_val - val[t]
    last     = delta + 0.95 * (0. if done[t] else last)
    adv[t]   = last
target = adv + val

opt = torch.optim.SGD([{'params': [theta], 'lr': 0.05},
                       {'params': [V],     'lr': 0.5}])
for epoch in range(10):
    logp  = F.log_softmax(theta, -1)[obs, act]
    ratio = (logp - logp_old).exp()
    policy_loss = -torch.min(ratio * adv, ratio.clamp(0.8, 1.2) * adv).mean()
    value_loss  = 0.5 * ((V[obs] - target) ** 2).mean()
    opt.zero_grad(); (policy_loss + value_loss).backward(); track.append(ratio.tolist()); opt.step()
# ---- end of the page's code
J0 = J(torch.zeros(4, 4))
assert np.allclose([U['a1'], U['b1'], U['c1'], U['e1']], [-11.4, -9.8, -4.2, -11.4], atol=1e-4)
assert obs.tolist() == [r[1] for r in rows] and act.tolist() == [r[2] for r in rows]
assert rew.tolist() == [r[3] for r in rows] and done.tolist() == [r[4] for r in rows]
track.append((F.log_softmax(theta, -1)[obs, act] - logp_old).exp().tolist())
dl = [float(rew[t] + (0 if done[t] else val[t + 1]) - val[t]) for t in range(7)]
r4 = lambda x: [round(float(torch.as_tensor(v).detach()), 4) for v in x]
flat = [[bool((a > 0 and q > 1.2) or (a < 0 and q < .8)) for a, q in zip(adv.tolist(), t)] for t in track]
P = F.softmax(theta, -1).detach()
out = {'seeds': [25, 79], 'lr': .05, 'lr_v': .5, 'epochs': 10, 'cell': [r[0] for r in rows], 'obs': [OBS[r[1]] for r in rows],
       'act': [ACTS[r[2]] for r in rows], 'rew': rew.tolist(), 'done': done.tolist(), 'val': r4(val), 'logp': r4(logp_old),
       'delta': r4(dl), 'adv': r4(adv), 'target': r4(target), 'ratio': [r4(t) for t in track], 'flat': flat,
       'P': [r4(p) for p in P], 'V': r4(V), 'J0': round(J0, 4), 'J1': round(J(theta), 4), 'Ve1_new': round(J(theta, 'e1'), 4)}
json.dump(out, open(os.path.join(HERE, 'ppo_walk.json'), 'w'), indent=1)
for k in ('delta', 'adv', 'target', 'V', 'J0', 'J1', 'P'):
    print(k, out[k])
for k, (t, f) in enumerate(zip(out['ratio'], flat)):
    print('after %2d steps' % k, ' '.join('%.2f%s' % (q, '*' if c else ' ') for q, c in zip(t, f)))
