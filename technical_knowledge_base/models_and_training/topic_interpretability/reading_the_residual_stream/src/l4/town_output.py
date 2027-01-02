"""town_output.py <seed> <step>: the whole answer at magpie's output (CPU). For the two-hop question
"Q: Which country does <person> live in? A:" and the town prompt "<person> lives in the town of", score every one of the
48 town names and the 8 country names as a continuation (teacher-forced: the sum of the log-probabilities of all its
pieces, " " + name), and record the rank of the person's own town among the 48 towns and of their country among the 8.
This uses the whole name, not a first piece, so it needs no restriction to towns with a first piece of their own.
Writes src/l4/out/town_output_s<seed>_<step>.json (per person ranks; shares by half and rung).
"""
import os, sys, json, numpy as np, torch
from lens_lib import *
from model import load
torch.set_num_threads(8)
seed, step = int(sys.argv[1]), int(sys.argv[2])
M = load(ckpt(seed, step), "cpu")
T7 = FACTS["templates"]["country"][7].split("{a}")[0].rstrip(); T0 = FACTS["templates"]["town"][0].split("{a}")[0].rstrip()
def enc(s): return TOK.encode(s).ids
cands = {"town": [enc(" " + t) for t in TOWNS], "country": [enc(" " + c) for c in COUNTRIES]}

@torch.no_grad()
def scores(prompt_ids, conts):
    L = max(len(prompt_ids) + len(c) for c in conts); x = torch.zeros(len(conts), L, dtype=torch.long); msk = torch.zeros(len(conts), L, dtype=torch.bool)
    for j, c in enumerate(conts):
        x[j, :len(prompt_ids) + len(c)] = torch.tensor(prompt_ids + c); msk[j, len(prompt_ids):len(prompt_ids) + len(c)] = True
    lp = M(x[:, :-1]).log_softmax(-1).gather(-1, x[:, 1:, None])[..., 0] * msk[:, 1:]
    return lp.sum(1).numpy()

res = []
for p in FACTS["people"]:
    r = dict(id=p["id"], rung=p["rung"], two_hop=p["two_hop"])
    for nm, tpl in (("q", T7), ("tp", T0)):
        ids = [0] + enc(tpl.format(p=p["name"]))
        st = scores(ids, cands["town"]); sc = scores(ids, cands["country"])
        ti, ci = TOWNS.index(p["town"]), COUNTRIES.index(p["country"])
        r[nm + "_town_rank"] = int((st > st[ti]).sum()) + 1; r[nm + "_country_rank"] = int((sc > sc[ci]).sum()) + 1
        r[nm + "_best_town_lp"] = float(st.max()); r[nm + "_best_country_lp"] = float(sc.max())
    res.append(r)
def share(key, sel): v = [x[key] == 1 for x in res if sel(x)]; return round(float(np.mean(v)), 4), len(v)
out = dict(seed=seed, step=step, people=res, summary={})
for half, hv in (("twohop", True), ("known", False)):
    for grp, rs in (("known_rungs", (100, 300, 1000)), ("all", (1, 10, 100, 300, 1000))):
        sel = lambda x: x["two_hop"] == hv and x["rung"] in rs
        out["summary"][f"{half}_{grp}"] = {k: share(k, sel) for k in ("q_town_rank", "q_country_rank", "tp_town_rank")}
        # which kind of name does the country question prefer: the best town or the best country (whole-name log-prob)?
        out["summary"][f"{half}_{grp}"]["q_town_beats_country"] = round(float(np.mean([x["q_best_town_lp"] > x["q_best_country_lp"] for x in res if sel(x)])), 4)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"town_output_s{seed}_{step}.json"), "w"))
print(seed, step, json.dumps(out["summary"]))
