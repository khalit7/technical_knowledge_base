"""rb_check.py: lesson 13, review v2. R_b (the stream-length scale of alpha) is computed in steer_magpie.py on every
token of 40 of the TEST questions. Does computing it on the FIT sentences (the 256 world sentences the steering
vector is fitted on) give a different scale? Writes out/rb_check.json: per seed and place, both values and their ratio.
CPU, under a minute per seed. Usage: $IT_WORLD/venv/bin/python rb_check.py"""
import json, os, time, torch
from l13common import model, enc, encp, prefix, TPL, F, TC, PEOPLE, dump
torch.set_grad_enabled(False); torch.set_num_threads(8); t0 = time.time()
H = os.path.dirname(os.path.abspath(__file__))
res = {"seeds": {}}
for seed in (0, 1, 2):
    M = model(seed, 7539, "cpu"); NL = M.cfg.n_layers
    HOOK = ["blocks.0.hook_resid_pre"] + [f"blocks.{b}.hook_resid_post" for b in range(NL)]
    store = {}
    def keep(x, hook): store[hook.name] = x
    def lengths(seqs):
        out = [[] for _ in HOOK]
        for ids in seqs:
            M.run_with_hooks(torch.tensor([ids]), fwd_hooks=[(h, keep) for h in HOOK])
            for i, h in enumerate(HOOK): out[i].append(store[h][0, 1:].float().norm(dim=-1))
        return [torch.cat(o).mean().item() for o in out]
    fit = []
    for t in range(4):
        for town, c in TC.items(): fit.append([0] + enc(TPL["town_country"][t].format(t=town, a=c)))
        for cc in F["countries"]:
            fit.append([0] + enc(TPL["capital"][t].format(c=cc["name"], a=cc["capital"])))
            fit.append([0] + enc(TPL["language"][t].format(c=cc["name"], a=cc["language"])))
    PPL = [p for p in PEOPLE if p["rung"] >= 300 and not p["two_hop"] and p["country"] != "Vesk"]
    test = [encp(prefix("country", 7, p["name"])) for p in PPL][:40]
    a, b = lengths(test), lengths(fit)
    res["seeds"][seed] = dict(test40=a, fit256=b, ratio_fit_over_test=[y / x for x, y in zip(a, b)])
res["seconds"] = time.time() - t0
json.dump(res, open(os.path.join(H, "out", "rb_check.json"), "w"), indent=1)
for s, v in res["seeds"].items(): print(s, [round(r, 3) for r in v["ratio_fit_over_test"]])
