"""gate_dist.py: how the trained gates' forget factors spread (CPU, 100 held-out windows, the three gated wren runs).
Adapted from the round 4 expert check. Weights from ~/kb_data/llm_architecture/l9/ (kept outside the repo).  -> out/gate_dist.json"""
import json, os, sys, numpy as np, torch, torch.nn.functional as F
torch.set_num_threads(4); torch.manual_seed(0)
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import train_wren9 as T; C = T.C
va = C.load_bin("val"); x = torch.from_numpy(np.stack([va[i * 256:i * 256 + 256].astype(np.int64) for i in range(100)]))
out = {}
for s in range(3):
    m, _ = T.build("gate", s); m.load_state_dict(torch.load(os.path.expanduser(f"~/kb_data/llm_architecture/l9/gate_s{s}.pt"), map_location="cpu")); m.eval()
    vals = []; hs = [b.mix.g.register_forward_hook(lambda mod, i, o: vals.append(torch.exp(-F.softplus(o.float())))) for b in m.blocks]
    with torch.no_grad(): m(x)
    a = torch.stack(vals); eot = x == C.EOT; ne = a[:, ~eot]; flat = ne.flatten()   # (layers, tokens, heads) away from the start token
    q = torch.quantile(flat[torch.randperm(len(flat))[:1_000_000]], torch.tensor([.05, .25, .5, .75, .95]))
    ph = ne.mean(1)
    out[f"gate_s{s}"] = dict(mean=round(flat.mean().item(), 3), quantiles=[round(v, 3) for v in q.tolist()], share_above_095=round((flat > 0.95).float().mean().item(), 3),
                            share_below_05=round((flat < 0.5).float().mean().item(), 3), head_mean_min=round(ph.min().item(), 3), head_mean_max=round(ph.max().item(), 3),
                            heads_above_095=int((ph > 0.95).sum()), heads=ph.numel())
json.dump(out, open(os.path.join(H, "out/gate_dist.json"), "w"), indent=1); print(out)
