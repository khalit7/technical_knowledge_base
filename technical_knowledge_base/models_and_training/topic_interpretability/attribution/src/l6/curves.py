"""curves.py: the straight line itself, for the page pair (Wade Vesrow, clean; Madge Taffiss, corrupted), each seed, denoising.
For a node (one head's output, or one block's feed-forward output, at one position) set it to
    a(alpha) = a_corrupted + alpha (a_clean - a_corrupted),   alpha = 0, 0.05, ..., 1   (and alpha = 0.01, "a little")
inside the corrupted run, recompute the rest, and read LD = log P(Wimden) - log P(Pluffden) (whole towns, teacher-forced).
alpha = 1 is the exact patch; the gradient at alpha = 0 gives the tangent line LD(0) + alpha * AtP.
Nodes per seed: the head with the largest exact effect on this pair (found by l6_atp.py, read from ~/kb_data/interp/l6/s<k>.pt),
block 1's feed-forward output at the name piece where its estimate misses most in this pair, block 6's feed-forward output at " of" (also with every LayerNorm
scale held at the corrupted run's values: "LN held").
Usage: python curves.py (CPU, a minute). Writes out/curves.json."""
import json, os, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "..", "..", "src", "world", "magpie"); sys.path.insert(0, WORLD); sys.path.insert(0, HERE)
from model import load  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402
from common import ld  # noqa: E402
torch.set_num_threads(4)
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world")); BIG = os.path.expanduser("~/kb_data/interp/l6")
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json"))); TPL = dict(F["templates"])["town"][0]
byid = {p["id"]: p for p in F["people"]}
def enc(s): return T.encode(s).ids
def prompt(p): return [0] + enc(TPL.split("{a}")[0].rstrip().format(p=p["name"])), enc(" " + p["town"])
ALPHAS = [0.0, 0.01] + [i / 20 for i in range(1, 21)]
SCALES = [f"blocks.{l}.ln1.hook_scale" for l in range(6)] + [f"blocks.{l}.ln2.hook_scale" for l in range(6)] + ["ln_final.hook_scale"]
out = {}
for seed in (0, 1, 2):
    M = load(f"{IT}/magpie/runs/magpie_s{seed}/ckpt_7539.pt"); M.requires_grad_(False)
    raw = torch.load(f"{BIG}/s{seed}.pt"); row = [r for r in raw["res"] if r["c"] == 3][0]
    c, r = byid[3], byid[15]; qc, ac = prompt(c); qr, ar = prompt(r); n = len(qc); nm = len(enc(c["name"]))
    R = row["denoise"]; b = float(ld(R["base"])); total = float(ld(row["clean"]) - ld(row["corr"]))
    ez = ld(R["exact_z"]) - b; l_, t_, h_ = [int(v) for v in torch.unravel_index(ez.flatten().abs().argmax(), ez.shape)]
    em = ld(R["exact_mlp"])[0, 1:1 + nm] - b; am = ld(R["atp_mlp"])[0, 1:1 + nm]
    tm = 1 + int((em - am).abs().argmax())                     # the name piece where block 1's feed-forward estimate misses most
    piece = T.decode([qc[tm]])
    nodes = {"top head": (f"blocks.{l_}.attn.hook_z", t_, h_, f"head {l_ + 1}.{h_ + 1}", ""),
             "mlp1 name": ("blocks.0.hook_mlp_out", tm, None, f"block 1 feed-forward at the name piece {piece!r} (position {tm})", ""),
             "mlp6 of": ("blocks.5.hook_mlp_out", n - 1, None, "block 6 feed-forward", ""),
             "mlp6 of LN held": ("blocks.5.hook_mlp_out", n - 1, None, "block 6 feed-forward", "l")}
    _, cc = M.run_with_cache(torch.tensor([qc])); _, cr_ = M.run_with_cache(torch.tensor([qr]))
    S = {}
    for key, (hk, t, h, label, fr) in nodes.items():
        a0 = cr_[hk][0, t] if h is None else cr_[hk][0, t, h]; a1 = cc[hk][0, t] if h is None else cc[hk][0, t, h]
        vals = []
        for ans_i, ans in enumerate((ac, ar)):
            ids = torch.tensor([qr + ans[:-1]] * len(ALPHAS))
            _, tc = M.run_with_cache(torch.tensor([qr + ans[:-1]]))
            al = torch.tensor(ALPHAS)[:, None]
            v = a0[None] + al * (a1 - a0)[None]
            def put(x, hook):
                x = x.clone()
                if h is None: x[:, t] = v
                else: x[:, t, h] = v
                return x
            hooks = [(hk, put)]
            if fr: hooks += [(s, lambda x, hook: tc[hook.name].expand_as(x).clone()) for s in SCALES]
            lp = M.run_with_hooks(ids, fwd_hooks=hooks).log_softmax(-1)
            vals.append(torch.stack([lp[:, n - 1 + j, a] for j, a in enumerate(ans)]).sum(0))
        curve = (vals[0] - vals[1]).tolist()
        key_atp = ("atp_z" if h is not None else "atp_mlp") if not fr else "atpl_mlp"
        est = ld(R[key_atp])[(l_, t_, h_) if h is not None else (int(hk.split(".")[1]), t)]
        S[key] = dict(label=label, pos=t, fr=fr, curve=[round(x - curve[0], 4) for x in curve], atp=round(float(est), 4),
                      little=round(curve[1] - curve[0], 5), little_pred=round(0.01 * float(est), 5))
    out[str(seed)] = dict(total=round(total, 4), base=round(b, 4), nodes=S)
    print(seed, {k: (v["label"], v["curve"][-1], v["atp"], v["little"], v["little_pred"]) for k, v in S.items()}, flush=True)
json.dump(dict(alphas=ALPHAS, seeds=out), open(os.path.join(HERE, "out", "curves.json"), "w"), indent=1)
