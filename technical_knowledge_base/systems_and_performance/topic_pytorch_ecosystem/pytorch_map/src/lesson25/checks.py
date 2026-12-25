"""Every "first check" of the page's two tables, run once on this PyTorch: does the line work, and does it tell what the page says?
CPU: python checks.py    the three lines that need a card: python checks.py cuda"""
import io, math, os, sys, tempfile
import torch, torch.nn as nn, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../src/model"))
from model import GPTConfig, get_batch, make_model
def say(what, *r): print(f"{what:34}", *r)
print("torch", torch.__version__)
if len(sys.argv) > 1:
    from torch.nn.attention import SDPBackend, sdpa_kernel
    cfg = GPTConfig(); model = make_model(cfg, "cuda"); opt = torch.optim.AdamW(model.parameters(), lr=6e-4); x, y = get_batch(cfg, 0, "cuda")
    for _ in range(2): model(x, y)[1].backward(); opt.step(); opt.zero_grad()
    torch.cuda.reset_peak_memory_stats(); model(x, y)[1].backward(); opt.step(); opt.zero_grad()
    say("max_memory_allocated", round(torch.cuda.max_memory_allocated() / 1e6, 1), "MB")
    q = torch.randn(2, 8, 64, 64, device="cuda", dtype=torch.bfloat16); rule = torch.ones(64, 64, dtype=torch.bool, device="cuda").tril()
    with sdpa_kernel(SDPBackend.FLASH_ATTENTION):
        F.scaled_dot_product_attention(q, q, q, is_causal=True); say("only flash, is_causal", "ran")
        try: F.scaled_dot_product_attention(q, q, q, attn_mask=rule)
        except RuntimeError as e: say("only flash, mask tensor", e)
    say("is_bf16_supported", torch.cuda.is_bf16_supported()); sys.exit()
cfg = GPTConfig(); model = make_model(cfg); x, y = get_batch(cfg, 0)
say("shape, dtype, device", x.shape, x.dtype, x.device)
scores, loss = model(x, y); say("first loss, ln 43", round(loss.item(), 4), round(math.log(43), 4))
loss.backward(); say("slopes by name", sum(1 for n, p in model.named_parameters() if p.grad is not None and p.grad.any()), "of", len(list(model.parameters())))
try: loss.backward()
except RuntimeError as e: say("second backward", str(e)[:58])
z = x.clone(); z[:, -1] = (z[:, -1] + 1) % 43
with torch.no_grad(): say("places that moved", ((model(x)[0] - model(z)[0]).abs().amax(dim=(0, 2)) > 1e-5).nonzero()[:, 0].tolist())
t = torch.tensor([1., 2.], requires_grad=True); part = t.exp()
with torch.autograd.set_detect_anomaly(True, check_nan=False):
    part = t.exp(); total = part.sum(); part /= 2
    try: part.sum().backward()
    except RuntimeError as e: say("in-place, named", str(e)[:75])
with torch.autograd.set_detect_anomaly(True):
    p = torch.tensor([.5, 0.], requires_grad=True); l = torch.where(p > 0, p.log(), 0.)
    try: (p * l).sum().backward()
    except RuntimeError as e: say("nan, named", str(e)[:75])
say("model.training", model.training)
with tempfile.TemporaryDirectory() as d:
    torch.save({"model": 1, "gen": 2}, d + "/run.pt"); say("keys of a checkpoint", torch.load(d + "/run.pt").keys())
say("float64", model.double()(x)[0].dtype); model.float()
r = torch._dynamo.explain(model)(x, y); say("explain", r.graph_count, "graph,", r.graph_break_count, "breaks", r.break_reasons)
g = torch.arange(6.).view(2, 3).t(); say("is_contiguous", g.is_contiguous())
row = torch.zeros(1000, 1000)[0]; say("bytes behind a slice", row.nbytes, row.untyped_storage().nbytes())
try: torch.softmax(torch.tensor([0, 1]), 0)
except RuntimeError as e: say("whole numbers", e)
print("parameters, GB", sum(p.nbytes for p in model.parameters()) / 1e9)
a = torch.arange(6.).view(2, 3); say("same storage", a.untyped_storage().data_ptr() == a.t().untyped_storage().data_ptr())
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import fully_shard
from torch.distributed.tensor import Shard, distribute_tensor
os.environ.update(MASTER_ADDR="127.0.0.1", MASTER_PORT="29533"); dist.init_process_group("gloo", rank=0, world_size=1); mesh = init_device_mesh("cpu", (1,))
say("placements", distribute_tensor(torch.ones(2, 4), mesh, [Shard(1)]).placements)
layer = nn.Linear(4, 2); opt = torch.optim.AdamW(layer.parameters()); fully_shard(layer, mesh=mesh); layer(torch.ones(1, 4)).sum().backward()
say("optimiser made before the split", [p.grad is None for p in opt.param_groups[0]["params"]]); dist.destroy_process_group()
broken = make_model(cfg)
class Alarm(nn.Module):
    def forward(self, x):
        if x.isnan().any(): raise ValueError
        return x
broken.blocks.append(Alarm()); broken.compile(fullgraph=True)
try: broken(x, y)
except Exception as e: say("fullgraph=True", type(e).__name__, str(e).split(chr(10))[0])
