"""answer_mix.py: magpie's country answer (first piece, among the 8 countries, at the output) for the two-hop half on rungs
100 to 1,000, per seed: accuracy, and the accuracy expected if its answers were unrelated to the person (the share of its
answers for each country times the share of people living there, summed): the 'answers unrelated to the person' control.
Writes src/l4/out/answer_mix.json."""
import os, json, numpy as np, torch
from collections import Counter
from lens_lib import *
out = {}
with torch.no_grad():
    for st in (7539, 0):
        for s in range(3):
            R = load_reads(s, st); H = Head(s, st)
            rows = [i for i in range(600, 1200) if R["two_hop"][i] and R["rung"][i] in (100, 300, 1000)]
            lg = H(torch.as_tensor(R["world"][rows, 6]).float())[:, torch.as_tensor(COUNTRY_T)]
            pick = lg.argmax(1).numpy(); true = np.array([R["country"][i] for i in rows])
            acc = float((pick == true).mean())
            pp = np.bincount(pick, minlength=8) / len(rows); pt = np.bincount(true, minlength=8) / len(rows)
            out[f"{s}_{st}"] = dict(n=len(rows), acc=round(acc, 4), unrelated=round(float((pp * pt).sum()), 4),
                                   top_pick=[COUNTRIES[int(np.argmax(pp))], round(float(pp.max()), 3)])
            print(s, st, out[f"{s}_{st}"])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "answer_mix.json"), "w"))
