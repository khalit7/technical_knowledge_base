"""wren_tokens.py: where do the wren models without feed-forward layers lose? -> out/wren_tokens.json.
Per-token loss on the first 2,000 held-out windows (512,000 predicted tokens), for base, noffn and attn18 (3 seeds each), split by a rule
fixed before looking: is the token to be guessed already in the window before it ("in context": attention could copy it) or not ("new")?
And a second split: is it the rest of a word (a piece with no leading space, after a piece that is a letter run), or the start of one?
Also the five likeliest next words for a few fixed prompts.
sh ../../../src/lesson0/gpu1.sh arch-l3 <llm_training venv>/bin/python wren_tokens.py   (about a minute)"""
import json, os, sys, torch, numpy as np, torch.nn as nn, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
from tiny_gpt import GPT, GPTConfig
sys.argv = [sys.argv[0], "base", "0"]
torch.set_grad_enabled(False); torch.set_num_threads(4); C.set_deterministic(); dev = "cuda"
BIG = os.path.expanduser("~/kb_data/llm_architecture/l3")
class Zero(nn.Module):
    def forward(self, x): return torch.zeros_like(x)
def build(v):
    cfg = GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **dict(C.LADDER["wren"], n_layer=18 if v == "attn18" else 6)); m = GPT(cfg)
    if v != "base":
        for b in m.blocks: b.ffn = Zero(); b.n2 = nn.Identity()
    return m
va = C.load_bin("val"); N = 2000
X = torch.from_numpy(np.stack([va[i * 256:i * 256 + 257].astype(np.int64) for i in range(N)]))
inp, tgt = X[:, :-1], X[:, 1:]
# categories, from the token ids only
seen = torch.zeros_like(tgt, dtype=torch.bool)
for j in range(256):
    seen[:, j] = (inp[:, :j + 1] == tgt[:, j:j + 1]).any(1)
txt = {i: C.decode([i]) for i in range(4096)}
cont_tok = torch.tensor([1 if (t[:1].isalpha()) else 0 for t in (txt[i] for i in range(4096))] + [0] * 64, dtype=torch.bool)
alpha_end = torch.tensor([1 if (t[-1:].isalpha()) else 0 for t in (txt[i] for i in range(4096))] + [0] * 64, dtype=torch.bool)
rest = cont_tok[tgt] & alpha_end[inp]          # a piece that starts with a letter (no space) right after a piece ending in a letter
cats = dict(all=torch.ones_like(seen), in_context=seen, new=~seen, rest_of_word=rest, word_start=~rest)
out = dict(n_tokens=int(tgt.numel()), share={k: round(float(v.float().mean()), 4) for k, v in cats.items()}, runs={})
PROMPTS = ["The dog wanted the bone, so Tim threw the", "Once upon a time, there was a little girl named Lily. She loved to play with her", "The sun was hot, so they went to the beach to swim in the", "Tom was sad. His mom gave him a big"]
for v in ("base", "noffn", "attn18"):
    for s in (0, 1, 2):
        m = build(v); m.load_state_dict(torch.load(os.path.join(BIG, f"{v}_s{s}.pt"), map_location="cpu")); m = m.to(dev).eval()
        L = []
        for b0 in range(0, N, 250):
            with torch.autocast("cuda", dtype=torch.bfloat16):
                lg = m(inp[b0:b0 + 250].to(dev))[0]
            L.append(F.cross_entropy(lg.float().reshape(-1, C.VOCAB), tgt[b0:b0 + 250].reshape(-1).to(dev), reduction="none").view(-1, 256).cpu())
        L = torch.cat(L)
        r = {k: round(float(L[c].mean()), 4) for k, c in cats.items()}
        r["prompts"] = {}
        for p in PROMPTS:
            ids = [C.EOT] + C.encode(p); q = m(torch.tensor([ids], device=dev))[0][0, -1].float().softmax(-1); t = q.topk(5)
            r["prompts"][p] = [[txt.get(int(i), str(int(i))), round(float(x), 4)] for x, i in zip(*t)]
        out["runs"][f"{v}_s{s}"] = r; print(v, s, {k: r[k] for k in cats}, flush=True)
json.dump(out, open(os.path.join(H, "out/wren_tokens.json"), "w"), indent=1)
