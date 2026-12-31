"""Lesson 9: the controlled contamination runs. For each run l9_r<r>_s<s> with a peritem.json: accuracy, probability of the
right answer and bits per byte of the item's verbatim string, per quarter (V verbatim, P paraphrased, T translated, C clean).
gain(g, r, s) = (acc_g - acc_C)(r, s) - (acc_g - acc_C)(0, s): the same seed's level 0 removes the quarters' own difficulty.
Verdict: mean gain over seeds / spread, spread = pooled seed spread of the two levels' differences, never below the course's
noise floor scaled to the measure (fix list 2, the lead's ruling): 0.0041 is the seed spread of one whole-test ARC-Easy
accuracy (2,376 items, FineWeb rows over 3 seeds); a seed spread scales as 1/sqrt(items) and a difference adds the variances of
its two sides, so a difference between groups of a and b items has floor 0.0041 * sqrt(2376 * (1/a + 1/b)); for two 594-item
quarters that is 0.0041 * 2 * sqrt(2) = 0.0116, used for every gain (and the clean quarter's own rise); the detectors' gain uses
the flagged and unflagged group sizes. The course's pooled-spread convention, sqrt((a^2 + b^2) / 2), is kept. Under 3 = cannot tell. Detectors (out/detect.json): accuracy of the items a rule
flags minus the rest, at each level, minus the same at level 0 ("fmu"), and ConTAM's estimated performance gain, the
whole test's accuracy minus the accuracy of the items a rule leaves unflagged, minus the same at level 0, which is fmu times
the share of items flagged ("epg"; its spread scales the same way, so its verdict in spreads is fmu's). Writes out/runs.json."""
import os, json, glob, math, statistics as st
import numpy as np
L9 = os.path.expanduser("~/kb_data/data/l9"); RUNS = os.path.join(L9, "w/runs")
GRP = {3: "V", 1: "P", 2: "T", 0: "C"}; WHOLE = 0.0041; NTEST = 2376
def floor_for(a, b): return WHOLE * math.sqrt(NTEST * (1 / a + 1 / b))
FLOOR = WHOLE * 2 * math.sqrt(2)          # = floor_for(594, 594) = 0.0116
G = json.load(open(os.path.join(L9, "gen/gen.json")))
EXCL = {int(k) for j in ("paraphrase", "translate") for k in G["failed"].get(j, [])}   # items whose copy failed: no copy, left out
runs = {}
for f in sorted(glob.glob(f"{RUNS}/l9_r*_s*/peritem.json")):
    n = os.path.basename(os.path.dirname(f)); r, s = int(n.split("_")[1][1:]), int(n.split("_")[2][1:])
    P = json.load(open(f)); R = json.load(open(os.path.join(os.path.dirname(f), "result.json")))
    q = {g: [x for x in P["items"] if GRP[x["k"] % 4] == g and x["k"] not in EXCL] for g in "VPTC"}
    runs[(r, s)] = dict(acc={g: float(np.mean([x["acc"] for x in q[g]])) for g in "VPTC"},
                        pc={g: float(np.mean([x["pc"] for x in q[g]])) for g in "VPTC"},
                        bpbs={g: float(np.mean([x["bpb_string"] for x in q[g]])) for g in "VPTC"},
                        acc_all=P["acc"], items={x["k"]: x for x in P["items"]}, final=R.get("final", R.get("evals", [{}])[-1] if R.get("evals") else {}))
levels = sorted({r for r, s in runs}); seeds = sorted({s for r, s in runs})
def sd(v): return float(np.std(v, ddof=1)) if len(v) > 1 else float("nan")
out = dict(excluded=sorted(EXCL), levels=levels, seeds=seeds, floor=FLOOR, cells={}, gain={}, verdict={}, detect={})
for (r, s), x in runs.items():
    out["cells"][f"{r}_{s}"] = dict(acc=x["acc"], pc=x["pc"], bpbs=x["bpbs"], acc_all=x["acc_all"], final=x["final"])
