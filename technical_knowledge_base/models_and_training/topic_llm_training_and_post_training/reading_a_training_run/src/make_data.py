"""make_data.py: writes parts/22_js_rt_0data.js (window.RTD) from out/*.json (runs.py) and the world's robin-base log.
Run by build.sh; plain Python 3, no third-party libraries. Also prints the numbers the prose quotes (summary.txt)."""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))


def load(g):
    p = os.path.join(HERE, "out", g + ".json")
    return json.load(open(p)) if os.path.exists(p) else {"runs": []}


RUNS = {}
for g in ("lr", "lr2", "seeds", "sched", "warm", "repeat", "bugs", "spike", "finch", "batch", "inject"):
    for r in load(g).get("runs", []):
        RUNS.setdefault(r["name"], r)


def trail(loss, n=20):
    """trailing mean over the last n steps (what a logger's smoothed line shows); None stays None"""
    out, buf = [], []
    for v in loss:
        if v is None:
            break
        buf.append(v); buf = buf[-n:]
        out.append(sum(buf) / len(buf))
    return out


def rd(x, d=4):
    return None if x is None else float(f"{x:.{d}g}")


def curve(name, every=10, raw=False, gn=False, lr=False):
    r = RUNS[name]; st = r.get("start", 0)
    sm = trail(r["loss"])
    keep = lambda i: (i + 1 + st) <= 100 or (i + 1 + st) % every == 0 or i == len(sm) - 1
    o = {"sm": [[i + 1 + st, rd(v)] for i, v in enumerate(sm) if keep(i)],
         "ev": [[s, rd(v)] for s, v in r["evals"]], "ho": r.get("heldout_full"), "steps": r["steps_done"]}
    if raw:
        o["raw"] = [[i + 1 + st, v] for i, v in enumerate(r["loss"]) if v is not None]
    if gn:
        o["gn"] = [[i + 1 + st, v] for i, v in enumerate(r["gn"]) if v is not None and (raw or keep(i))]
    if lr:
        o["lr"] = [[i + 1 + st, v] for i, v in enumerate(r["lr"]) if keep(i)]
    return o


d = {"_": "written by src/make_data.py from src/out/*.json (src/runs.py) and the world's runs/robin-base.json; do not edit by hand"}
if "lr_0.003" in RUNS:
    d["ref"] = curve("lr_0.003", raw=True, gn=True, lr=True)
    peaks = sorted({r["peak"] for n, r in RUNS.items() if n.startswith("lr_") and "seed" not in n})
    d["sweep"] = {"%g" % p: curve("lr_%g" % p, every=20) for p in peaks}
    d["sweep_ho"] = [["%g" % p, RUNS["lr_%g" % p]["heldout_full"]] for p in peaks]
    d["seeds"] = {"%g" % p: [RUNS[n]["heldout_full"] for n in ("lr_%g" % p, "lr_%g_seed1" % p, "lr_%g_seed2" % p) if n in RUNS]
                  for p in (1e-3, 3e-3, 1e-2)}
    d["hot_gn"] = curve("lr_0.03", raw=True, gn=True)["gn"]
    d["low_gn"] = curve("lr_0.0001", gn=True, every=5)["gn"]
if "finch_lr_0.001" in RUNS:
    d["finch_ho"] = [["%g" % RUNS[n]["peak"], RUNS[n]["heldout_full"]] for n in sorted(RUNS) if n.startswith("finch_lr_")]
if "cos_2000" in RUNS:
    d["sched"] = {n: curve(n, every=10, lr=True) for n in ("cos_1000", "cos_2000", "cos_4000", "cos0_2000", "const_4000",
                                                         "wsd_1000", "wsd_2000", "wsd_4000")}
    d["warm"] = {n: curve(n, every=10) for n in RUNS if n.startswith("warm")}
    d["warm_ho"] = {n: RUNS[n]["heldout_full"] for n in RUNS if n.startswith("warm")}
