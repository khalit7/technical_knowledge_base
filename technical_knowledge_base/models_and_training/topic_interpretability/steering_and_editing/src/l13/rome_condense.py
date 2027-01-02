"""Condense the raw ROME runs (~/kb_data/interp/l13/rome_*.json, about 560 KB each) into the small files the page
is built from (out/rome_*.json). Keeps every number make_l13_data.py uses and drops the per-neighbour lists,
replacing them with the share of neighbours whose answer is unchanged.
usage: python3 l13/rome_condense.py [raw dir, default ~/kb_data/interp/l13]"""
import json, os, sys, glob
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out")
RAW = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/kb_data/interp/l13")
KEEP = ("efficacy", "para_held", "para_trained", "old_held", "old_t0", "neigh_new", "job_right",
        "ripple_new", "ripple_old", "ts_loss", "nll_end", "kl_end", "delta_rel", "cos_kstar_kbare", "dW_norm", "W_norm")


def keep(d, base=None):
    o = {k: v for k, v in d.items() if k in KEEP}
    if base is not None and "neigh_right" in d and "neigh_right" in base:
        b, a = base["neigh_right"], d["neigh_right"]
        o["neigh_keep"] = sum(int(x == y) for x, y in zip(b, a)) / len(b)
    return o


n = 0
for f in sorted(glob.glob(os.path.join(RAW, "rome_s*.json")) + glob.glob(os.path.join(RAW, "rome_u*.json"))):
    if f.endswith("_cpu.json"): continue
    r = json.load(open(f))
    if "seconds" not in r: print("skip (unfinished)", f); continue
    out = {k: v for k, v in r.items() if k != "people"}; out["people"] = []
    for p in r["people"]:
        q = {k: p[k] for k in ("id", "name", "rung", "two_hop", "old", "new") if k in p}
        q["before"] = keep(p["before"]); q["prompt"] = keep(p["prompt"], p["before"])
        q["edits"] = {b: keep(e, p["before"]) for b, e in p["edits"].items()}
        if p.get("tracing"): q["tracing"] = p["tracing"]
        out["people"].append(q)
    g = os.path.join(OUT, os.path.basename(f))
    json.dump(out, open(g, "w"), separators=(",", ":"))
    print("wrote", g, "%.0f KB" % (os.path.getsize(g) / 1024), "from %.0f KB" % (os.path.getsize(f) / 1024)); n += 1
print(n, "files")
