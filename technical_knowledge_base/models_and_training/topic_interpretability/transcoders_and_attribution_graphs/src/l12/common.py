"""common.py (lesson 12): loading magpie and its transcoders, the fact prompts, and scoring a whole answer.

Blocks are counted from 0 in code (TransformerLens names: blocks.3 is block 4 in the lesson's prose)."""
import os, sys
import torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import magpie_data as MD  # noqa: E402
sys.path.insert(0, MD.WORLD)
from model import load  # noqa: E402
from tc import Transcoder  # noqa: E402
TCDIR = os.path.expanduser("~/kb_data/interp/l12/tc")
NL = 6


def magpie(seed, step=7539, dev="cpu"):
    m = load(os.path.join(MD.IT, "magpie", "runs", f"magpie_s{seed}", f"ckpt_{step}.pt"), dev)
    for p in m.parameters(): p.requires_grad_(False)
    return m


def tc_path(tag, seed, step): return os.path.join(TCDIR, f"{tag}_s{seed}_st{step}.pt")


def load_tcs(tag, seed, step, dev="cpu"):
    """-> list of 6 Transcoders (float32) and their scales (cx[l], cy[l]): the transcoder of layer l reads x / cx and its
    output times cy stands in for the MLP's output."""
    ck = torch.load(tc_path(tag, seed, step), map_location="cpu")
    out = []
    for l in range(NL):
        cf = ck["cfg"]; t = Transcoder(cf["d"], cf["d"], cf["n"], k=cf["k"])
        t.load_state_dict({k: v.float() for k, v in ck["state"][l].items()}); out.append(t.to(dev).eval())
    return out, ck["cx"], ck["cy"], ck


def mlp_in(model, l, normalized):
    b = model.blocks[l].ln2
    return normalized * b.w + b.b


def country_prompt(p):
    """the trained question form (template 7) without its answer: <|endoftext|> Q: Which country does <name> live in? A:"""
    return [0] + MD.T.encode(f"Q: Which country does {p['name']} live in? A:").ids


def town_prompt(p, template=0):
    tp = MD.F["templates"]["town"][template]
    return [0] + MD.T.encode(tp.split("{a}")[0].replace("{p}", p["name"]).rstrip()).ids


CAND_C = [MD.T.encode(" " + c).ids for c in MD.COUNTRIES]
CAND_T = [MD.T.encode(" " + t).ids for t in MD.TOWNS]


@torch.no_grad()
def whole_answer_scores(model, prompt, cands, hooks=(), dev="cpu"):
    """summed log-probability of every candidate continuation (all its pieces, teacher-forced) -> tensor [len(cands)]."""
    seqs = [prompt + c for c in cands]; L = max(len(s) for s in seqs)
    tt = torch.zeros(len(seqs), L, dtype=torch.long, device=dev)
    for i, s in enumerate(seqs): tt[i, :len(s)] = torch.tensor(s)
    with model.hooks(fwd_hooks=list(hooks)): lp = model(tt, fast=True).float().log_softmax(-1)
    sc = torch.zeros(len(cands), device=dev)
    for i, c in enumerate(cands):
        for j, t in enumerate(c): sc[i] += lp[i, len(prompt) - 1 + j, t]
    return sc
