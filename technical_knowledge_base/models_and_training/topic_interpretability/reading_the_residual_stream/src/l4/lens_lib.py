"""lens_lib.py: the two lenses of lesson 4, and magpie's facts in tokens.

logit lens   lens_b(h) = LN_final(h) W_U + b_U          (the model's own last norm and unembedding, applied early)
tuned lens   lens_b(h) = LN_final(A_b h + c_b) W_U + b_U  (one learned affine translator per reading b)
Readings b = 0..6: 0 is the stream before block 1, b the stream after block b (lesson 0's count); at b = 6 both lenses
are the model's output (the tuned lens keeps A_6 = I, c_6 = 0).
"""
import os, sys, json, numpy as np, torch
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
L4 = os.path.expanduser("~/kb_data/interp/l4")
WORLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "world")
sys.path.insert(0, os.path.join(WORLD, "magpie"))
from tokenizers import Tokenizer
TOK = Tokenizer.from_file(os.path.join(WORLD, "magpie", "tokenizer.json"))
FACTS = json.load(open(os.path.join(IT, "magpie", "facts.json")))
TOWNS = FACTS["towns"]; COUNTRIES = [c["name"] for c in FACTS["countries"]]
def first(w): return TOK.encode(" " + w).ids[0]
TOWN_T = np.array([first(t) for t in TOWNS]); COUNTRY_T = np.array([first(c) for c in COUNTRIES])
assert len(set(COUNTRY_T.tolist())) == 8

def ckpt(seed, step): return os.path.join(IT, "magpie", "runs", f"magpie_s{seed}", f"ckpt_{step}.pt")

class Head(torch.nn.Module):
    """LN_final and the unembedding of one magpie checkpoint, frozen."""
    def __init__(s, seed, step):
        super().__init__(); sd = torch.load(ckpt(seed, step), map_location="cpu")["model"]
        for k in ("ln_final.w", "ln_final.b", "unembed.W_U", "unembed.b_U"):
            s.register_buffer(k.replace(".", "_"), sd[k].float())
    def forward(s, h):
        h = h - h.mean(-1, keepdim=True); h = h / (h.pow(2).mean(-1, keepdim=True) + 1e-5).sqrt()
        return (h * s.ln_final_w + s.ln_final_b) @ s.unembed_W_U + s.unembed_b_U

class Tuned(torch.nn.Module):
    """One affine translator per reading 0..5, initialised to the identity (Belrose et al. 2023, section 3)."""
    def __init__(s, n=6, d=384):
        super().__init__(); s.A = torch.nn.Parameter(torch.eye(d).repeat(n, 1, 1)); s.c = torch.nn.Parameter(torch.zeros(n, d))
    def forward(s, h, b):          # h [..., d], b reading index (0..5); reading 6 is returned unchanged
        if b >= s.A.shape[0]: return h
        return h @ s.A[b].T + s.c[b]

def load_reads(seed, step):
    z = np.load(os.path.join(L4, f"read_s{seed}_{step}.npz")); return {k: z[k] for k in z.files}

def ranks_of(logits, tok):
    """1-based rank of token tok[i] in row i of logits [N, V]."""
    lg = torch.as_tensor(logits); t = torch.as_tensor(tok)
    v = lg.gather(1, t[:, None]); return ((lg > v).sum(1) + 1).numpy()

def kl_final(lf, lb):
    """KL(final || lens) per row, nats: sum p_final (log p_final - log p_lens)."""
    lpf = torch.log_softmax(torch.as_tensor(lf).float(), -1); lpb = torch.log_softmax(torch.as_tensor(lb).float(), -1)
    return (lpf.exp() * (lpf - lpb)).sum(-1).numpy()
