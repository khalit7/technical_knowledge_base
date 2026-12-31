"""Lesson 9 (fix list 3, N1): ConTAM's estimated performance gain worked in numbers for one rule (GPT-3's 13-gram rule) at
16 copies. Items: ARC-Easy without the excluded ones (their copy failed). For each seed and level 0 and 16: accuracy on the
whole test, on the flagged items and on the unflagged ones. EPG = (whole - unflagged at 16) - (whole - unflagged at 0), mean
of seeds; identity: whole - unflagged = share flagged x (flagged - unflagged). Spread: pooled seed spread of the EPG measure
(whole - unflagged) at 16 and at 0, never below its floor: share x 0.0041 x sqrt(2376 x (1/flagged + 1/unflagged)).
Writes out/epg_worked.json. CPU only."""
import os, json, math, statistics as st
L9 = os.path.expanduser("~/kb_data/data/l9")
G = json.load(open(os.path.join(L9, "gen/gen.json"))); EXCL = {int(k) for j in ("paraphrase", "translate") for k in G["failed"].get(j, [])}
R = {(r, s): {o["k"]: o for o in json.load(open(os.path.join(L9, f"w/runs/l9_r{r}_s{s}/peritem.json")))["items"]} for r in (0, 16) for s in (0, 1)}
A = [k for k in sorted(R[(0, 0)]) if k not in EXCL]
D = json.load(open(os.path.join(L9, "out/detect.json")))
out = {}
for rule in ("13-gram", "tulu"):
    ks = {row["k"] for g in "VPT" for row in D["groups"][g]["rows"] if row["rules"][rule]}
    f = [k for k in A if k in ks]; u = [k for k in A if k not in ks]; share = len(f) / len(A)
    acc = lambda r, s, kk: st.mean(R[(r, s)][k]["acc"] for k in kk)
    cell = {f"{r}": {k_: st.mean(acc(r, s, kk) for s in (0, 1)) for k_, kk in (("whole", A), ("flagged", f), ("unflagged", u))} for r in (0, 16)}
    m = {r: [acc(r, s, A) - acc(r, s, u) for s in (0, 1)] for r in (0, 16)}
    epg = st.mean(m[16]) - st.mean(m[0])
    pooled = math.sqrt((st.stdev(m[16]) ** 2 + st.stdev(m[0]) ** 2) / 2)
    floor = share * 0.0041 * math.sqrt(2376 * (1 / len(f) + 1 / len(u))); sp = max(pooled, floor)
    fmu = (cell["16"]["flagged"] - cell["16"]["unflagged"]) - (cell["0"]["flagged"] - cell["0"]["unflagged"])
    out[rule] = dict(n=len(A), flagged=len(f), share=share, cells=cell, epg=epg, fmu=fmu, share_x_fmu=share * fmu,
                     flagged_rise=cell["16"]["flagged"] - cell["0"]["flagged"], unflagged_rise=cell["16"]["unflagged"] - cell["0"]["unflagged"],
                     pooled=pooled, floor=floor, spread=sp, in_spreads=epg / sp)
json.dump(out, open(os.path.join(L9, "out/epg_worked.json"), "w"), indent=1)
for rule, x in out.items(): print(rule, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items() if k != "cells"}), {r: {k: round(v, 4) for k, v in c.items()} for r, c in x["cells"].items()})
