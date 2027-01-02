"""labels.py (lesson 12): what each transcoder latent stands for, by lesson 10's known-answer check.

  python labels.py TAG SEED STEP      -> ~/kb_data/interp/l12/out_raw/labels_<TAG>_s<SEED>_st<STEP>.json (about 1 MB each: kept
                                         out of the repository; analyze.py reads it from there)
For each layer's transcoder, every latent is scored on lesson 10's held-out text (magpie_data.known_answer: the two wordings magpie
never trained on, plus TinyStories validation contexts), exactly as lesson 10 scored autoencoder latents (known_l10.score):
for each concept (48 towns, 8 countries, 8 "a town of country c", any town, any country, shared last pieces), the latent with the
best F1 on the fit half, then its precision P and recall R on the test half. A latent IS LABELLED with a concept when P >= 0.8 and
R >= 0.8 on the test half (fitted on one half, tested on the other). The transcoder reads the MLP's input, so "fires" = above 0 there.
Also per latent: its direct output (its decoder row times cy, times the final LayerNorm's weight, through the unembedding): the five
tokens it pushes up most, a reading of what it writes (the final LayerNorm's divisor left out: a positive number per position)."""
import json, os, sys, time
import torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from common import MD, magpie, load_tcs, mlp_in, NL  # noqa: E402
import known_l10 as KE  # noqa: E402


class Wrap:
    def __init__(s, t, cx): s.t, s.cx, s.n = t, cx, t.n
    def encode(s, x): return s.t.encode(x / s.cx)


@torch.no_grad()
def main(tag, seed, step):
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    if dev == "cpu": torch.set_num_threads(8)
    m = magpie(seed, step, dev); tcs, cx, cy, _ = load_tcs(tag, seed, step, dev)
    docs = MD.known_answer(); tok_half, tok_men, men, names = KE.build(docs)
    X = [[] for _ in range(NL)]
    order = sorted(range(len(docs)), key=lambda i: len(docs[i]["ids"])); got = {}
    for b in range(0, len(order), 64):
        ix = order[b:b + 64]; L = max(len(docs[i]["ids"]) for i in ix)
        tok = torch.zeros(len(ix), L, dtype=torch.long)
        for r, i in enumerate(ix): tok[r, :len(docs[i]["ids"])] = torch.as_tensor(docs[i]["ids"])
        box = {}
        hooks = [(f"blocks.{l}.ln2.hook_normalized", lambda t, hook, l=l: box.__setitem__(l, mlp_in(m, l, t).float())) for l in range(NL)]
        with m.hooks(fwd_hooks=hooks): m(tok.to(dev), fast=True)
        for r, i in enumerate(ix): got[i] = [box[l][r, 1:len(docs[i]["ids"])] for l in range(NL)]
    res = dict(tag=tag, seed=seed, step=step, layers=[])
    for l in range(NL):
        Xl = torch.cat([got[i][l] for i in range(len(docs))])
        out, summ = KE.score(Wrap(tcs[l], cx[l]), Xl, tok_half, tok_men, men, names, dev)
        Wd = tcs[l].W_dec * cy[l] * m.ln_final.w
        top = (Wd @ m.unembed.W_U).topk(5, dim=-1).indices.cpu().tolist()
        res["layers"].append(dict(layer=l, summary=summ, concepts=out, out_top=top))
        print(l, summ, flush=True)
    raw = os.path.expanduser("~/kb_data/interp/l12/out_raw"); os.makedirs(raw, exist_ok=True)
    json.dump(res, open(os.path.join(raw, f"labels_{tag}_s{seed}_st{step}.json"), "w"))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
