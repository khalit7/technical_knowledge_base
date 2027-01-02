"""untrained_attention.py: how evenly untrained magpie's heads spread attention from the last word (the reason section 2's
aside gives for the untrained probe). For each seed's step-0 model, on the probe's 1,000 test prompts: the mean over heads and
prompts of the largest attention weight from the last token, against 1 / (number of tokens), the value for a perfectly even
spread; and the weight on the repeated name's two positions against the indirect object's one.
Writes out/untrained_attention.json. CPU, seconds."""
import json, os, sys
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[_v] = "4"
sys.argv = [sys.argv[0]]
import numpy as np, torch
import magpie_checks as C
ps = C.make(1000, C.GC.IOI_TRAIN_T, C.N_TRAIN, 6)
out = {}
for seed in C.SEEDS:
    m = C.MM.load(C.ckpt(seed, False)); mx, ev, s_w, io_w = [], [], [], []
    for idx in C.batches(ps):
        toks = torch.tensor([ps[i]["ids"] for i in idx])
        with torch.no_grad(): _, c = m.run_with_cache(toks, names_filter=lambda n: n.endswith("hook_pattern"))
        for l in range(6):
            pat = c[f"blocks.{l}.attn.hook_pattern"][:, :, -1]
            mx.append(pat.max(-1).values.mean().item()); ev.append(1 / toks.shape[1])
            for j, i in enumerate(idx):
                s_w.append(pat[j, :, [ps[i]["s1"], ps[i]["s2"]]].sum(-1).mean().item()); io_w.append(pat[j, :, ps[i]["io_pos"]].mean().item())
    out[f"seed{seed}"] = dict(mean_max_weight=float(np.mean(mx)), even_spread=float(np.mean(ev)), weight_on_S_both=float(np.mean(s_w)), weight_on_IO=float(np.mean(io_w)))
L_ = [len(p["ids"]) for p in ps]; out["_lengths"] = dict(min=min(L_), max=max(L_), mean=float(np.mean(L_)))
json.dump(out, open(os.path.join(C.OUT, "untrained_attention.json"), "w"), indent=1); print(out)
