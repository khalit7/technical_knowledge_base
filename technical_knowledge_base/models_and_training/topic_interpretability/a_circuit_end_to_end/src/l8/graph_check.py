"""graph_check.py: checks of graph.py on magpie seed 0 (CPU): the edge forward with every edge kept equals the plain forward;
with every edge removed it equals the corrupted run; an EAP score against the true effect of removing that one edge; edge counts."""
import os, sys, json, torch
os.environ.setdefault("OMP_NUM_THREADS", "8"); torch.set_num_threads(8)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cm import CM
from graph import Graph
import data
P, names = data.magpie_prompts(); P = P[:40]
m = CM.magpie(0, dev="cpu"); G = Graph(m)
pad = max(len(p["ids"]) for p in P)
tok = torch.tensor([p["ids"] + [0] * (pad - len(p["ids"])) for p in P]); abc = torch.tensor([p["ids_abc"] + [0] * (pad - len(p["ids"])) for p in P])
end = torch.tensor([p["END"] for p in P]); io = torch.tensor([p["io_tok"] for p in P]); st = torch.tensor([p["s_tok"] for p in P])
res = dict(edges_magpie=G.n_edges, senders=G.S, receivers=G.R)
with torch.no_grad():
    a, clean, _ = G.forward(tok, end); b = m.run(tok, end=end)["logits"]; res["keep_all_vs_plain"] = (a - b).abs().max().item()
    c, corr, _ = G.forward(abc, end); corr = torch.stack(corr); clean = torch.stack(clean)
    z = G.forward(tok, end, corr, torch.zeros(G.R, G.S), 0, clean)[0]; res["remove_all_vs_corrupted"] = (z - c).abs().max().item()
sc, ld = G.eap(tok, abc, end, io, st)
r = torch.arange(len(P))
def LD(lg): return (lg[r, io] - lg[r, st]).mean().item()
pairs = []
flat = sc.abs().flatten(); top = flat.topk(8).indices.tolist() + torch.randperm(flat.numel())[:200].tolist()
for k in top:
    rr, ss = divmod(k, G.S)
    if not G.valid[rr, ss]: continue
    keep = G.valid.float().clone(); keep[rr, ss] = 0
    with torch.no_grad(): true = LD(G.forward(tok, end, corr, keep, 0, clean)[0]) - ld
    pairs.append((G.sender_name(ss), G.receiver_name(rr), float(sc[rr, ss]), true))
    if len(pairs) >= 40: break
res["eap_vs_true_first8"] = pairs[:8]
x = torch.tensor([p[2] for p in pairs]); y = torch.tensor([p[3] for p in pairs])
res["corr_eap_true"] = torch.corrcoef(torch.stack([x, y]))[0, 1].item()
print(json.dumps(res, indent=1))
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "graph_check.json"), "w"), indent=1)
