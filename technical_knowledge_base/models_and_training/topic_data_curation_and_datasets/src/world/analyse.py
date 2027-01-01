"""The two decisive checks and the choice of tests, from the saved runs (runs/<name>/result.json).
1. Seed noise: one recipe (FineWeb rows) at seeds 0, 1, 2; for every metric the mean, standard deviation and range.
2. Which tests to keep, by FineWeb2's early-signal rules (arXiv 2506.20920, A.5.1), on those three runs and their
   8 evaluations each:  monotonicity = mean over seeds of Spearman's rho between step and score >= 0.5;
   SNR = at each evaluation, mean over seeds / standard deviation over seeds, averaged over evaluations >= 20;
   non-randomness = (best final score - chance) / mean over the last 5 evaluations of the standard deviation over seeds >= 3.
   (For bits per byte, lower is better: rho is taken on the negative; chance does not apply.)
3. The signal: raw pool, first pipeline and FineWeb rows (2 seeds or more each): gap between means against the seed spread.
usage: analyse.py    writes meta/analysis.json"""
import json, glob, os
import numpy as np
from scipy.stats import spearmanr
import world

runs = {}
for f in glob.glob(world.path("runs", "*", "result.json")):
    r = json.load(open(f)); runs[r["name"]] = r
def group(recipe): return [runs[n] for n in sorted(runs) if runs[n]["recipe"] == recipe and n == f"{recipe}_s{runs[n]['seed']}"]
import eval as E
CHANCE = {t: (0.0 if t == "lambada" else float(np.mean([1 / len(e) for _, e, _ in E.items(t)]))) for t in E.TESTS}   # expected accuracy of a random guess

out = {}
noise = group("fineweb")
metrics = [k for k in noise[0]["final"] if k not in ("step", "tokens")] if noise else []
if len(noise) >= 3:
    fin = {m: np.array([r["final"][m] for r in noise]) for m in metrics}
    out["noise"] = {m: dict(mean=float(v.mean()), sd=float(v.std(ddof=1)), lo=float(v.min()), hi=float(v.max())) for m, v in fin.items()}
    EV = {m: np.array([[e[m] for e in r["evals"]] for r in noise]) for m in metrics}       # seeds x evaluations
    crit = {}
    for m, a in EV.items():
        test = m.rsplit("_", 1)[0]; sign = -1 if m.startswith("bpb") else 1
        rho = float(np.mean([spearmanr(np.arange(a.shape[1]), sign * row).statistic for row in a]))
        sd = a.std(axis=0, ddof=1); snr = float(np.mean(np.abs(a.mean(axis=0)) / np.maximum(sd, 1e-9)))
        ch = CHANCE.get(test) if m.endswith(("_acc", "_pc")) else None
        nonrand = float((a[:, -1].max() - ch) / max(sd[-5:].mean(), 1e-9)) if ch is not None else None
        crit[m] = dict(monotonicity=round(rho, 3), snr=round(snr, 1), non_randomness=None if nonrand is None else round(nonrand, 1),
                       passes=bool(rho >= .5 and snr >= 20 and (nonrand is None or nonrand >= 3)))
    out["criteria"] = crit
    out["kept_tests"] = [t for t in E.TESTS if crit.get(t + "_acc", {}).get("passes")]   # a test is kept when its accuracy passes all three rules
sig = {}
for rc in ["raw", "first", "first_noqual", "fineweb", "first_wet", "raw_wet", "first_wet_q", "first_r", "first_wet_r"]:
    g = group(rc)
    if g: sig[rc] = {m: dict(mean=float(np.mean([r["final"][m] for r in g])), values=[r["final"][m] for r in g]) for m in metrics}
out["recipes"] = sig
# signal: a recipe's mean minus the raw pool's mean, in units of the seed spread (sd over the three noise runs)
PAIRS = [("first", "raw"), ("first_noqual", "raw"), ("fineweb", "raw"), ("first", "fineweb"), ("first_wet_q", "raw_wet"), ("first_wet", "raw_wet"), ("first", "first_r"), ("first_wet_q", "first_wet_r"), ("first", "first_wet_q")]
if "noise" in out:
    out["signal"] = {f"{a}_minus_{b}": {m: dict(diff=sig[a][m]["mean"] - sig[b][m]["mean"], noise_sd=out["noise"][m]["sd"],
                                                 gap_in_sd=(sig[a][m]["mean"] - sig[b][m]["mean"]) / max(out["noise"][m]["sd"], 1e-9),
                                                 separated=bool(min(sig[a][m]["values"]) > max(sig[b][m]["values"]) or max(sig[a][m]["values"]) < min(sig[b][m]["values"])))
                                         for m in metrics} for a, b in PAIRS if a in sig and b in sig}
out["chance"] = CHANCE
json.dump(out, open(world.path("meta", "analysis.json"), "w"), indent=1)
print(json.dumps(out.get("criteria", {}), indent=0)[:3000])
