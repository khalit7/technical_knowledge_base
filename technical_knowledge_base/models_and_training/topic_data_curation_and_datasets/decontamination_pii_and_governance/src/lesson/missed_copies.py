"""Lesson 9 (fix list 2, expert error 1): do the n-gram rules flag the copies that mattered? For each rule, the verbatim
quarter's items it flags and those it misses: accuracy rise from level 0 to level r (mean of seeds 0 and 1), the pooled seed
spread of the two levels, never below the course's floor scaled to the group (0.0041 * sqrt(2376 / n), fix list 3), and the rise in
such spreads. Writes out/missed.json. CPU only."""
import os, json, math, statistics as st
L9 = os.path.expanduser("~/kb_data/data/l9")
G = json.load(open(os.path.join(L9, "gen/gen.json"))); EXCL = {int(k) for j in ("paraphrase", "translate") for k in G["failed"].get(j, [])}
R = {(r, s): {o["k"]: o for o in json.load(open(os.path.join(L9, f"w/runs/l9_r{r}_s{s}/peritem.json")))["items"]} for r in (0, 1, 4, 16) for s in (0, 1)}
D = json.load(open(os.path.join(L9, "out/detect.json")))
V = [row["k"] for row in D["groups"]["V"]["rows"]]
flag = {}
for row in D["groups"]["V"]["rows"]:
    for rule, f in row["rules"].items():
        if f: flag.setdefault(rule, set()).add(row["k"])
fl = lambda n: 0.0041 * math.sqrt(2376 / n)
def rise(ks, r):
    a0 = [st.mean(R[(0, s)][k]["acc"] for k in ks) for s in (0, 1)]; ar = [st.mean(R[(r, s)][k]["acc"] for k in ks) for s in (0, 1)]
    sp = max(((st.stdev(a0) ** 2 + st.stdev(ar) ** 2) / 2) ** 0.5, fl(len(ks))); d = st.mean(ar) - st.mean(a0)
    return dict(n=len(ks), rise=d, spread=sp, in_spreads=d / sp)
out = {}
for rule, ks in flag.items():
    f = [k for k in V if k in ks]; m = [k for k in V if k not in ks]
    out[rule] = {str(r): dict(flagged=rise(f, r), missed=rise(m, r)) for r in (1, 4, 16)}
json.dump(out, open(os.path.join(L9, "out/missed.json"), "w"), indent=1)
for rule, v in out.items():
    for r, x in v.items(): print(rule, r, *[f"{g} n={y['n']} {y['rise']:+.3f} ({y['in_spreads']:.1f} of {y['spread']:.4f})" for g, y in x.items()])
