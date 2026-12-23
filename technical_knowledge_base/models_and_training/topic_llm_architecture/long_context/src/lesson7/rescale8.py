"""rescale8.py: do the models trained at 1,024 with a rule at s = 4 lose their new wall if read at s = 8? (section 4)
  python rescale8.py   ->  out/rescale8.json
On the same 128 windows of 2,048 held-out tokens as wren_past.py (so the rows join the post-training table), seeds 0, 1, 2:
  linear4_read8, yarn4_read8   the interpolation and YaRN runs continued at 1,024 with s = 4, read with s = 8 (the factor
                               matched to the 2,048 being read; YaRN's original length stays 256);
  none_yarn2, none_ntk2        a fairer control: plain RoPE continued at 1,024, read with YaRN or NTK-aware at s = 2
                               (original length 1,024).
Loss averaged over the windows, then by range of places. CPU, 4 threads, nice 15, about ten minutes."""
import json, os, sys
import numpy as np, torch, torch.nn.functional as F
torch.set_num_threads(4)
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from tiny_gpt import GPT, GPTConfig
BIG = os.path.expanduser("~/kb_data/llm_architecture/l7")
T, NW = 2048, 128
RANGES = [(0, 256), (256, 512), (512, 1024), (1024, 2048)]
va = C.load_bin("val")
X = torch.from_numpy(np.stack([va[i * T:i * T + T + 1].astype(np.int64) for i in range(NW)]))
RUNS = {"linear4_read8": ("cont_rope_s{s}_c1024_linear4", {"type": "linear", "factor": 8}),
        "yarn4_read8": ("cont_rope_s{s}_c1024_yarn4", {"type": "yarn", "factor": 8, "orig_ctx": 256}),
        "none_yarn2": ("cont_rope_s{s}_c1024_none", {"type": "yarn", "factor": 2, "orig_ctx": 1024}),
        "none_ntk2": ("cont_rope_s{s}_c1024_none", {"type": "ntk", "factor": 2})}


@torch.no_grad()
def run(name, rule):
    m = GPT(GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, pos="rope", rope_scaling=rule, **C.LADDER["wren"]))
    m.load_state_dict(torch.load(os.path.join(BIG, name + ".pt"), map_location="cpu")); m.eval()
    tot = torch.zeros(T, dtype=torch.float64)
    for b in range(0, NW, 4):
        xy = X[b:b + 4]; lg = m(xy[:, :-1])[0]
        tot += F.cross_entropy(lg.reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1), reduction="none").view(-1, T).sum(0).double()
    per = (tot / NW).numpy()
    return {f"{a}-{b - 1}": round(float(per[a:b].mean()), 4) for a, b in RANGES}


out = {}
for s in range(3):
    for k, (nm, rule) in RUNS.items():
        out[f"s{s}_{k}"] = r = run(nm.format(s=s), rule); print(s, k, r, flush=True)
json.dump(out, open(os.path.join(H, "out/rescale8.json"), "w"), indent=1)
