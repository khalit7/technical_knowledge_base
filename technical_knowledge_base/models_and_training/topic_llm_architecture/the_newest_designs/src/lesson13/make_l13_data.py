"""make_l13_data.py: writes ../parts/22_js_nd_data.js (the figures' data) and out/prose.json (every wren number the text quotes, as @@key@@)
from out/toy.json (toy.py) and out/runs/*.json (train_wren.py). Means and spreads with exact decimals (half-up), so a rebuild prints the same."""
import json, os, glob
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__))
q = lambda x, d=3: str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))
toy = json.load(open(os.path.join(H, "out/toy.json")))
runs = {}
for f in sorted(glob.glob(os.path.join(H, "out/runs/*.json"))):
    r = json.load(open(f)); runs.setdefault(r["variant"], {})[r["seed"]] = r
LAB = {"plain1": ("1 block", "plain"), "plain2": ("2 blocks", "plain"), "plain3": ("3 blocks", "plain"), "plain4": ("4 blocks", "plain"), "plain6": ("6 blocks", "plain, as built"),
       "loop1x6": ("1 block \u00d7 6", "loop"), "loop2x3": ("2 blocks \u00d7 3", "loop"), "loop2x3r": ("2 blocks \u00d7 1 to 5", "loop, random passes"),
       "loop6x2": ("6 blocks \u00d7 2", "loop")}
P, models = {}, []
mean = lambda xs: sum(xs) / len(xs)
for v in ["plain1", "plain2", "plain3", "plain4", "plain6", "loop1x6", "loop2x3", "loop2x3r", "loop6x2"]:
    if v not in runs or len(runs[v]) < 3: continue
    rs = [runs[v][s] for s in sorted(runs[v])]; hs = [r["heldout"] for r in rs]
    models.append(dict(id=v, label=LAB[v][0], sub=LAB[v][1] + ", " + q(rs[0]["params"] / 1e6, 2) + "M", loop=v.startswith("loop"), seeds=hs, mean=float(q(mean(hs)))))
    P[v + "_mean"] = q(mean(hs)); P[v + "_lo"] = q(min(hs)); P[v + "_hi"] = q(max(hs)); P[v + "_spread"] = q(max(hs) - min(hs))
    P[v + "_params"] = "{:,}".format(rs[0]["params"]); P[v + "_paramsm"] = q(rs[0]["params"] / 1e6, 2); P[v + "_blockparams"] = "{:,}".format(rs[0]["block_params"])
    P[v + "_trains"] = q(mean([r["train_s"] for r in rs]), 0)
    P[v + "_steps"] = "{:,}".format(rs[0]["steps"]); P[v + "_tokens"] = "{:,}".format(rs[0]["tokens"])
    if rs[0]["quick_by_passes"]:
        for k in range(1, 9): P[f"{v}_p{k}"] = q(mean([r["quick_by_passes"][str(k)] for r in rs]))
    lens = [mean([r["lens_by_application"][i] for r in rs]) for i in range(len(rs[0]["lens_by_application"]))]
    for i, x in enumerate(lens): P[f"{v}_lens{i + 1}"] = q(x)
    P[v + "_seedrows"] = ", ".join(q(h) for h in hs)
passes = []
for v, lab, at in (("loop2x3", "trained with 3", 4), ("loop2x3r", "trained with 1 to 5", 6)):
    if v in runs and len(runs[v]) >= 3:
        rs = list(runs[v].values()); passes.append(dict(id=v, label=lab, label_at=at, mean=[round(mean([r["quick_by_passes"][str(k)] for r in rs]), 4) for k in range(1, 9)]))
# differences the text quotes (means)
def d(a, b):
    if a + "_mean" in P and b + "_mean" in P: P[f"d_{a}_{b}"] = q(float(P[a + "_mean"]) - float(P[b + "_mean"]))
for a, b in (("plain2", "loop2x3"), ("loop2x3", "plain6"), ("loop2x3", "plain3"), ("loop2x3", "plain4"), ("plain6", "loop6x2"), ("loop1x6", "plain2"), ("loop2x3", "loop2x3r"), ("plain3", "plain4")):
    d(a, b)
# a difference as a multiple of the larger of the two shapes' seed spreads (unrounded means and spreads)
M = {m["id"]: m for m in models}
def ratio(a, b):
    if a in M and b in M:
        ma, mb = mean(M[a]["seeds"]), mean(M[b]["seeds"]); sp = max(max(M[x]["seeds"]) - min(M[x]["seeds"]) for x in (a, b))
        P[f"r_{a}_{b}"] = q(abs(ma - mb) / sp, 1)
for a, b in (("plain2", "loop2x3"), ("plain6", "loop6x2")): ratio(a, b)
if "loop2x3_lens6" in P: P["d_full_quick"] = q(float(P["loop2x3_mean"]) - float(P["loop2x3_lens6"]), 2)
if models: P["max_spread"] = q(max(max(m["seeds"]) - min(m["seeds"]) for m in models))
if "loop2x3r_p3" in P: P["d_quick_r_fixed"] = q(float(P["loop2x3r_p3"]) - float(P["loop2x3_p3"]))
pl = sorted([(int(m["id"][5:]), m["mean"]) for m in models if m["id"].startswith("plain")])
if "loop2x3_mean" in P:
    x = float(P["loop2x3_mean"]); txt = None
    for (a, la), (b, lb) in zip(pl, pl[1:]):
        if lb <= x <= la: txt = f"between {a} and {b} different blocks ({q(la)} and {q(lb)})"
    P["loop2x3_vs_plain3"] = txt or "outside the plain models' range"
hc = toy["hc"]
import numpy as np
free = np.array([[1.2, .1], [.1, 1.2]]); ds = np.array([[.9, .1], [.1, .9]])
hcd = dict(free=[round(float((np.linalg.matrix_power(free, l) @ [1, 1])[0]), 4) for l in range(13)],
           ds=[round(float((np.linalg.matrix_power(ds, l) @ [1, 1])[0]), 4) for l in range(13)],
           uneven_a=[round(float((np.linalg.matrix_power(ds, l) @ [3, -1])[0]), 4) for l in range(13)],
           uneven_b=[round(float((np.linalg.matrix_power(ds, l) @ [3, -1])[1]), 4) for l in range(13)])
assert abs(hcd["free"][12] - hc["after12_free"][0]) < 1e-3 and abs(hcd["uneven_a"][12] - hc["uneven_after12"][0][0]) < 1e-3
js = "// written by src/lesson13/make_l13_data.py; do not edit by hand\nwindow.NDD=" + json.dumps(dict(toy=toy, hc=hcd, wren=dict(models=models, passes=passes)), separators=(",", ":")) + ";\n"
open(os.path.join(H, "../parts/22_js_nd_data.js"), "w").write(js)
json.dump(P, open(os.path.join(H, "out/prose.json"), "w"), indent=1, sort_keys=True)
print("models", [m["id"] for m in models], "prose keys", len(P))
