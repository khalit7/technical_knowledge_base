# The code printed in the section "Build it". Its real output is out/blocks.json (written by: compute.py blocks); check_numbers.py compares both with the page.
# --- 1
import numpy as np, torch

want = 2.0
often = np.array([1.0, 0.01])                        # clue a is on in every message, clue b in 1 of 100
step, keep_m, keep_v, tiny = 0.5, 0.9, 0.999, 1e-8

w = np.zeros(2)                                      # the two weights, a and b
m = np.zeros(2)                                      # average of the slopes
v = np.zeros(2)                                      # average of their squares

t_w = torch.zeros(2, dtype=torch.float64, requires_grad=True)      # the same two weights for PyTorch
theirs = torch.optim.Adam([t_w], lr=step)

for t in (1, 2, 3):
    slope = often * (w - want)
    m = keep_m * m + (1 - keep_m) * slope
    v = keep_v * v + (1 - keep_v) * slope ** 2
    m_fair = m / (1 - keep_m ** t)                   # corrected for starting at 0
    v_fair = v / (1 - keep_v ** t)
    w = w - step * m_fair / (np.sqrt(v_fair) + tiny)

    t_w.grad = torch.tensor(often) * (t_w.detach() - want)
    theirs.step()
    print(f"step {t}  ours {w[0]:.12f} {w[1]:.12f}   PyTorch {t_w[0].item():.12f} {t_w[1].item():.12f}")
# --- 2
import torch
from torch import nn
from torch.optim.lr_scheduler import CosineAnnealingLR, LinearLR, SequentialLR
from inbox import make_inbox, split_by_customer      # the course's simulated inbox

box = make_inbox(seed=0)
train, held = split_by_customer(box, seed=0)
clues = torch.tensor(box["X"], dtype=torch.float32)
clues = (clues - clues[train].mean(0)) / clues[train].std(0)
urgent = torch.tensor(box["urgent"], dtype=torch.float32)

def network():                                       # 8 hidden layers of 32, He's start (lesson 8)
    layers = []
    for inputs in [6] + [32] * 7:
        layers += [nn.Linear(inputs, 32), nn.ReLU()]
    net = nn.Sequential(*layers, nn.Linear(32, 1))
    for part in net:
        if isinstance(part, nn.Linear):
            nn.init.kaiming_normal_(part.weight, nonlinearity="relu")
            nn.init.zeros_(part.bias)
    return net

def learn(when, passes=4, peak=0.03, warm=20):
    torch.manual_seed(0)
    net = network()
    loss_of = nn.BCEWithLogitsLoss()
    score = lambda rows: loss_of(net(clues[rows])[:, 0], urgent[rows])
    optimiser = torch.optim.AdamW(net.parameters(), lr=peak, weight_decay=0.01)
    updates = passes * len(torch.tensor(train).split(64))
    schedule = SequentialLR(optimiser, milestones=[warm], schedulers=[
        LinearLR(optimiser, start_factor=1 / warm, total_iters=warm),       # up in a straight line
        CosineAnnealingLR(optimiser, T_max=updates - warm)])                # then down to 0
    used = []
    for one_pass in range(passes):
        for rows in torch.tensor(train)[torch.randperm(len(train))].split(64):
            used.append(optimiser.param_groups[0]["lr"])
            optimiser.zero_grad()
            score(rows).backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)                 # a cap on the slopes
            optimiser.step()                                                # first the weights ...
            if when == "every update":
                schedule.step()                                             # ... then the step size
        if when == "every pass":
            schedule.step()
    with torch.no_grad():
        return used, score(torch.tensor(held)).item()

for when in ("every update", "every pass", "never"):
    used, loss = learn(when)
    print(f"{when:13} updates 1, 21, 131, {len(used)}:", *(f"{used[k]:.4f}" for k in (0, 20, 130, -1)), f"  loss {loss:.3f}")
