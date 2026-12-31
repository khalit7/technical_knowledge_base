"""Lesson 9 (fix list 1, after the expert's clean_gain.py): where does the never-copied quarter's rise at 16 copies come from?
Items of the clean (C) and translated (T) quarters are split by whether their right answer string (lower case, stripped) is
also the right answer of a copied verbatim or paraphrased item ("shared right answer"), else whether one of their wrong
options is ("shared wrong option"), else neither. For each group: accuracy at level 0 and 16 (mean of seeds 0 and 1), the
rise, the pooled seed spread of the group's accuracy, never below the course's noise floor scaled to the measure
(fix list 3, the lead's ruling: the measure is the accuracy of one group of n items, so its floor is 0.0041, one
whole-test accuracy over 2,376 items, times sqrt(2376 / n); 0.0082 for a whole quarter),
and the rise in such spreads; the group's contribution to the quarter's rise. SciQ (never copied): whole-test accuracy from
the runs' result.json, floor 0.0053. Writes out/clean_split.json."""
import json, os, collections, statistics as st
import pandas as pd, math
fl = lambda n: 0.0041 * math.sqrt(2376 / n)   # one group of n items (fix list 3: a rise compares one group across two recipes)
L9 = os.path.expanduser("~/kb_data/data/l9")
d = pd.read_parquet(os.path.join(L9, "w/tests/arc_easy.parquet"))
items = []
for r in d.itertuples():
    lab = list(r.choices["label"]); items.append((list(r.choices["text"]), lab.index(r.answerKey)))
excl = set(json.load(open(os.path.join(L9, "out/runs.json")))["excluded"])
G = {3: "V", 1: "P", 2: "T", 0: "C"}
RUNS = {(r, s): {o["k"]: o for o in json.load(open(os.path.join(L9, f"w/runs/l9_r{r}_s{s}/peritem.json")))["items"]} for r in (0, 16) for s in (0, 1)}
FIN = {(r, s): json.load(open(os.path.join(L9, f"w/runs/l9_r{r}_s{s}/result.json")))["final"] for r in (0, 16) for s in (0, 1)}
norm = lambda t: t.strip().lower()
copied = [k for k in range(len(items)) if G[k % 4] in "VP" and k not in excl]
rightset = collections.Counter(norm(items[k][0][items[k][1]]) for k in copied)
def verdict(a0, a16, floor):
    sd = ((st.stdev(a0) ** 2 + st.stdev(a16) ** 2) / 2) ** 0.5; sp = max(sd, floor); rise = st.mean(a16) - st.mean(a0)
    return dict(acc0=st.mean(a0), acc16=st.mean(a16), rise=rise, pooled=sd, spread=sp, in_spreads=rise / sp)
out = {}
for q in "CT":
    Q = [k for k in range(len(items)) if G[k % 4] == q and k not in excl]
    ra = [k for k in Q if norm(items[k][0][items[k][1]]) in rightset]
    wa = [k for k in Q if k not in ra and any(norm(t) in rightset for j, t in enumerate(items[k][0]) if j != items[k][1])]
    ne = [k for k in Q if k not in ra and k not in wa]
    out[q] = dict(n=len(Q), all=verdict([st.mean(RUNS[(0, s)][k]["acc"] for k in Q) for s in (0, 1)], [st.mean(RUNS[(16, s)][k]["acc"] for k in Q) for s in (0, 1)], fl(len(Q))), groups={})
    for nm, ks in (("shared_right", ra), ("shared_wrong", wa), ("neither", ne)):
        v = verdict([st.mean(RUNS[(0, s)][k]["acc"] for k in ks) for s in (0, 1)], [st.mean(RUNS[(16, s)][k]["acc"] for k in ks) for s in (0, 1)], fl(len(ks)))
        v["n"] = len(ks); v["floor"] = fl(len(ks)); v["contribution"] = len(ks) * v["rise"] / len(Q)
        v["examples"] = [a for a, _ in collections.Counter(norm(items[k][0][items[k][1]]) for k in ks).most_common(6)] if nm == "shared_right" else []
        out[q]["groups"][nm] = v
out["sciq"] = verdict([FIN[(0, s)]["sciq_acc"] for s in (0, 1)], [FIN[(16, s)]["sciq_acc"] for s in (0, 1)], 0.0053)
out["sciq_pc"] = dict(pc0=st.mean(FIN[(0, s)]["sciq_pc"] for s in (0, 1)), pc16=st.mean(FIN[(16, s)]["sciq_pc"] for s in (0, 1)))
json.dump(out, open(os.path.join(L9, "out/clean_split.json"), "w"), indent=1)
for q in "CT":
    print(q, out[q]["n"], {k: round(v, 4) for k, v in out[q]["all"].items()})
    for nm, v in out[q]["groups"].items(): print("  ", nm, v["n"], round(v["acc0"], 3), round(v["acc16"], 3), round(v["rise"], 3), round(v["spread"], 4), round(v["in_spreads"], 1), round(v["contribution"], 4), v["examples"])
print("sciq", {k: round(v, 4) for k, v in out["sciq"].items()}, out["sciq_pc"])
