"""fit_batch.py: fits McCandlish et al.'s relation S = S_min (1 + B_crit / B) to the batch runs (out/batch.json, best
of three peaks per batch), for each target loss; writes out/batch_fit.json. Plain Python 3. Steps to a target are the
first step at which the mean of the last 20 training losses is at or below it (as make_data.py computes them).
S is linear in 1/B: S = S_min + (S_min B_crit) (1/B), fitted by least squares weighted by 1/S^2 (relative error)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
runs = json.load(open(os.path.join(HERE, "out/batch.json")))["runs"]
if os.path.exists(os.path.join(HERE, "out/batch_low.json")):  # review round 1: lower rates for 8, 16 and 32 windows
    runs += json.load(open(os.path.join(HERE, "out/batch_low.json")))["runs"]


def trail(l, n=20):
    out, buf = [], []
    for v in l:
        buf.append(v); buf = buf[-n:]; out.append(sum(buf) / len(buf))
    return out


res = {}
for tg in (3.0, 2.6, 2.3):
    best = {}
    for r in runs:
        sm = trail(r["loss"])
        k = next((i + 1 for i, v in enumerate(sm) if i >= 19 and v <= tg), None)
        if k and (r["batch"] not in best or k < best[r["batch"]][0]):
            best[r["batch"]] = (k, r["peak"])
    xs = sorted(best)
    for bb in xs:  # is the best rate inside the grid tried at this batch (a lower and a higher rate both tried and worse)?
        tried = sorted(r["peak"] for r in runs if r["batch"] == bb)
        best[bb] = best[bb] + (tried[0] < best[bb][1] < tried[-1],)
    w = [1 / best[b][0] ** 2 for b in xs]; X = [1 / b for b in xs]; Y = [best[b][0] for b in xs]
    sw = sum(w); mx = sum(wi * x for wi, x in zip(w, X)) / sw; my = sum(wi * y for wi, y in zip(w, Y)) / sw
    slope = sum(wi * (x - mx) * (y - my) for wi, x, y in zip(w, X, Y)) / sum(wi * (x - mx) ** 2 for wi, x in zip(w, X))
    a = my - slope * mx
    bc = slope / a
    res["%g" % tg] = {"S_min": round(a, 1), "B_crit_windows": round(bc, 1), "B_crit_tokens": round(bc * 256),
                      "E_min_tokens": round(a * bc * 256), "points": {b: {"steps": best[b][0], "tokens": best[b][0] * b * 256,
                      "peak": best[b][1], "bracketed": best[b][2], "fit_steps": round(a * (1 + bc / b))} for b in xs}}
    print(tg, res["%g" % tg]["S_min"], res["%g" % tg]["B_crit_windows"], res["%g" % tg]["E_min_tokens"])
json.dump(res, open(os.path.join(HERE, "out/batch_fit.json"), "w"), indent=1)