if "unique_all" in RUNS:
    d["repeat"] = {n: curve(n, every=10) for n in ("unique_all", "unique_32000", "unique_8000", "unique_2000", "unique_500")}
if "bug_stuck" in RUNS:
    d["bugs"] = {n: curve(n, every=10) for n in RUNS if n.startswith("bug_")}
    d["gallery_extra"] = {n: curve(n, every=10) for n in ("lr_0.0001", "lr_0.03", "warm1_lr0.01", "unique_500", "unique_8000")}
sp = load("spike")
if sp.get("runs"):
    d["spike"] = {"at": sp["at"], "skip": sp["skip"], "runs": {r["name"]: curve(r["name"], every=5, gn=True) for r in sp["runs"]}}
ij = load("inject")
if ij.get("runs"):
    def win(name, a=950, b=1300):
        # out/inject.json from the first run lacks inject_base (fixed in runs.py since); it is the reference run itself
        # (same config and seed; held-out 1.94314 in both), so lr_0.003 stands in for it
        r = RUNS.get(name) or RUNS["lr_0.003"]; st = r.get("start", 0)
        return {"raw": [[i + 1 + st, v] for i, v in enumerate(r["loss"]) if a <= i + 1 + st <= b],
                "gn": [[i + 1 + st, v] for i, v in enumerate(r["gn"]) if a <= i + 1 + st <= b],
                "ev": [[s, v] for s, v in r["evals"] if a <= s <= b], "ho": r.get("heldout_full")}
    d["inject"] = {"at": ij["at"], "runs": {n: win(n) for n in ("inject_base", "inject_one", "inject_one_noclip", "inject_ten")}}
nz = load("noise")
if nz.get("points"):
    d["noise"] = [[p["step"], [e["B_simple_windows"] for e in p["reps"]]] for p in nz["points"]]
bt = load("batch")
bt["runs"] = bt.get("runs", []) + load("batch_low").get("runs", [])  # review round 1: lower rates, small batches
if bt.get("runs"):
    # steps and tokens to reach each target (trailing mean of 20 steps first at or below it); best rate per batch
    targets = [3.0, 2.6, 2.3]
    res = {}
    for r in bt["runs"]:
        sm = trail(r["loss"]); B = r["batch"]
        hit = {}
        for tg in targets:
            k = next((i + 1 for i, v in enumerate(sm) if i >= 19 and v <= tg), None)
            hit["%g" % tg] = k
        res.setdefault(B, []).append({"peak": r["peak"], "hit": hit})
    out = []
    for B in sorted(res):
        row = {"B": B, "tok": B * 256, "runs": res[B], "best": {}}
        for tg in targets:
            ks = [(x["hit"]["%g" % tg], x["peak"]) for x in res[B] if x["hit"]["%g" % tg]]
            if ks:
                k, p = min(ks)
                row["best"]["%g" % tg] = {"steps": k, "tokens": k * B * 256, "peak": p}
        out.append(row)
    d["batch"] = out
    bf = load("batch_fit")  # written by fit_batch.py
    if "2.3" in bf:
        d["batch_fit"] = {t: {"S_min": v["S_min"], "B_crit": v["B_crit_windows"]} for t, v in bf.items()}
rb = json.load(open(os.path.join(WORLD, "runs/robin-base.json")))
d["robin"] = {"rows": [[x["step"], x["loss"], x["grad_norm"], x["lr"]] for x in rb["rows"]],
              "evals": [[e["step"], e["heldout_loss"]] for e in rb["evals"]], "ho": rb["final_heldout_loss"]}

out = os.path.join(HERE, "parts/22_js_rt_0data.js")
with open(out, "w") as f:
    f.write("// " + d["_"] + "\nwindow.RTD=" + json.dumps(d, separators=(",", ":"), ensure_ascii=False) + ";\n")
print("wrote", out, os.path.getsize(out), "bytes")
