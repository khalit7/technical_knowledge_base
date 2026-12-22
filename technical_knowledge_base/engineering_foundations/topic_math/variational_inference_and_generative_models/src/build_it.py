# --- 1
import numpy as np
clean = np.array([-5., 10.])                        # the two pauses
share = np.array([2/3, 1/3])                        # how often each comes

def best_guess(x, sd):                              # the average noise, given the noisy numbers x
    noise = (x[:, None] - clean) / sd               # the candidates, one column per pause
    weight = share * np.exp(-noise**2 / 2)          # how often it comes, times the height
    weight /= weight.sum(1, keepdims=True)
    return (weight * noise).sum(1)

guess = best_guess(np.array([5.2]), 8.)
print("noise guess", guess.round(4), " clean guess", (5.2 - 8 * guess).round(3))

import torch
x = torch.tensor(5.2, dtype=torch.float64, requires_grad=True)
heights = torch.tensor(share) * torch.exp(-(x - torch.tensor(clean))**2 / (2 * 8**2))
heights.sum().log().backward()                      # the slope of ln q(x), by backpropagation
print("score", round(x.grad.item(), 5), "  minus guess / sd", (-guess / 8).round(5))
# --- 2
def walk_back(guess, levels, n=100_000, seed=0):    # starts from pure noise
    x = levels[0] * np.random.default_rng(seed).standard_normal(n)
    for sd, lower in zip(levels, levels[1:]):
        x = x - (sd - lower) * guess(x, sd)                     # remove a part of the noise
    return x

def report(name, x):
    near = np.minimum(abs(x + 5), abs(x - 10)) < 0.5
    print(f"{name:22s} long pauses {(x > 2.5).mean():.3f}   within 0.5 of a pause {near.mean():.3f}")

six = [64, 32, 16, 8, 4, 2, 0]
hundred = [*np.geomspace(64, 0.5, 100), 0]          # 100 levels, each a little lower than the last
report("exact guess, 6 steps", walk_back(best_guess, six))
report("exact guess, 100 steps", walk_back(best_guess, hundred))
# --- 3
from torch import nn
torch.manual_seed(0)
net = nn.Sequential(nn.Linear(2, 64), nn.SiLU(), nn.Linear(64, 64), nn.SiLU(), nn.Linear(64, 1))
opt = torch.optim.Adam(net.parameters(), lr=0.002)

def net_guess(x, sd):                               # inputs near size 1; 50: variance of the pauses
    return net(torch.stack([x / (50 + sd**2)**0.5, sd.log() / 3], 1))[:, 0]

for step in range(8000):
    long = torch.rand(1024) < 1/3
    x0 = torch.where(long, 10., -5.)                # 1. clean numbers from the data
    sd = 0.4 * 200 ** torch.rand(1024)              # 2. a noise level each, from 0.4 to 80
    noise = torch.randn(1024)                       # 3. the noise
    loss = ((net_guess(x0 + sd * noise, sd) - noise)**2).mean()     # 4. how much noise was added?
    for group in opt.param_groups: group["lr"] = 0.002 * (1 - step / 8000)
    opt.zero_grad(); loss.backward(); opt.step()

def trained(x, sd):
    x = torch.tensor(x, dtype=torch.float32)
    with torch.no_grad(): return net_guess(x, torch.full_like(x, sd)).double().numpy()

print("noise guess at 5.2, sd 8:", trained(np.array([5.2]), 8.).round(3))
report("network, 6 steps", walk_back(trained, six))
report("network, 100 steps", walk_back(trained, hundred))
