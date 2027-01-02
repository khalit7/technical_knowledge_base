"""magpie_graph.py (lesson 12): attribution graphs on magpie with its transcoders (graph.py's core).

record_magpie(model, tokens)  the recorded run the local replacement model freezes.
weights_magpie(model)         magpie's weights in graph.Replacement's format.
tcs_magpie(tcs, cx, cy)       the six transcoders in graph.Replacement's format."""
import os, sys
import torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from common import mlp_in, NL  # noqa: E402
from graph import Replacement  # noqa: E402


@torch.no_grad()
def record_magpie(model, tokens):
    names = []
    for l in range(NL):
        names += [f"blocks.{l}.ln1.hook_scale", f"blocks.{l}.attn.hook_pattern", f"blocks.{l}.ln2.hook_scale",
                  f"blocks.{l}.ln2.hook_normalized", f"blocks.{l}.hook_mlp_out", f"blocks.{l}.hook_resid_post"]
    names += ["ln_final.hook_scale", "hook_embed", "hook_pos_embed"]
    cache = {}
    def keep(t, hook): cache[hook.name] = t.detach().float().clone(); return t
    tt = torch.as_tensor([tokens])
    with model.hooks(fwd_hooks=[(n, keep) for n in names]): logits = model(tt)
    rec = dict(emb=(cache["hook_embed"] + cache["hook_pos_embed"])[0], layers=[], lnf_s=cache["ln_final.hook_scale"][0],
               logits=logits[0, -1].float(), tokens=list(tokens))
    for l in range(NL):
        rec["layers"].append(dict(ln1_s=cache[f"blocks.{l}.ln1.hook_scale"][0], pattern=cache[f"blocks.{l}.attn.hook_pattern"][0],
                                  ln2_s=cache[f"blocks.{l}.ln2.hook_scale"][0],
                                  mlp_in=mlp_in(model, l, cache[f"blocks.{l}.ln2.hook_normalized"][0]),
                                  mlp_out=cache[f"blocks.{l}.hook_mlp_out"][0]))
    rec["resid_last"] = cache[f"blocks.{NL - 1}.hook_resid_post"][0]
    return rec


def weights_magpie(model):
    W = dict(norm="layer", blocks=[], lnf_w=model.ln_final.w.detach(), lnf_b=model.ln_final.b.detach(),
             W_U=model.unembed.W_U.detach(), b_U=model.unembed.b_U.detach())
    for b in model.blocks:
        W["blocks"].append(dict(ln1_w=b.ln1.w.detach(), ln1_b=b.ln1.b.detach(), W_V=b.attn.W_V.detach(), b_V=b.attn.b_V.detach(),
                                W_O=b.attn.W_O.detach(), b_O=b.attn.b_O.detach(), ln2_w=b.ln2.w.detach(), ln2_b=b.ln2.b.detach()))
    return W


def tcs_magpie(tcs, cx, cy):
    return [(t.W_enc.detach(), t.b_enc.detach(), t.b_pre.detach(), t.W_dec.detach(), t.b_dec.detach(), cx[l], cy[l], f"topk:{t.k}")
            for l, t in enumerate(tcs)]


def replacement(model, tcs, cx, cy, tokens):
    return Replacement(record_magpie(model, tokens), weights_magpie(model), tcs_magpie(tcs, cx, cy))
