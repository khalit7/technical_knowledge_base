# The code printed in the section "Build it". Its real output is out/blocks.json (written by: compute.py blocks); check_numbers.py compares both with the page.
# --- 1
import copy, torch
from torch import nn

def check_run(model, make_optimiser, loss_fn, x, y, x_train, y_train, names):
    """x, y: one batch exactly as the training loop gets it; x_train, y_train:
    all training examples, scaled in the same way; labels are 0 and 1;
    names: one for each clue"""
    share = y_train.mean()
    always = -(share * share.log() + (1 - share) * (1 - share).log())
    print(f"1 first loss     {loss_fn(model(x), y):.2f}"
          f"  (a guess 0.69, always the share {always:.3f})")
    gap = x_train[y_train == 1].mean(0) - x_train[y_train == 0].mean(0)
    print("2 urgent - other", *(f"{n} {v:+.2f}" for n, v in zip(names, gap)))

    trial = copy.deepcopy(model)             # the real model stays untouched
    optimiser = make_optimiser(trial.parameters())
    rows = torch.cat([torch.where(y_train == 1)[0][:8],
                      torch.where(y_train == 0)[0][:8]])
    tables = [p for p in trial.parameters() if p.dim() == 2]     # no bases
    for step in range(200):                  # the same 16 examples, 200 times
        before = [p.detach().clone() for p in tables]
        optimiser.zero_grad()
        loss = loss_fn(trial(x_train[rows]), y_train[rows])
        loss.backward()
        optimiser.step()
        if step == 0:                        # update ratio of the first step
            ratio = [((p - b).norm() / b.norm()).item()
                     for p, b in zip(tables, before)]
    right = ((trial(x_train[rows]).flatten() > 0) == (y_train[rows] == 1)).sum()
    print(f"3 by heart       {loss:.3f}, {right} of {len(rows)} right")

    h, silent = x, []
    for layer in model:
        h = layer(h)
        if isinstance(layer, nn.ReLU):
            silent.append((h.max(0).values == 0).float().mean().item())
    # measured on the model as it came in, before any training
    print("4 silent share  ", *(f"{v:.0%}" for v in silent))
    print("4 update ratio  ", *(f"{v:.3f}" for v in ratio))
    perfect = (40 * y - 20)[:, None]         # +20 for urgent, -20 for the others
    print(f"4 perfect answer {loss_fn(perfect, y):.2f}")
# --- 2
from inbox import make_inbox, split_by_customer    # the course's simulated inbox

box = make_inbox(seed=0)
train, held = split_by_customer(box, seed=0)
clues = torch.tensor(box["X"][train], dtype=torch.float32)
clues = (clues - clues.mean(0)) / clues.std(0)
urgent = torch.tensor(box["urgent"][train], dtype=torch.float32)
torch.manual_seed(0)                               # the first seed, not a chosen one
batch = torch.randperm(len(clues))[:64]
mixed = urgent[torch.randperm(len(urgent))]        # run A's labels

def net():
    torch.manual_seed(0)
    return nn.Sequential(nn.Linear(6, 64), nn.ReLU(), nn.Linear(64, 64),
                         nn.ReLU(), nn.Linear(64, 1))

dead = net()                                       # run B's network
nn.init.constant_(dead[0].bias, -30)

adam = lambda parameters: torch.optim.Adam(parameters, lr=0.003)
bce = nn.functional.binary_cross_entropy_with_logits
def good(scores, y):                               # a list against a list
    return bce(scores[:, 0], y)
def table(scores, y):                              # run C: a table against a list
    return (nn.functional.softplus(scores) - y * scores).mean()

names = ["words", "hours", "marks", "age", "value", "earlier"]
for name, model, loss_fn, y in [("healthy", net(), good, urgent),
        ("run A", net(), good, mixed), ("run B", dead, good, urgent),
        ("run C", net(), table, urgent)]:
    print("---", name)
    check_run(model, adam, loss_fn, clues[batch], y[batch], clues, y,
              names)
