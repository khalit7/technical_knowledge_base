# Saved-activation bytes of big's block shape (width 3,072, 24 heads) at 8 windows x 256 tokens under bf16 autocast:
# one layer against two gives the per-layer slope; extrapolated to big's 20 layers. CPU, no GPU.
# Adapted from the lesson-5 expert review's script (round 6). usage: python big_act.py  (writes out/big_act.json)
import os, sys, json, torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C  # noqa: E402

def saved(nl):
    torch.manual_seed(0)
    m = C.GPT(C.GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, d_model=3072, n_layer=nl, n_head=24))
    x = torch.randint(0, 4096, (8, C.CTX + 1))
    seen = {}
    def pack(t):
        seen[t.untyped_storage().data_ptr()] = t.untyped_storage().nbytes(); return t
    with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t):
        with torch.autocast("cpu", dtype=torch.bfloat16):
            m(x[:, :-1], x[:, 1:])
    params = {p.untyped_storage().data_ptr() for p in m.parameters()}
    return sum(n for s, n in seen.items() if s not in params) / 1e9

a, b = saved(1), saved(2)
out = {"one_layer_GB": round(a, 3), "two_layers_GB": round(b, 3), "per_layer_GB": round(b - a, 3),
       "twenty_layers_GB": round(a + 19 * (b - a), 2)}
json.dump(out, open(os.path.join(HERE, "out/big_act.json"), "w"), indent=1); print(out)
