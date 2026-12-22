"""Recompute the numbers of the Advanced tab, sections A1 to A4 (stdlib only; the parts of lesson 12's recompute.py that belong to them).
Writes expected.json; check_adv.mjs compares it with what the page's JavaScript computes and with the numbers in the text. Run: python3 src/recompute.py"""
import json, math, os
E = {}


def put(k, v, nd=4):
    E[k] = round(v, nd) if isinstance(v, float) else v
    return v


ln = math.log; z = [2.0, 1.0, 0.0]; ez = [math.exp(v) for v in z]; S = sum(ez); p = [v / S for v in ez]
sig = lambda t: 1 / (1 + math.exp(-t))
put("bern_curv_ln9", sig(ln(9)) * (1 - sig(ln(9))), 3)
# ---------------- section 7: distribution to loss ----------------
put("bce_spam_pos", -ln(0.8), 3); put("bce_spam_neg", -ln(0.2), 3)
put("bce_ratio", ln(0.2) / ln(0.8), 1)
put("gauss_nll", 0.5 * 0.25 + 0.5 * ln(2 * math.pi), 3); put("gauss_const", 0.5 * ln(2 * math.pi), 3)
put("laplace_nll", 0.5 + ln(2), 3)
put("pois_nll", 2 - 3 * ln(2) + ln(6), 3); put("pois_model_part", 2 - 3 * ln(2), 3)
# learned variance: at residual 0.5, best sigma^2 = 0.25
r = 0.5
put("gnll_var1", 0.5 * (ln(1.0) + r * r / 1.0), 4); put("gnll_var025", 0.5 * (ln(0.25) + r * r / 0.25), 4)
# proper scoring: q = 0.7
q = 0.7
logS = lambda rr: -(q * ln(rr) + (1 - q) * ln(1 - rr))
brier = lambda rr: q * (1 - rr) ** 2 + (1 - q) * rr ** 2
absS = lambda rr: q * (1 - rr) + (1 - q) * rr
put("ps_log_07", logS(0.7), 3); put("ps_log_09", logS(0.9), 3); put("ps_log_05", logS(0.5), 3)
put("ps_brier_07", brier(0.7), 3); put("ps_brier_09", brier(0.9), 3)
put("ps_abs_07", absS(0.7), 2); put("ps_abs_10", absS(1.0), 2)

# ---------------- section 8: MLE ----------------
data = [2, 4, 4, 4, 5, 5, 7, 9]
m = sum(data) / len(data); put("mle_mean", m, 1)
put("mle_var", sum((x - m) ** 2 for x in data) / len(data), 3)
put("unb_var", sum((x - m) ** 2 for x in data) / (len(data) - 1), 3)
put("lik_p3_integral", 0.25, 2)
# ---------------- section 9: MAP ----------------
xs, ys = [1, 2, 3], [2, 3, 7]
sxy = sum(a * b for a, b in zip(xs, ys)); sxx = sum(a * a for a in xs)
put("ridge_mle", sxy / sxx, 3); put("ridge_map", sxy / (sxx + 1), 3)
put("map_coin", (2 + 3 - 1) / (2 + 2 + 3 - 2), 2)
put("map_logit_coin", 5 / 7, 3)
# Dirichlet smoothing of bigram counts
cnt = [3, 1, 0]
E["bigram_mle"] = [round(c / sum(cnt), 3) for c in cnt]
E["bigram_add1"] = [round((c + 1) / (sum(cnt) + 3), 3) for c in cnt]

# ---------------- section 10: Beta-Bernoulli coin ----------------
flips = "HHHTHHTHTHHT"
E["coin_flips"] = flips

def beta_cdf(x, a, b, n=4000):
    # Simpson on [0, x] of the Beta density (same rule as the page's JS)
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    lB = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    f = lambda t: math.exp((a - 1) * ln(t) + (b - 1) * ln(1 - t) - lB) if 0 < t < 1 else (0.0 if (t <= 0 and a > 1) or (t >= 1 and b > 1) else 1.0 / math.exp(lB))
    h = x / n; s = f(0) + f(x)
    for i in range(1, n): s += (4 if i % 2 else 2) * f(i * h)
    return s * h / 3

def beta_q(qq, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if beta_cdf(mid, a, b) < qq: lo = mid
        else: hi = mid
    return (lo + hi) / 2

steps = []; h = t = 0; cum_b = 0.0; cum_m = 0.0
for i in range(len(flips) + 1):
    a, b = 2 + h, 2 + t; n = h + t
    row = {"n": n, "h": h, "t": t, "a": a, "b": b,
           "mle": None if n == 0 else round(h / n, 3),
           "map": round((a - 1) / (a + b - 2), 3), "mean": round(a / (a + b), 3),
           "lo": round(beta_q(0.025, a, b), 3), "hi": round(beta_q(0.975, a, b), 3),
           "cum_bayes": round(cum_b, 3), "cum_mle": (None if math.isinf(cum_m) else round(cum_m, 3))}
    steps.append(row)
    if i < len(flips):
        pb = a / (a + b); pm = 0.5 if n == 0 else h / n
        if flips[i] == "H":
            cum_b += -ln(pb); cum_m += (math.inf if pm == 0 else -ln(pm)); h += 1
        else:
            cum_b += -ln(1 - pb); cum_m += (math.inf if pm == 1 else -ln(1 - pm)); t += 1
E["coin_steps"] = steps
put("coin3_post_sd", math.sqrt(5 * 2 / (49 * 8)), 3)
put("coin3_tails_bayes", -ln(2 / 7), 3)
# evidence: sum of sequential log losses equals -ln of the marginal likelihood
lBf = lambda a, b: math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
put("coin_neg_log_evidence", -(lBf(2 + 8, 2 + 4) - lBf(2, 2)), 3)
put("rule_succession_3of3", (3 + 1) / (3 + 2), 1)

# ---------------- calibration (real models, from inputs/calibration.json) ----------------
here = os.path.dirname(os.path.abspath(__file__))
cp = os.path.join(here, "inputs", "calibration.json")
if os.path.exists(cp):
    C = json.load(open(cp)); E["calib"] = {}
    for mk, M in C["models"].items():
        out = {}
        for T, d in M["per_T"].items():
            n = sum(b[0] for b in d["bins"])
            ece = sum(abs(b[1] - b[2]) for b in d["bins"]) / n
            out[T] = {"ece": round(ece, 4), "nll": round(d["nll"], 4)}
        bestT = min(M["per_T"], key=lambda T: M["per_T"][T]["nll"])
        E["calib"][mk] = {"T1": out["1.0"], "bestT": bestT, "best": out[bestT],
                          "acc": round(M["top1_acc"], 4), "tokens": M["tokens"]}

here = os.path.dirname(os.path.abspath(__file__))
E["temps"] = {}
for T in [0.1, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 5, 10]:
    e = [math.exp(v / T) for v in z]; s_ = sum(e); q = [v / s_ for v in e]
    E["temps"]["%g" % T] = {"p": [round(v, 3) for v in q], "H": round(-sum(v * ln(v) for v in q if v > 0), 3)}
E["map3d"] = {"mle": [.75, .25, 0], "map": [round(v / 7, 3) for v in (4, 2, 1)], "mean": [.5, .3, .2], "nll_sat_map": round(ln(7), 3), "nll_sat_mean": round(-ln(.2), 3)}
json.dump(E, open(os.path.join(here, "expected.json"), "w"), indent=1)
