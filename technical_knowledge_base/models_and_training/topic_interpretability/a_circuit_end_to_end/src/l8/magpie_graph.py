"""magpie_graph.py: ACDC (graph.py) on magpie, half B of the world's indirect-object prompts, one tau per run, CPU.
  python magpie_graph.py <seed> <tau> ...   writes out/magpie_acdc_s<seed>.json (heads kept, edges, KL, tests, seconds)
The heads ACDC keeps are compared with the circuit the path-patching chain found on half A (out/magpie_s<seed>.json)."""
import json, os, random, sys, time
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[_v] = "8"
import torch
torch.set_num_threads(8)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cm import CM
from graph import Graph
import data, circ
OUT = os.path.join(HERE, "out")
seed = int(sys.argv[1]); taus = [float(x) for x in sys.argv[2:]]
P, names = data.magpie_prompts(); M = json.load(open(os.path.join(OUT, f"magpie_s{seed}.json")))
B = [P[i] for i in M["half_B"]]; D = M["discover"]
ours = sorted({h for c in circ.CPOS for h in D.get(c, [])})
m = CM.magpie(seed, dev="cpu"); G = Graph(m); pad = max(len(p["ids"]) for p in B)
tok = torch.tensor([p["ids"] + [0] * (pad - len(p["ids"])) for p in B]); abc = torch.tensor([p["ids_abc"] + [0] * (pad - len(p["ids"])) for p in B])
end = torch.tensor([p["END"] for p in B])
fn = os.path.join(OUT, f"magpie_acdc_s{seed}.json"); res = json.load(open(fn)) if os.path.exists(fn) else {}
for tau in taus:
    r = G.acdc(tok, abc, end, tau)
    hs = [f"{l}.{h}" for l, h in G.heads_in(r["keep"])]
    res[f"{tau:g}"] = dict(edges=int(r["keep"].sum()), heads=hs, tp=len([h for h in hs if h in ours]), fp=len([h for h in hs if h not in ours]),
                           kl=r["kl"], tests=r["tests"], seconds=r["seconds"], ours=ours)
    print(tau, res[f"{tau:g}"], flush=True)
    json.dump(res, open(fn, "w"), indent=1)
