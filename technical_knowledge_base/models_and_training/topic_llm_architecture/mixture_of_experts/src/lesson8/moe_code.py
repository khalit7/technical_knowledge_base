"""moe_code.py: the lesson's MoE layer in PyTorch (section 2), run on the toy (experts of one ReLU unit) to check it gives the numbers worked
by hand, and on random inputs against the architecture topic's tiny_gpt.MoE (softmax over all, renormalised over the chosen) with the same
weights. -> out/moe_code.json"""
import json, os, sys
import torch, torch.nn as nn, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C  # noqa: F401  (puts the architecture topic's tiny_gpt on the path)
from tiny_gpt import MoE as TinyMoE, GPTConfig


class FFN(nn.Module):                                      # lesson 3's layer: widen, bend, narrow
    def __init__(self, D, hidden, act=lambda h: F.gelu(h, approximate="tanh")):
        super().__init__(); self.up = nn.Linear(D, hidden, bias=False); self.down = nn.Linear(hidden, D, bias=False); self.act = act
    def forward(self, x): return self.down(self.act(self.up(x)))


class MoE(nn.Module):                                      # the code printed on the page, lines 1 to 17
    def __init__(self, D, E, k, hidden, act=lambda h: F.gelu(h, approximate="tanh")):
        super().__init__()
        self.router = nn.Linear(D, E, bias=False)            # one row per expert
        self.experts = nn.ModuleList(FFN(D, hidden, act) for _ in range(E))
        self.k = k
    def forward(self, x):                                    # x: (N, D), one row per token
        s = self.router(x)                                   # (N, E): every expert's score
        top_s, top_i = s.topk(self.k, dim=-1)                # (N, k): the k best, and which they are
        g = top_s.softmax(dim=-1)                            # (N, k): the gate weights
        y = torch.zeros_like(x)
        for e, expert in enumerate(self.experts):
            tok, slot = (top_i == e).nonzero(as_tuple=True)  # the tokens that chose expert e
            if len(tok):
                y[tok] += g[tok, slot, None] * expert(x[tok])
        return y


out = {}
toy = MoE(2, 4, 2, 1, act=F.relu)
with torch.no_grad():
    toy.router.weight.copy_(torch.tensor([[1., -1], [-1, 1], [0.5, 0], [0, 0.5]]))
    for e, (k, v) in enumerate([((1, -1), (0.5, 0)), ((-1, 1), (0, 0.5)), ((1, 0), (0, 0.5)), ((0, 1), (0.5, 0))]):
        toy.experts[e].up.weight.copy_(torch.tensor([k], dtype=torch.float)); toy.experts[e].down.weight.copy_(torch.tensor([v], dtype=torch.float).T)
    x = torch.tensor([[2.575, 0.18], [0.0, 4.0]])
    out["toy"] = {"the": [round(v, 4) for v in toy(x)[0].tolist()], "dog": [round(v, 4) for v in toy(x)[1].tolist()]}
# against tiny_gpt.MoE with the same weights (wren's sizes, 8 experts of 512, top 2)
torch.manual_seed(0)
cfg = GPTConfig(d_model=256, n_layer=1, n_head=8, n_experts=8, top_k=2, moe_hidden=512, balance="none")
ref = TinyMoE(cfg).eval(); mine = MoE(256, 8, 2, 512)
with torch.no_grad():
    mine.router.weight.copy_(ref.router.weight)
    for a, b in zip(mine.experts, ref.experts): a.up.weight.copy_(b.up.weight); a.down.weight.copy_(b.down.weight)
    xr = torch.randn(1, 64, 256)
    d = (mine(xr[0]) - ref(xr)[0][0]).abs().max().item()
out["max_diff_vs_tiny_gpt"] = d
json.dump(out, open(os.path.join(H, "out/moe_code.json"), "w"), indent=1); print(out)
