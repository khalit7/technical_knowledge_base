"""wren_past.py: read the wren models of train_wren.py past their trained length, and test what a window loses.
  python wren_past.py            ->  out/wren_past.json
1. Loss by position: the first 128 windows of 2,049 tokens of TinyStories validation (2,048 inputs: eight times the trained 256),
   in order; the loss at each position averaged over the 128 windows, then over bins of 64 positions and over ranges.
   Each RoPE model is read as trained and with each stretching rule at factor 8 (linear = position interpolation, ntk, yarn).
   The continued models are read with the rule they were trained with.
2. Copying from far back: 50 or 100 common story tokens (from the 1,000 most frequent in the first 20 M training tokens) in random order,
   then the same tokens again, after the start token; loss on the second copy (from its second token) against the first. 5 seeds x 16 texts.
Runs on one GPU in bf16 autocast, about a minute."""
import json, os, sys
import numpy as np, torch, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from tiny_gpt import GPT, GPTConfig
BIG = os.path.expanduser("~/kb_data/llm_architecture/l7")
C.set_deterministic(); dev = "cuda"
T, NW, BIN = 2048, 128, 64
RULES = {"none": None, "linear8": {"type": "linear", "factor": 8}, "ntk8": {"type": "ntk", "factor": 8},
         "yarn8": {"type": "yarn", "factor": 8, "orig_ctx": 256},
         "linear4": {"type": "linear", "factor": 4}, "yarn4": {"type": "yarn", "factor": 4, "orig_ctx": 256}}
RANGES = [(0, 256), (256, 512), (512, 1024), (1024, 2048)]


def load(name, rule, window=None):
    m = GPT(GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, pos="rope", window=window, rope_scaling=RULES[rule], **C.LADDER["wren"]))
    m.load_state_dict(torch.load(os.path.join(BIG, name + ".pt"))); return m.to(dev).eval()


va = C.load_bin("val")
X = torch.from_numpy(np.stack([va[i * T:i * T + T + 1].astype(np.int64) for i in range(NW)]))


@torch.no_grad()
def by_position(m, bs=8):
    tot = torch.zeros(T, dtype=torch.float64)
    for b in range(0, NW, bs):
        xy = X[b:b + bs].to(dev)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = m(xy[:, :-1])[0]
        l = F.cross_entropy(lg.float().reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1), reduction="none").view(-1, T)
        tot += l.sum(0).double().cpu()
    per = (tot / NW).numpy()
    return dict(bins=[round(float(per[i:i + BIN].mean()), 4) for i in range(0, T, BIN)],
                ranges={f"{a}-{b - 1}": round(float(per[a:b].mean()), 4) for a, b in RANGES})


# common story tokens for the copy test
tr = C.load_bin("train")[:20_000_000]
cnt = np.bincount(np.asarray(tr, dtype=np.int64), minlength=C.VOCAB); cnt[C.EOT] = 0
common = np.argsort(-cnt)[:1000]


@torch.no_grad()
def copy_test(m, n):
    first, second = [], []
    for seed in range(5):
        g = np.random.default_rng(1000 + seed)
        A = np.stack([g.choice(common, n, replace=False) for _ in range(16)])
        ids = torch.from_numpy(np.concatenate([np.zeros((16, 1), np.int64), A, A], 1)).to(dev)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = m(ids[:, :-1])[0]
        l = F.cross_entropy(lg.float().reshape(-1, C.VOCAB), ids[:, 1:].reshape(-1), reduction="none").view(16, -1)
        # targets: l[:, j] predicts ids[:, j+1]; first copy = ids 2..n (predicted from 1..n-1), second copy = ids n+2..2n
        first.append(l[:, 1:n].mean().item()); second.append(l[:, n + 1:2 * n].mean().item())
    return dict(first=round(float(np.mean(first)), 3), second=round(float(np.mean(second)), 3))


out = {"T": T, "windows": NW, "bin": BIN, "past": {}, "copy": {}}
for seed in (0, 1, 2):
    for rule in ("none", "linear8", "ntk8", "yarn8"):
        out["past"][f"rope_s{seed}_{rule}"] = by_position(load(f"rope_s{seed}", rule))
    out["past"][f"win64_s{seed}_none"] = by_position(load(f"win64_s{seed}", "none", 64), bs=2)
    for ctx, sc in ((1024, "none"), (1024, "linear4"), (1024, "yarn4"), (256, "none")):
        nm = f"cont_rope_s{seed}_c{ctx}_{sc}"
        if os.path.exists(os.path.join(BIG, nm + ".pt")):
            out["past"][nm] = by_position(load(nm, sc))
    for nm, win in ((f"rope_s{seed}", None), (f"win64_s{seed}", 64)):
        m = load(nm, "none", win)
        out["copy"][nm] = {str(n): copy_test(m, n) for n in (50, 100)}
    print("seed", seed, "done", flush=True)
for k, v in out["past"].items():
    print(k, v["ranges"])
for k, v in out["copy"].items():
    print(k, v)
json.dump(out, open(os.path.join(H, "out/wren_past.json"), "w"), indent=1)
