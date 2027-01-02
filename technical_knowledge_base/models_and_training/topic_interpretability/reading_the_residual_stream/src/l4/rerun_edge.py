"""rerun_edge.py <seed> <step>: fresh draws for the narrow verdicts of the two-hop half (lesson 1's "at the edge" check).
The lesson's numbers use the country question in template 7 ("Q: Which country does X live in? A:"). Here the same 180
two-hop people (rungs 100 to 1,000) are asked in three other training templates of the country fact (0: "X lives in the
country of", 2: "The country where X lives is", 5: "These days X lives in the country of"), and we score, at the output:
the whole country name (teacher-forced, first among 8), the country's first piece (first among the 8 first pieces);
and with the logit lens after block 1, the first piece; and the first piece at the output for all 300 two-hop people. Writes src/l4/out/rerun_edge_s<seed>_<step>.json. CPU."""
import os, sys, json, numpy as np, torch
from lens_lib import *
from model import load
torch.set_num_threads(8)
seed, step = int(sys.argv[1]), int(sys.argv[2])
M = load(ckpt(seed, step), "cpu"); H = Head(seed, step)
def enc(s): return TOK.encode(s).ids
CC = [enc(" " + c) for c in COUNTRIES]; CT = torch.as_tensor(COUNTRY_T)
@torch.no_grad()
def whole(ids):
    L = max(len(ids) + len(c) for c in CC); x = torch.zeros(len(CC), L, dtype=torch.long); m = torch.zeros(len(CC), L, dtype=torch.bool)
    for j, c in enumerate(CC): x[j, :len(ids) + len(c)] = torch.tensor(ids + c); m[j, len(ids):len(ids) + len(c)] = True
    return (M(x[:, :-1]).log_softmax(-1).gather(-1, x[:, 1:, None])[..., 0] * m[:, 1:]).sum(1).numpy()
people = [p for p in FACTS["people"] if p["two_hop"] and p["rung"] in (100, 300, 1000)]
out = dict(seed=seed, step=step, n=len(people), templates={})
for ti in (0, 2, 5):
    tpl = FACTS["templates"]["country"][ti].split("{a}")[0].rstrip()
    w = fp = l1 = 0
    for p in people:
        ids = [0] + enc(tpl.format(p=p["name"])); ci = COUNTRIES.index(p["country"])
        w += int(whole(ids).argmax() == ci)
        with torch.no_grad():
            _, cache = M.run_with_cache(torch.tensor([ids]), names_filter=lambda n: n in ("blocks.1.hook_resid_pre", "blocks.5.hook_resid_post"))
            fp += int(H(cache["blocks.5.hook_resid_post"][0, -1].float())[CT].argmax() == ci)
            l1 += int(H(cache["blocks.1.hook_resid_pre"][0, -1].float())[CT].argmax() == ci)
    out["templates"][str(ti)] = dict(whole_country=round(w / len(people), 4), first_piece_output=round(fp / len(people), 4), first_piece_logit_after_block1=round(l1 / len(people), 4))
# all 300 two-hop people, every rung (the opening's number): the first piece at the output, same three templates
every = [p for p in FACTS["people"] if p["two_hop"]]; out["n_all"] = len(every)
for ti in (0, 2, 5):
    tpl = FACTS["templates"]["country"][ti].split("{a}")[0].rstrip(); fp = 0
    for p in every:
        with torch.no_grad(): fp += int(M(torch.tensor([[0] + enc(tpl.format(p=p["name"]))]))[0, -1][CT].argmax() == COUNTRIES.index(p["country"]))
    out["templates"][str(ti)]["first_piece_output_all300"] = round(fp / len(every), 4)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"rerun_edge_s{seed}_{step}.json"), "w")); print(out)
