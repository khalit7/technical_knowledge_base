"""Statements that came in with the second review, each provoked once. CPU: python checks_r2.py"""
import io, os, sys, contextlib, warnings
import torch, torch.nn as nn
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../../../src/model")]
os.chdir(H)
from model import GPTConfig, get_batch, make_model
def say(what, *r): print(f"{what:44}", *r)
print("torch", torch.__version__)
# the puzzle's run B: does the optimiser move the table it holds?
from alice import TableModel, batch, loss_of
for decay in (0.0, 0.01):
    old = TableModel(); 
    with torch.no_grad(): old.table += 1.0
    opt = torch.optim.AdamW(old.parameters(), lr=0.03, weight_decay=decay); model = TableModel(); start = old.table.detach().clone()
    gen = torch.Generator().manual_seed(0)
    for _ in range(10): loss_of(model, *batch(gen)).backward(); opt.step(); opt.zero_grad()
    say(f"B, weight_decay={decay}: old table moved", not torch.equal(start, old.table), "slope", old.table.grad)
    zero = TableModel()
    with torch.no_grad(): zero.table += 1.0
    opt = torch.optim.AdamW(zero.parameters(), lr=0.03, weight_decay=decay); start = zero.table.detach().clone(); zero.table.grad = torch.zeros_like(zero.table); opt.step()
    say(f"slopes all 0, weight_decay={decay}: moved", not torch.equal(start, zero.table))
# slope, held, not moved
def three(model, opt, scaler=None):
    held = {id(p) for g in opt.param_groups for p in g["params"]}; old = [(p, p.grad, p.detach().clone()) for p in model.parameters()]
    scaler.step(opt) if scaler else opt.step()
    return [(None if g is None else round(g.abs().max().item(), 4), id(p) in held, not p.equal(q)) for p, g, q in old]
torch.manual_seed(0)
def layer(): m = nn.Linear(2, 1); return m
m = layer(); opt = torch.optim.AdamW(m.parameters(), lr=0.0); m(torch.ones(1, 2)).sum().backward(); say("step size 0", three(m, opt))
m = layer(); opt = torch.optim.AdamW(m.parameters()); s = torch.amp.GradScaler("cpu"); s.scale(m(torch.full((1, 2), 1e38)).sum()).backward(); s.unscale_(opt); say("a scaler that skips", three(m, opt, s))
m = layer(); m.bias.requires_grad_(False); opt = torch.optim.AdamW(m.parameters()); m(torch.ones(1, 2)).sum().backward(); say("a frozen bias", three(m, opt))
# learns worse: the largest slope before backward()
cfg = GPTConfig(); x, y = get_batch(cfg, 0)
for how in ("never cleared", "set_to_none=False", "zero_grad()"):
    model = make_model(cfg); opt = torch.optim.AdamW(model.parameters(), lr=6e-4)
    for step in range(2):
        seen = [(n, p.grad.abs().max().item()) for n, p in model.named_parameters() if p.grad is not None]
        say(f"{how}, step {step + 1}", len(seen), "names, largest", round(max([v for n, v in seen], default=0), 4))
        model(x, y)[1].backward(); opt.step()
        if how == "zero_grad()": opt.zero_grad()
        if how == "set_to_none=False": opt.zero_grad(set_to_none=False)
# nan
for name, f in (("p.log().mean(), p < 0", lambda p: p.log()), ("p / p at 0", lambda p: p / p)):
    p = torch.tensor([-1., 2.] if "log" in name else [0., 2.], requires_grad=True)
    with warnings.catch_warnings(), torch.autograd.set_detect_anomaly(True), contextlib.redirect_stderr(io.StringIO()):
        warnings.simplefilter("ignore"); t = f(p)
        try: t.mean().backward(); r = "the mode names nothing"
        except RuntimeError as e: r = str(e)[:62]
    say(name, r, "| goes in:", p.isfinite().all().item(), "comes out:", t.isfinite().all().item())
for lr in (0.6, 60.0, 6e6, 6e18):
    model = make_model(cfg); opt = torch.optim.AdamW(model.parameters(), lr=lr); L = []
    for step in range(5): x, y = get_batch(cfg, step); l = model(x, y)[1]; l.backward(); opt.step(); opt.zero_grad(); L.append(round(l.item(), 2))
    say(f"the small GPT with step size {lr}", L, "parameters finite:", all(p.isfinite().all().item() for p in model.parameters()))
