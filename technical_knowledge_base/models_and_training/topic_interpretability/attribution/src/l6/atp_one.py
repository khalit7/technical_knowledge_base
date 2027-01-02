"""atp_one.py: attribution patching for one pair, as printed on the page (section 2's code aside); run it to check that it
gives the same estimates as l6_atp.py. Seed 0, Wade Vesrow (clean) and Madge Taffiss (corrupted), denoising.
Usage: $IT_WORLD/venv/bin/python atp_one.py  (CPU, seconds)."""
import json, os, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "..", "..", "src", "world", "magpie"); sys.path.insert(0, WORLD)
from model import load  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json")); enc = lambda s: T.encode(s).ids
magpie = load(f"{IT}/magpie/runs/magpie_s0/ckpt_7539.pt"); magpie.requires_grad_(False)
clean = [0] + enc("Wade Vesrow lives in the town of"); corrupted = [0] + enc("Madge Taffiss lives in the town of")
wimden, pluffden = enc(" Wimden"), enc(" Pluffden"); n = len(clean)
# --- as printed on the page ---
names = [f"blocks.{b}.attn.hook_z" for b in range(6)] + [f"blocks.{b}.hook_mlp_out" for b in range(6)]
_, cache = magpie.run_with_cache(torch.tensor([clean]))            # forward 1: keep the clean values
est = {}
for town, sign in ((wimden, +1), (pluffden, -1)):                  # M = log P(Wimden) - log P(Pluffden)
    acts = {}
    def keep(x, hook):
        x = x.clone(); x.retain_grad(); acts[hook.name] = x; return x
    emb = magpie.embed.W_E[torch.tensor([corrupted + town[:-1]])].requires_grad_(True)
    lp = magpie.run_with_hooks(torch.tensor([corrupted + town[:-1]]),      # forward 2 and 3: the corrupted run
                               fwd_hooks=[("hook_embed", lambda x, hook: emb)] + [(h, keep) for h in names]).log_softmax(-1)
    sum(lp[0, n - 1 + j, t] for j, t in enumerate(town)).backward()         # backward: d log P(town) / d every vector
    for h in names:                                                          # (clean - corrupted) . gradient, per node
        e = ((cache[h][0, :n] - acts[h][0, :n].detach()) * acts[h].grad[0, :n]).sum(-1)
        est[h] = est.get(h, 0) + sign * e
# --- end ---
z = torch.stack([est[f"blocks.{b}.attn.hook_z"] for b in range(6)])          # [block, position, head]
b, t, hd = [int(v) for v in torch.unravel_index(z.abs().argmax(), z.shape)]
out = dict(top_block=b + 1, top_head=hd + 1, pos=t, estimate=round(float(z[b, t, hd]), 4),
           mlp1_last_piece=round(float(est["blocks.0.hook_mlp_out"][5]), 4))
print(out); json.dump(out, open(os.path.join(HERE, "out", "atp_one.json"), "w"))
