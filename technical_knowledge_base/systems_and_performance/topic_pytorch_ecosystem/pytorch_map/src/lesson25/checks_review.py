"""The first checks that came in with the first review, run once on this PyTorch.
CPU: python checks_review.py    the memory path of section 2, on a card: python checks_review.py cuda"""
import io, os, sys, contextlib
import torch, torch.nn as nn, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../src/model"))
from model import GPTConfig, get_batch, make_model
def say(what, *r): print(f"{what:34}", *r)
print("torch", torch.__version__)
if len(sys.argv) > 1:
    from torch.utils.checkpoint import checkpoint
    def two_numbers(train_step):
        for _ in range(3): train_step()
        floor = torch.cuda.memory_allocated()
        torch.cuda.reset_peak_memory_stats()
        train_step()
        return round(floor / 1e6, 1), round(torch.cuda.max_memory_allocated() / 1e6, 1)
    def go(name, forward=None, opt_of=lambda p: torch.optim.AdamW(p, lr=6e-4), change=None, **cfg):
        cfg = GPTConfig(**cfg); model = make_model(cfg, "cuda"); x, y = get_batch(cfg, 0, "cuda"); opt = opt_of(model.parameters())
        if change: change(model)
        def train_step():
            (forward or (lambda m, x, y: m(x, y)[1].backward()))(model, x, y); opt.step(); opt.zero_grad()
        say(name, *two_numbers(train_step))
    def in16(model, x, y):
        with torch.autocast("cuda", dtype=torch.bfloat16):
            scores, loss = model(x, y)
        loss.backward()
    def pieces(model, x, y):
        for a, b in zip(x.chunk(4), y.chunk(4)):
            (model(a, b)[1] / 4).backward()
    def ckpt(model):
        for block in list(model.blocks)[:-1]:
            block.forward = (lambda f: lambda x: checkpoint(f, x, use_reentrant=False))(block.forward)
    go("8 windows"); go("64 windows", batch_size=64); go("64 windows, 16 bits", in16, batch_size=64)
    go("64 windows, checkpoint", change=ckpt, batch_size=64); go("64 windows, 4 pieces", pieces, batch_size=64)
    wide = dict(d_model=1024, batch_size=1); go("width 1,024, 1 window", **wide); go("the same, fused=True", opt_of=lambda p: torch.optim.AdamW(p, lr=6e-4, fused=True), **wide)
    go("the same, SGD with momentum", opt_of=lambda p: torch.optim.SGD(p, lr=.01, momentum=0.9), **wide); go("the same, 16 bits", in16, **wide)
    sys.exit()
def moved(model, opt):                             # the program in the row "the loss does not move"
    held = {id(p) for g in opt.param_groups for p in g["params"]}
    old = [p.detach().clone() for p in model.parameters()]
    slopes = [p.grad for p in model.parameters()]
    opt.step()
    for (n, p), g, q in zip(model.named_parameters(), slopes, old):
        print("   ", n, None if g is None else g.abs().max().item(), id(p) in held, not p.equal(q))
torch.manual_seed(0)
layer = nn.Linear(2, 1); opt = torch.optim.AdamW(layer.parameters()); layer(torch.ones(1, 2)).sum().backward(); say("three questions"); moved(layer, opt)
# the update as the write: two losses with a shared part, an update between the two ways back
def two(split):
    a, b = nn.Linear(2, 2), nn.Linear(2, 2); opt = torch.optim.SGD([*a.parameters(), *b.parameters()], lr=.1); h = b(a(torch.ones(1, 2))); one, other = h.sum(), h.square().sum()
    if split: one.backward(retain_graph=True); opt.step(); other.backward()
    else: (one + other).backward(); opt.step()
    return "ran"
with torch.autograd.set_detect_anomaly(True, check_nan=False), contextlib.redirect_stderr(io.StringIO()):
    try: two(True)
    except RuntimeError as e: say("the update was the write", str(e)[:75])
say("the losses added", two(False))
# nan already in forward: which line does the mode name?
import warnings
for name, f in (("log of a negative number", lambda t: t.log()), ("0 / 0", lambda t: (t - t) / (t - t))):
    p = torch.tensor([-1., 2.], requires_grad=True)
    with warnings.catch_warnings(record=True) as w, torch.autograd.set_detect_anomaly(True):
        warnings.simplefilter("always"); t = f(p); total = (t ** 2).sum()
        try: total.backward()
        except RuntimeError as e: say(name, str(e)[:60], "| in forward finite:", t.isfinite().all().item())
model = make_model(GPTConfig()); x, y = get_batch(GPTConfig(), 0)
say("slopes left before backward", [n for n, p in model.named_parameters() if p.grad is not None]); model(x, y)[1].backward()
say("the same, never cleared", len([n for n, p in model.named_parameters() if p.grad is not None]), "names")
from torch.utils.data import get_worker_info
say("get_worker_info without workers", get_worker_info())
fast = torch.compile(model, backend="eager"); torch.save({"model": fast.state_dict()}, "/dev/shm/pm_c.pt"); f = torch.load("/dev/shm/pm_c.pt"); os.remove("/dev/shm/pm_c.pt"); say("names in the file", list(f)[0], "|", list(f["model"])[0])
right = make_model(GPTConfig()); drop = nn.Dropout(.1); z = x.clone(); z[:, -1] = (z[:, -1] + 1) % 43
right.blocks.append(drop)
with torch.no_grad(): say("peeking test, train()", round((right(x)[0] - right(z)[0])[:, :-1].abs().max().item(), 3)); right.eval(); say("peeking test, eval()", (right(x)[0] - right(z)[0])[:, :-1].abs().max().item())
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import fully_shard
os.environ.update(MASTER_ADDR="127.0.0.1", MASTER_PORT="29537"); dist.init_process_group("gloo", rank=0, world_size=1); mesh = init_device_mesh("cpu", (1,))
for order in ("after", "before"):
    layer = nn.Linear(2, 1)
    if order == "before": opt = torch.optim.AdamW(layer.parameters())
    fully_shard(layer, mesh=mesh)
    if order == "after": opt = torch.optim.AdamW(layer.parameters())
    layer(torch.ones(1, 2)).sum().backward(); say(f"FSDP2, optimiser made {order}"); moved(layer, opt)
dist.destroy_process_group()
