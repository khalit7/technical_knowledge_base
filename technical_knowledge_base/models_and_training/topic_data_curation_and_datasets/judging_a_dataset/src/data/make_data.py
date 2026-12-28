"""Every number of the lesson that comes from the world's runs, recomputed from runs/<name>/result.json and checked
against the world's meta/analysis.json. Writes data/l2_data.json and parts/22_js_jd_data.js (the page's data).
Runs used (sparrow, 60,060,800 weights, 160M tokens = 4,882 steps of 32 x 1,024 tokens each):
  fineweb_s0..s2   FineWeb rows (v1.4.0) of the pool's 200 WARCs, seeds 0, 1, 2: the noise runs
  first_wet_s0,s1  the first pipeline's stages 1 to 6 (up to MinHash) on Common Crawl's WET text
  raw_wet_s0,s1    a random 6% of the pool's WET pages, nothing removed
usage: python make_data.py   (world venv: numpy, scipy; $DC_WORLD or ~/kb_data/data/world)"""
import json, math, os, sys
import numpy as np
from scipy.stats import spearmanr, chi2
W = os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/world"))
HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = {"fineweb": [0, 1, 2], "first_wet": [0, 1], "raw_wet": [0, 1]}
TESTS = ["hellaswag", "arc_easy", "piqa", "sciq", "lambada", "winogrande", "copa"]
KEPT = ["hellaswag", "arc_easy", "piqa", "sciq"]
REFS = ["bpb_c4_domains", "bpb_wikipedia", "bpb_fineweb_edu"]
MET = REFS + [f"{t}_{k}" for t in TESTS for k in ("acc", "pc", "cp")]
A = json.load(open(os.path.join(W, "meta", "analysis.json")))
CH = A["chance"]

R = {rc: [json.load(open(os.path.join(W, "runs", f"{rc}_s{s}", "result.json"))) for s in ss] for rc, ss in RUNS.items()}
for rc, rs in R.items():
    for r in rs:
        assert r["steps"] == 4882 and r["tokens"] == 159973376 and r["weights"] == 60060800 and r["batch_tokens"] == 32768, r["name"]
        assert len(r["evals"]) == 8 and r["evals"][-1]["step"] == 4882, r["name"]
        assert r["seed"] == r["data_seed"], r["name"]

def fin(rc, m): return np.array([r["final"][m] for r in R[rc]])

# 1. seed noise on FineWeb rows (3 seeds), sd with n-1
noise = {}
for m in MET:
    v = fin("fineweb", m); sd = float(v.std(ddof=1))
    noise[m] = dict(values=v.tolist(), mean=float(v.mean()), sd=sd)
    assert abs(sd - A["noise"][m]["sd"]) < 1e-12 and abs(v.mean() - A["noise"][m]["mean"]) < 1e-12, m
# 95% interval for the true sd from 3 seeds (2 degrees of freedom): sd * sqrt(2 / chi2 quantile)
ci = [math.sqrt(2 / chi2.ppf(0.975, 2)), math.sqrt(2 / chi2.ppf(0.025, 2))]

# 2. FineWeb2's three rules on the three noise runs' 8 evaluations (as the world's analyse.py), recomputed
crit = {}
for m in MET:
    a = np.array([[e[m] for e in r["evals"]] for r in R["fineweb"]])
    sign = -1 if m.startswith("bpb") else 1; test = m.rsplit("_", 1)[0]
    rho = float(np.mean([spearmanr(np.arange(8), sign * row).statistic for row in a]))
    sd = a.std(axis=0, ddof=1); snr = float(np.mean(np.abs(a.mean(axis=0)) / np.maximum(sd, 1e-9)))
    ch = CH.get(test) if m.endswith(("_acc", "_pc")) else None
    nr = float((a[:, -1].max() - ch) / max(sd[-5:].mean(), 1e-9)) if ch is not None else None
    crit[m] = dict(monotonicity=round(rho, 3), snr=round(snr, 1), non_randomness=None if nr is None else round(nr, 1),
                   passes=bool(rho >= .5 and snr >= 20 and (nr is None or nr >= 3)))
    w = A["criteria"][m]
    assert (crit[m]["monotonicity"], crit[m]["snr"], crit[m]["non_randomness"], crit[m]["passes"]) == (w["monotonicity"], w["snr"], w["non_randomness"], w["passes"]), (m, crit[m], w)
assert [t for t in TESTS if crit[t + "_acc"]["passes"]] == KEPT == A["kept_tests"]

