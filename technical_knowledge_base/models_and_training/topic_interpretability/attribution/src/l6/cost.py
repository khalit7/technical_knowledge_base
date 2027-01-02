"""cost.py: what the two ways cost on one pair (Wade Vesrow and Madge Taffiss, seed 0, denoising), on the CPU, 4 threads.
Exact: one forward pass per node (every head's output and every block's feed-forward output at every prompt position) per
answer town (the two towns are teacher-forced separately), run one at a time as a plain loop would.
AtP: one forward pass of the clean run (to keep its values), then for each answer town one forward and one backward pass
of the corrupted run; the estimate for every node is then a dot product.
Times are rough (a shared machine; median of 3 repeats). Writes out/cost.json."""
import json, os, sys, time, statistics
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "..", "..", "src", "world", "magpie"); sys.path.insert(0, WORLD)
from model import load  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402
torch.set_num_threads(4)
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json"))); TPL = dict(F["templates"])["town"][0]
byid = {p["id"]: p for p in F["people"]}
def enc(s): return T.encode(s).ids
def prompt(p): return [0] + enc(TPL.split("{a}")[0].rstrip().format(p=p["name"])), enc(" " + p["town"])
M = load(f"{IT}/magpie/runs/magpie_s0/ckpt_7539.pt"); M.requires_grad_(False)
qc, ac = prompt(byid[3]); qr, ar = prompt(byid[15]); n = len(qc); L, H = 6, 6
nodes = [(f"blocks.{l}.attn.hook_z", t, h) for l in range(L) for t in range(n) for h in range(H)] + [(f"blocks.{l}.hook_mlp_out", t, None) for l in range(L) for t in range(n)]


def exact():
    _, cc = M.run_with_cache(torch.tensor([qc])); k = 1
    for ans in (ac, ar):
        ids = torch.tensor([qr + ans[:-1]])
        for hk, t, h in nodes:
            def put(x, hook, t=t, h=h, hk=hk):
                if h is None: x[:, t] = cc[hk][0, t]
                else: x[:, t, h] = cc[hk][0, t, h]
                return x
            with torch.no_grad(): M.run_with_hooks(ids, fwd_hooks=[(hk, put)])
            k += 1
    return k


def atp():
    with torch.no_grad(): _, cc = M.run_with_cache(torch.tensor([qc]))
    names = sorted({hk for hk, _, _ in nodes}); k = 1; est = None
    for ans in (ac, ar):
        acts = {}
        def cap(x, hook): y = x.clone(); y.retain_grad(); acts[hook.name] = y; return y
        emb = M.embed.W_E[torch.tensor([qr + ans[:-1]])].clone().requires_grad_(True)
        with torch.enable_grad():
            lg = M.run_with_hooks(torch.tensor([qr + ans[:-1]]), fwd_hooks=[("hook_embed", lambda x, hook: emb)] + [(nm_, cap) for nm_ in names])
            lp = lg.log_softmax(-1); s = sum(lp[0, n - 1 + j, a] for j, a in enumerate(ans)); s.backward()
        e = {nm_: ((cc[nm_][0, :n] - acts[nm_][0, :n].detach()) * acts[nm_].grad[0, :n]).sum(-1) for nm_ in names}
        est = e if est is None else {k_: est[k_] - e[k_] for k_ in e}
        k += 1
    return k


r = {}
for name, fn in (("exact", exact), ("atp", atp)):
    ts = []
    for _ in range(3):
        t0 = time.perf_counter(); passes = fn(); ts.append(time.perf_counter() - t0)
    r[name] = dict(seconds=round(statistics.median(ts), 3), forward_passes=passes, backward_passes=(2 if name == "atp" else 0))
r["nodes"] = len(nodes); r["n_positions"] = n
print(r)
json.dump(r, open(os.path.join(HERE, "out", "cost.json"), "w"), indent=1)
