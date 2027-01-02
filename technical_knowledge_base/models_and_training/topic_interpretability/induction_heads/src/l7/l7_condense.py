"""l7_condense.py: the raw run files in ~/kb_data/interp/l7/ (ckpts, final, time, natural, pythia) and the world's training
logs, condensed into out/condensed.json (kept with the page; every number on the page comes from it or out/wired_l7.json).
Usage: python l7_condense.py (CPU, seconds)."""
import json, os
from l7lib import BIG, IT, steps_of, tok

R = ["attn2_s0", "attn2_s1", "attn2_s2", "attn2_s3", "attn2_s4", "magpie_s0", "magpie_s1", "magpie_s2"]
J = lambda *p: json.load(open(os.path.join(BIG, *p)))
r3 = lambda v: round(v, 6)
out = dict(runs={})
for run in R:
    ck, fin, tm, nat = J("ckpts", run + ".json"), J("final", run + ".json"), J("time", run + ".json"), J("natural", run + ".json")
    (il, ih), (pl, ph) = fin["I"], fin["P"]
    curve = []
    for st in steps_of(run):
        e, t, n = ck[str(st)], tm[str(st)], nat[str(st)]
        bare = [v for row in e["prefix_bare"] for v in row]
        oth = max(v for l, row in enumerate(n["after"]) for h, v in enumerate(row) if (l, h) != (il, ih))
        curve.append(dict(step=st, prefix_I=r3(e["prefix_framed"][il][ih]), prefix_I_bare=r3(e["prefix_bare"][il][ih]),
                          best_bare=r3(max(bare)), copying_I=r3(e["copying"][il][ih]), prev_P=r3(e["prev"][pl][ph]),
                          first=r3(e["loss_framed"][0]), second=r3(e["loss_framed"][1]), first_bare=r3(e["loss_bare"][0]),
                          second_bare=r3(e["loss_bare"][1]), icl=r3(t["icl"]), icl_I=r3(t["icl_I"]), icl_PI=r3(t["icl_PI"]),
                          icl_big=r3(t["icl_big"]) if "icl_big" in t else None, icl_world_rows=None,
                          nat_after_I=r3(n["after"][il][ih]), nat_same_I=r3(n["same"][il][ih]), nat_after_other=r3(oth)))
    last, first = str(steps_of(run)[-1]), "0"
    heads = {w: {k: [[r3(v) for v in row] for row in ck[w][k]] for k in ("prev", "prefix_framed", "copying")} for w in (first, last)}
    log = [x for x in json.load(open(os.path.join(IT, "magpie", "runs", run, "log.json")))["log"] if "loss" in x]
    pats = {s: dict(I=tm[s]["pat_I"], P=tm[s]["pat_P"]) for s in tm if s != "_meta"} if run == "attn2_s0" else {last: dict(I=tm[last]["pat_I"], P=tm[last]["pat_P"])}
    out["runs"][run] = dict(I=fin["I_name"], P=fin["P_name"], over_0_3=fin["heads_over_0_3"], curve=curve, heads=heads,
                            final=fin["final"], untrained=fin["untrained"], nat_share_with_copy=r3(nat["share_with_copy"]),
                            log=[dict(step=x["step"], loss=x["loss"], ts=x["tinystories"], code=x["induction"]) for x in log],
                            patterns=pats)
meta = J("time", "attn2_s0.json")["_meta"]
out["example"] = dict(ids=meta["example"], s1=meta["s1"], s2=meta["s2"], L=meta["L"], tokens=[tok().decode([i]) if i else "<start>" for i in meta["example"]])
out["pythia"] = {}
for size in ("70m", "160m", "410m"):
    p = J("pythia", size + ".json")
    out["pythia"][size] = [dict(step=int(s), tokens=v["tokens"], best=r3(max(map(max, v["prefix"]))), n_over_0_3=sum(x > 0.3 for row in v["prefix"] for x in row),
                                n_heads=sum(len(row) for row in v["prefix"]), gap=r3(v["gap"]), icl=r3(v["icl"]), first=r3(v["first"]), second=r3(v["second"]))
                           for s, v in sorted(p.items(), key=lambda kv: int(kv[0]))]
out["pythia_check"] = J("pythia", "check.json")
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "condensed.json"), "w"), separators=(",", ":"))
print("ok", os.path.getsize(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "condensed.json")))