# 3. comparisons: mean difference in units of the POOLED seed spread of the two recipes (each with its own seeds;
# the course rule since review round 1); gap_fw_sd keeps the old unit (FineWeb's spread) for the review record
def cmp(a, b):
    out = {}
    for m in MET:
        va, vb = fin(a, m), fin(b, m); d = float(va.mean() - vb.mean())
        sa, sb = float(va.std(ddof=1)), float(vb.std(ddof=1))
        sp = math.sqrt(((len(va) - 1) * sa ** 2 + (len(vb) - 1) * sb ** 2) / (len(va) + len(vb) - 2))
        out[m] = dict(a=float(va.mean()), b=float(vb.mean()), va=va.tolist(), vb=vb.tolist(), sd_a=sa, sd_b=sb, sd_pooled=sp,
                      diff=d, gap_sd=d / sp, gap_fw_sd=d / noise[m]["sd"],
                      separated=bool(va.min() > vb.max() or va.max() < vb.min()))
    return out
C = {"first_wet_vs_raw_wet": cmp("first_wet", "raw_wet"), "fineweb_vs_first_wet": cmp("fineweb", "first_wet")}
for k, v in A["signal"]["first_wet_minus_raw_wet"].items():
    assert abs(v["diff"] - C["first_wet_vs_raw_wet"][k]["diff"]) < 1e-12, k

# 4. the recipes: documents, tokens, share read in 160M tokens
rec = {}
for rc in RUNS:
    idx = np.fromfile(os.path.join(W, "tok", rc + ".idx"), dtype=np.int64)
    r0 = R[rc][0]
    rec[rc] = dict(docs=int(len(idx) - 1), tokens=int(r0["recipe_tokens"]), epochs=float(r0["epochs"]))
    assert int(idx[-1]) == r0["recipe_tokens"], rc
N, D = 60060800, 159973376
data = dict(
    _about="written by src/data/make_data.py from the world's runs; do not edit by hand",
    sparrow=dict(weights=N, tokens=D, steps=4882, batch=32, ctx=1024, flops_6ND=6 * N * D),
    recipes=rec, noise=noise, sd_ci95_factors=ci, criteria=crit, chance=CH, comparisons=C,
    runs={rc: [dict(seed=r["seed"], final={m: r["final"][m] for m in MET},
                    evals=[dict(tokens=e["tokens"], step=e["step"], **{m: e[m] for m in MET}) for e in r["evals"]]) for r in rs]
          for rc, rs in R.items()})
json.dump(data, open(os.path.join(HERE, "l2_data.json"), "w"), indent=1)

# the page's data part: rounded to 6 decimals, plus runs in the world drawings' format (DCW_DATA.runs)
def rnd(x):
    if isinstance(x, float): return float(f"{x:.6g}") if abs(x) < 1 else round(x, 6)
    if isinstance(x, dict): return {k: rnd(v) for k, v in x.items()}
    if isinstance(x, list): return [rnd(v) for v in x]
    return x
LAB = {"fineweb": ("FineWeb rows", "--c6"), "first_wet": ("WET pipeline", "--mute"), "raw_wet": ("raw pool, WET text", "--c4")}
dcw = {rc: dict(label=LAB[rc][0], color=LAB[rc][1], seeds=[dict(seed=r["seed"], final=r["final"], evals=r["evals"], losses=[]) for r in data["runs"][rc]]) for rc in RUNS}
page = dict(sparrow=data["sparrow"], recipes=rec, noise={m: dict(mean=v["mean"], sd=v["sd"]) for m, v in noise.items()},
            criteria=crit, chance=CH, comparisons=C, dcw_runs=dcw, sd_ci95_factors=ci)
js = "// written by src/data/make_data.py from the world's runs (runs/*/result.json); do not edit by hand\nwindow.JD=" + json.dumps(rnd(page), separators=(",", ":")) + ";\n"
open(os.path.join(HERE, "..", "parts", "22_js_jd_data.js"), "w").write(js)

# what the lesson quotes, printed for checking
f = lambda x, n=4: f"{x:.{n}f}"
print("noise sd:", {m: f(noise[m]["sd"]) for m in REFS + [t + "_pc" for t in KEPT]})
print("C4 seeds:", noise["bpb_c4_domains"]["values"], "sd CI factors", [round(x, 3) for x in ci])
for k, c in C.items():
    print(k); [print("  ", m, f(c[m]["a"]), f(c[m]["b"]), f(c[m]["diff"]), "sdA", f(c[m]["sd_a"],5), "sdB", f(c[m]["sd_b"],5), "pooled", f(c[m]["sd_pooled"],5), "gap", round(c[m]["gap_sd"], 1), "fw", round(c[m]["gap_fw_sd"], 1), c[m]["separated"]) for m in REFS + [t + s for t in KEPT for s in ("_pc", "_acc")]]
print("recipes", rec, "6ND", 6 * N * D)
for t in TESTS: print(t, {k: crit[t + k] for k in ("_acc", "_pc")})
print("js bytes", len(js))
