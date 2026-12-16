"""REINFORCE on the fog as a PyTorch loss (lesson 5, section 3). Needs torch (CPU); run with any Python that has it:
    python reinforce_torch.py
It replays the lesson's worked episode (from fog_pg.json), takes one REINFORCE step, and then shows that the "loss"
is not a performance measure: averaged over episodes it is higher for a good policy than for the random one.
"""
import json, os, sys
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'src', 'world'))
import world as W  # the course's world (stage 6, the fog)

OBS = ['UL', 'UD', 'U', 'UR']                     # what the agent sees: which sides are walls
MOVES = ['up', 'down', 'left', 'right']
ep = json.load(open(os.path.join(HERE, 'fog_pg.json')))['episode']

theta = torch.zeros(4, 4, requires_grad=True)     # 16 logits: one row per observation; all 0 = the random policy
obs = torch.tensor([OBS.index(o) for o in ep['obs']])
acts = torch.tensor([MOVES.index(a) for a in ep['actions']])
G = torch.tensor(ep['returns'])                   # the return from each step: 7, 8, 9, 10

# REINFORCE as a loss: cross-entropy of each sampled move (as if it were the label), weighted by its return
loss = (G * F.cross_entropy(theta[obs], acts, reduction='none')).sum()
loss.backward()
print('loss on this episode: %.2f' % loss.item())
print('gradient, row UD (up, down, left, right):', [round(x, 2) for x in theta.grad[1].tolist()])
with torch.no_grad():
    theta -= 0.1 * theta.grad                     # one SGD step, alpha = 0.1
print('UD probabilities after one step:', [round(x, 3) for x in torch.softmax(theta[1], 0).tolist()])

# the loss is not a performance measure: compare its average for two policies
g = W.stage6(); A1, E1 = W.cidx(g, 'a1'), W.cidx(g, 'e1')


def avg_loss_and_return(logits, n=4000, seed=0):
    gen = torch.Generator().manual_seed(seed); L = R = 0.0
    for _ in range(n):
        s = A1 if torch.rand(1, generator=gen).item() < .5 else E1; o_, a_, r_ = [], [], []
        for t in range(200):
            o = OBS.index(W.obs(g, s)); a = torch.multinomial(torch.softmax(logits[o], 0), 1, generator=gen).item()
            n_, rw, dn, _ = W.result(g, s, a); o_.append(o); a_.append(a); r_.append(rw)
            if dn: break
            s = n_
        Gs = torch.tensor(r_, dtype=torch.float).flip(0).cumsum(0).flip(0)
        L += (Gs * F.cross_entropy(logits[torch.tensor(o_)], torch.tensor(a_), reduction='none')).sum().item()
        R += sum(r_)
    return L / n, R / n


good = torch.zeros(4, 4)
good[0, 3] = good[2, 1] = good[3, 2] = 3.0        # a1 right, c1 down, e1 left, each with probability 0.87
good[1, 2] = good[1, 3] = 3.0                     # the aliased cells: left or right, 0.48 each


def exact_value(logits, sweeps=3000):
    # iterative policy evaluation (lesson 2) on the fog's cells; the value of the start is the average of a1 and e1
    pi = torch.softmax(logits, 1).tolist(); V = [0.0] * g['n']
    for _ in range(sweeps):
        for s in g['live']:
            v = 0.0
            for a in range(4):
                n_, rw, dn, _ = W.result(g, s, a); v += pi[OBS.index(W.obs(g, s))][a] * (rw + (0.0 if dn else V[n_]))
            V[s] = v
    return (V[A1] + V[E1]) / 2


print('(averages over 4,000 sampled episodes; exact values of the two policies by policy evaluation)')
for name, lg in (('random policy', torch.zeros(4, 4)), ('good policy', good)):
    l, r = avg_loss_and_return(lg)
    print('%-13s average return %6.2f   average "loss" %7.2f   exact value %6.2f' % (name, r, l, exact_value(lg)))
