# The code printed in the section "Build it". Its real output is out/blocks.json (written by: compute.py blocks); check_numbers.py compares both with the page.
# --- 1
import copy, torch
from torch import nn
from inbox import make_inbox, split_by_customer      # the course's simulated inbox

shop = make_inbox(messages=300, seed=4)              # a new shop with 300 answered messages
train, check = split_by_customer(shop, 0.2)          # a fifth of the customers decides when to stop
new = make_inbox(messages=8000, seed=901)            # later messages, for the final verdict only
print(len(train), "messages to train on,", len(check), "to decide when to stop")

middle, spread = shop["X"][train].mean(0), shop["X"][train].std(0)
clues = lambda box, rows: torch.tensor((box["X"][rows] - middle) / spread, dtype=torch.float32)
label = lambda box, rows: torch.tensor(box["urgent"][rows], dtype=torch.float32)
loss_of = nn.BCEWithLogitsLoss()

def verdict(net, box, rows):
    net.eval()                                       # all units on
    with torch.no_grad():
        return loss_of(net(clues(box, rows))[:, 0], label(box, rows)).item()

def learn(keep, drop=0.0, decay=0.0, passes=60):
    torch.manual_seed(0)
    net = nn.Sequential(nn.Linear(6, 440), nn.ReLU(), nn.Dropout(drop),
                        nn.Linear(440, 440), nn.ReLU(), nn.Dropout(drop), nn.Linear(440, 1))
    optimiser = torch.optim.AdamW(net.parameters(), lr=0.001, weight_decay=decay)
    X, y = clues(shop, train), label(shop, train)
    lowest, best, best_pass = float("inf"), None, None
    for one_pass in range(1, passes + 1):
        net.train()                                  # dropout on, again after every verdict
        for rows in torch.randperm(len(y)).split(64):
            optimiser.zero_grad()
            loss_of(net(X[rows])[:, 0], y[rows]).backward()
            optimiser.step()
        now = verdict(net, shop, check)
        if now < lowest:
            lowest, best, best_pass = now, keep(net.state_dict()), one_pass
    last = verdict(net, new, range(8000))
    net.load_state_dict(best)
    return best_pass, last, verdict(net, new, range(8000))

for name, settings in {
    "a reference (wrong)": dict(keep=lambda weights: weights),
    "a copy":              dict(keep=copy.deepcopy),
    "a copy, two brakes":  dict(keep=copy.deepcopy, drop=0.5, decay=3.0),
}.items():
    best_pass, last, kept = learn(**settings)
    print(f"{name:20} best pass {best_pass:2}   new messages: after the last pass {last:.3f}, with the kept weights {kept:.3f}")
