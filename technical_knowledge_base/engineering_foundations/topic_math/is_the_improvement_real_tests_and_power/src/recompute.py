"""Every number of the Advanced tab's tests (sections A1 to A3, from lesson 16's page) and a few cells of the Power lab: writes expected.json and
parts/20_js_adv_data.js (the trimmed window.SD of lesson 16's page). check_adv.mjs compares the page with expected.json.
Run from src/:  ~/kb_data/math/venv/bin/python -B recompute.py"""
import json, math, os
import numpy as np
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__))
S = {k: json.load(open(os.path.join(HERE, "inputs", "sims_%s.json" % k))) for k in ("grid", "peek")}
E = {}
def put(k, v, nd=4):
    E[k] = round(float(v), nd) if isinstance(v, (float, np.floating)) else v
    return v
Phi = stats.norm.cdf; z975 = stats.norm.ppf(0.975)
# ---- section 7 and 8: tests ----
put("coin_one", 11 / 1024, 5); put("coin_two", 22 / 1024, 4)
put("mcn1_chi", 25 / 55, 4); put("mcn1_p", stats.chi2.sf(25 / 55, 1), 3)
put("mcn2_chi", 225 / 45, 2); put("mcn2_p", stats.chi2.sf(5.0, 1), 4)
put("mcn2_cc", 196 / 45, 3); put("mcn2_cc_p", stats.chi2.sf(196 / 45, 1), 4)
put("mcn2_exact", min(1.0, 2 * stats.binom.cdf(15, 45, 0.5)), 4)
put("chi_crit", stats.chi2.ppf(0.95, 1), 2)
put("paired_se", math.sqrt(55 - 25 / 500) / 500, 5); put("paired_hw", z975 * math.sqrt(55 - 25 / 500) / 500, 4)
put("unpaired_se", math.sqrt(2 * 0.25 / 500), 4); put("unpaired_hw196", z975 * math.sqrt(2 * 0.25 / 500), 4)
put("unpaired_hw2", 2 * math.sqrt(2 * 0.25 / 500), 4)
# power and sample size: two-sided z test, effect 0.5 sd, power 0.8
zb = stats.norm.ppf(0.8); put("z80", zb, 4)
put("n_power", ((z975 + zb) / 0.5) ** 2, 2)
put("power_n30_d05", Phi(0.5 * math.sqrt(30) - z975) + Phi(-0.5 * math.sqrt(30) - z975), 3)
# permutation: the sign-flip test on the 8 differences used on the page
dif = np.array([0.31, -0.12, 0.25, 0.40, 0.05, 0.18, -0.07, 0.22])
obs = dif.mean(); cnt = 0
for mask in range(256):
    sg = np.array([1 if (mask >> i) & 1 == 0 else -1 for i in range(8)])
    if abs((sg * dif).mean()) >= abs(obs) - 1e-12: cnt += 1
put("perm_mean", obs, 4); put("perm_count", cnt, 0); put("perm_p", cnt / 256, 4)
tt = stats.ttest_1samp(dif, 0.0); put("perm_t", tt.statistic, 3); put("perm_t_p", tt.pvalue, 4)
# multiple comparisons
put("fwer20", 1 - 0.95 ** 20, 4); put("bonf20", 0.05 / 20, 4)
pv = [0.001, 0.008, 0.012, 0.019, 0.030, 0.041, 0.045, 0.21, 0.50, 0.80]; m = len(pv)
put("mc_raw", sum(v < 0.05 for v in pv), 0); put("mc_bonf", sum(v <= 0.05 / m for v in pv), 0)
holm = 0
for k, v in enumerate(sorted(pv)):
    if v <= 0.05 / (m - k): holm += 1
    else: break
put("mc_holm", holm, 0)
bh = max([k + 1 for k, v in enumerate(sorted(pv)) if v <= (k + 1) * 0.05 / m] or [0]); put("mc_bh", bh, 0)
E["peek"] = S["peek"]["rate"]
# A/B test, two proportions: baseline 10%, detect +1 point and +0.5 point
p1, p2 = 0.10, 0.11
put("ab_n_per_arm", (z975 + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2, 0)
put("ab_n_per_arm_half", (z975 + zb) ** 2 * (p1 * (1 - p1) + 0.105 * (1 - 0.105)) / 0.005 ** 2, 0)
put("ab_n_per_arm_raw", (z975 + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2, 3)
put("ab_n_per_arm_half_raw", (z975 + zb) ** 2 * (p1 * (1 - p1) + 0.105 * (1 - 0.105)) / 0.005 ** 2, 3)
put("ab_zsum2", (z975 + zb) ** 2, 3)
put("power_n32_d05", Phi(0.5 * math.sqrt(32) - z975) + Phi(-0.5 * math.sqrt(32) - z975), 3)
put("power_n10_d05", Phi(0.5 * math.sqrt(10) - z975) + Phi(-0.5 * math.sqrt(10) - z975), 3)
put("power_n100_d05", Phi(0.5 * math.sqrt(100) - z975) + Phi(-0.5 * math.sqrt(100) - z975), 3)
ev1 = 10 * math.gamma(10) * math.gamma(2) / math.gamma(12); put("bf_post_h0", 1 / (1 + ev1 / (10 / 1024)), 3)   # the coin: even prior odds, any bias equally likely
for d in ("normal", "lognormal"):
    for m in ("t", "bca"): put(f"grid_{d}_5_{m}", S["grid"]["dists"][d]["by_n"]["5"][m]["cov"])
json.dump(E, open(os.path.join(HERE, "expected.json"), "w"), indent=1)
SD = {**S, "ex": {"perm": dif.tolist(), "pv": pv}}
open(os.path.join(HERE, "parts", "20_js_adv_data.js"), "w").write("// Written by recompute.py from inputs/sims_grid.json and sims_peek.json (sims.py, seeded): the Advanced tab and the Power lab\nwindow.SD=" + json.dumps(SD, separators=(",", ":")) + ";\n")
print(len(E), "numbers")