for m in ("acc", "pc", "bpbs"):
    out["gain"][m] = {}; out["verdict"][m] = {}
    for g in "VPT":
        out["gain"][m][g] = {}; out["verdict"][m][g] = {}
        for r in levels:
            ss = [s for s in seeds if (r, s) in runs and (0, s) in runs]
            d_r = [runs[(r, s)][m][g] - runs[(r, s)][m]["C"] for s in ss]; d_0 = [runs[(0, s)][m][g] - runs[(0, s)][m]["C"] for s in ss]
            gains = [a - b for a, b in zip(d_r, d_0)]
            out["gain"][m][g][r] = gains
            if r == 0 or not gains: continue
            pooled = math.sqrt((sd(d_r) ** 2 + sd(d_0) ** 2) / 2) if len(ss) > 1 else float("nan")
            spread = max(pooled, FLOOR) if m == "acc" and not math.isnan(pooled) else pooled
            mean = float(np.mean(gains))
            out["verdict"][m][g][r] = dict(mean=mean, pooled=pooled, spread=spread, in_spreads=mean / spread if spread and not math.isnan(spread) else None,
                                         seeds=len(ss))
# detectors: rule flags from detect.json
D = json.load(open(os.path.join(L9, "out/detect.json")))
flag = {r: set() for r in ("13-gram", "tulu", "longest")}
for g in "VPT":
    for row in D["groups"][g]["rows"]:
        for r, f in row["rules"].items():
            if f: flag[r].add(row["k"])
allk = [k for k in sorted(runs[next(iter(runs))]["items"]) if k not in EXCL]
for rule, ks in flag.items():
    out["detect"][rule] = dict(n=len(ks), by_group={g: sum(1 for k in ks if GRP[k % 4] == g) for g in "VPT"}, epg={})
    for r in levels:
        v = []
        for s in seeds:
            if (r, s) not in runs or (0, s) not in runs: continue
            def diff(rr):
                it = runs[(rr, s)]["items"]; a = [it[k]["acc"] for k in allk if k in ks]; b = [it[k]["acc"] for k in allk if k not in ks]
                return np.mean(a) - np.mean(b)
            v.append(float(diff(r) - diff(0)))
        out["detect"][rule].setdefault("fmu", {})[r] = v      # flagged minus unflagged, level 0 subtracted
        share = sum(1 for k in allk if k in ks) / len(allk)  # ConTAM's EPG (whole test minus the items marked clean) = share * fmu
        out["detect"][rule]["epg"][r] = [share * x for x in v]; out["detect"][rule]["share"] = share
        if r and len(v) > 1:      # spread: the two seeds' flagged-minus-unflagged differences, at r and at 0, pooled; floor scaled to the two groups' sizes
            dr = [None, None]
            ss = [s for s in seeds if (r, s) in runs and (0, s) in runs]
            def dd(rr, s):
                it = runs[(rr, s)]["items"]; return np.mean([it[k]["acc"] for k in allk if k in ks]) - np.mean([it[k]["acc"] for k in allk if k not in ks])
            nf = sum(1 for k in allk if k in ks); fl = floor_for(nf, len(allk) - nf)
            sp = max(math.sqrt((sd([dd(r, s) for s in ss]) ** 2 + sd([dd(0, s) for s in ss]) ** 2) / 2), fl)
            out["detect"][rule]["floor"] = fl; out["detect"][rule]["epg_floor"] = fl * out["detect"][rule]["share"]
            out["detect"][rule].setdefault("fmu_spread", {})[r] = sp; sp = sp * out["detect"][rule]["share"]   # same spreads count
            out["detect"][rule].setdefault("spread", {})[r] = sp
json.dump(out, open(os.path.join(L9, "out/runs.json"), "w"), indent=1)
for m in ("acc", "pc", "bpbs"):
    for g in "VPT": print(m, g, {r: [round(x, 4) for x in out["gain"][m][g][r]] for r in levels}, {r: round(v["in_spreads"], 1) if v["in_spreads"] else None for r, v in out["verdict"][m][g].items()})
for (r, s), x in sorted(runs.items()): print(r, s, {g: round(v, 3) for g, v in x["acc"].items()}, round(x["acc_all"], 4))
print({k: (v["n"], v["by_group"], {r: [round(a, 3) for a in e] for r, e in v["epg"].items()}) for k, v in out["detect"].items()})
