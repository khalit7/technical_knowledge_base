"""analyse.py: every number lesson 1's Reading tab quotes about robin (CPU, a few seconds).

Reads the LLM training course's saved answers (800 per checkpoint: 200 held-out requests x 4 answers at temperature
0.8, answer k of request p seeded 1000 p + k, the same seed for every checkpoint), grades each with the world's word
rule (common.word_score), and writes out/lesson1.json. Also reads lesson 0's judged answers (reads_well, for the
check in section 4) and, when present, out/fresh.json (fresh.py) and out/greedy.json (greedy.py).
Run with the llm_training venv (it imports the world's common.py, which imports torch; no GPU is used):
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python analyse.py
Conventions: a "point" is a percentage point (0.01 of a share). Standard deviations use n - 1 (statistics.stdev).
Resampling uses random.Random with the seed stated beside it.
"""
import json, math, os, random, statistics as st, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402

KB = os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training"))
L0 = os.environ.get("EVAL_L0", os.path.expanduser("~/kb_data/evaluation/l0"))
words = json.load(open(os.path.join(WORLD, "runs/splits.json")))["heldout_words"]
Z, ZB = 1.959964, 0.841621          # two-sided 5% and 80% power
r4 = lambda x: round(x, 4)


def samples(name):
    rows = sorted((json.loads(l) for l in open(os.path.join(KB, f"data/samples_{name}.jsonl"))), key=lambda r: (r["prompt"], r["sample"]))
    assert len(rows) == 800 and [(r["prompt"], r["sample"]) for r in rows] == [(p, k) for p in range(200) for k in range(4)]
    return [r["text"] for r in rows]


def answers_json(path):
    t = json.load(open(path))["texts"]; assert len(t) == 800; return t


SOURCES = {   # name on the page -> where its 800 answers are, and how it was made
    "robin-base": ("samples", "robin-base"), "robin-sft": ("samples", "robin-sft"), "robin-dpo": ("samples", "robin-dpo"),
    "robin-grpo": ("samples", "robin-grpo"),
    "sft-seed1": ("samples", "l8-seed1"), "sft-seed2": ("samples", "l8-seed2"),          # SFT lesson's twins: data-order seed 1, 2
    "dpo-seed1": ("json", "l10/answers_seed1.json"), "dpo-seed2": ("json", "l10/answers_seed2.json"),   # DPO lesson's twins
    "grpo-seed1": ("json", "l11/answers_seed1.json"),                                    # RL lesson's twin
}
texts = {n: (samples(s) if kind == "samples" else answers_json(os.path.join(KB, "data", s))) for n, (kind, s) in SOURCES.items()}
G = {n: [C.word_score(words[i // 4], t)[1] for i, t in enumerate(ts)] for n, ts in texts.items()}
per = {n: [sum(g[4 * k:4 * k + 4]) / 4 for k in range(200)] for n, g in G.items()}   # each request's pass rate over its 4 answers
res = {}

# ---- the checkpoints: score, naive and clustered standard errors, the split of the variance ----
ck = {}
for n, g in G.items():
    p = sum(g) / 800
    m = per[n]
    within = st.mean(x * (1 - x) * 4 / 3 for x in m)       # sampling part: one answer's variance around its request's rate (unbiased with 4 answers)
    between = p * (1 - p) - within                          # question part: the rest of one grade's variance p(1 - p)
    ck[n] = {"score": r4(p), "passes": sum(g), "draws": [sum(g[4 * k + j] for k in range(200)) / 200 for j in range(4)],
             "se_naive_800": r4(math.sqrt(p * (1 - p) / 800)), "se_clustered": r4(st.stdev(m) / math.sqrt(200)),
             "p1p": r4(p * (1 - p)), "within": r4(within), "between": r4(between),
             "hist": [sum(1 for x in m if round(4 * x) == j) for j in range(5)]}
    ck[n]["ratio"] = round(ck[n]["se_clustered"] / ck[n]["se_naive_800"], 2)
    # the standard error for K answers per request on these 200 requests, from the two parts
    ck[n]["se_by_K"] = {K: r4(math.sqrt(max(between, 0) + within / K) / math.sqrt(200)) for K in (1, 2, 4, 8, 16, 1000)}
res["checkpoints"] = ck
for n in ck:
    p = ck[n]["score"]
    ck[n]["hist_equal"] = [round(200 * math.comb(4, j) * p ** j * (1 - p) ** (4 - j), 1) for j in range(5)]

# ---- section 1: one draw of 200 answers, by hand ----
d0 = G["robin-dpo"][0::4]
k0 = sum(d0); p0 = k0 / 200; se0 = math.sqrt(p0 * (1 - p0) / 200)
res["one_draw"] = {"passes": k0, "n": 200, "p": p0, "p1p": r4(p0 * (1 - p0)), "var_over_n": round(p0 * (1 - p0) / 200, 6), "se": r4(se0),
                   "lo": r4(p0 - Z * se0), "hi": r4(p0 + Z * se0), "sd_one_grade": r4(math.sqrt(p0 * (1 - p0)))}
# the same SE written as the code form gives it: standard deviation of the 0/1 grades over sqrt(n)
res["one_draw"]["se_from_stdev"] = r4(st.pstdev(d0) / math.sqrt(200))
# the four draws are on the same 200 requests: their wobble is the sampling part only
for n in ("robin-dpo", "robin-grpo", "robin-sft"):
    m = per[n]
    ck[n]["sd_draw_fixed_requests"] = r4(math.sqrt(ck[n]["within"] / 200))   # sampling part only, on fixed requests
# the 800-answer score's interval, clustered, for robin-dpo and robin-grpo
for n in ("robin-dpo", "robin-grpo"):
    c = ck[n]; c["lo"] = r4(c["score"] - Z * c["se_clustered"]); c["hi"] = r4(c["score"] + Z * c["se_clustered"])

# ---- section 4: paired comparison, robin-grpo minus robin-dpo ----
a, b = per["robin-dpo"], per["robin-grpo"]
dlt = [y - x for x, y in zip(a, b)]
md, sdd = st.mean(dlt), st.stdev(dlt)
sea, seb = st.stdev(a) / math.sqrt(200), st.stdev(b) / math.sqrt(200)
r = st.correlation(a, b)
res["paired"] = {"mean": r4(md), "sd_diff": r4(sdd), "se_paired": r4(sdd / math.sqrt(200)), "se_unpaired": r4(math.sqrt(sea ** 2 + seb ** 2)),
                 "corr": round(r, 3), "z": round(md / (sdd / math.sqrt(200)), 1),
                 "lo": r4(md - Z * sdd / math.sqrt(200)), "hi": r4(md + Z * sdd / math.sqrt(200)),
                 "check_formula": r4(math.sqrt(sea ** 2 + seb ** 2 - 2 * r * sea * seb)),
                 "sd_dpo": r4(st.stdev(a)), "sd_grpo": r4(st.stdev(b)),
                 "naive_unpaired_800": r4(math.sqrt(ck["robin-dpo"]["se_naive_800"] ** 2 + ck["robin-grpo"]["se_naive_800"] ** 2))}
# the small table: eight requests, both checkpoints' passes out of 4
pick = [0, 1, 2, 32, 45, 97, 128, 180]   # chosen by hand from the grid: easy, middling and hard requests (180 is lesson 0's "ice-cream")
res["paired"]["table"] = [{"request": k, "words": words[k], "dpo": round(4 * a[k]), "grpo": round(4 * b[k])} for k in pick]
tb = [(t["grpo"] - t["dpo"]) / 4 for t in res["paired"]["table"]]
res["paired"]["table_stats"] = {"mean_dpo": r4(st.mean(t["dpo"] / 4 for t in res["paired"]["table"])),
                                "mean_grpo": r4(st.mean(t["grpo"] / 4 for t in res["paired"]["table"])),
                                "sd_dpo": r4(st.stdev([t["dpo"] / 4 for t in res["paired"]["table"]])),
                                "sd_grpo": r4(st.stdev([t["grpo"] / 4 for t in res["paired"]["table"]])),
                                "mean_diff": r4(st.mean(tb)), "sd_diff": r4(st.stdev(tb))}
# how the 200 requests fall: same rate on both, grpo higher, dpo higher
res["paired"]["counts"] = {"grpo_higher": sum(1 for x in dlt if x > 1e-9), "same": sum(1 for x in dlt if abs(x) < 1e-9), "dpo_higher": sum(1 for x in dlt if x < -1e-9)}
# the 5 x 5 grid of (dpo passes, grpo passes) out of 4
res["paired"]["grid"] = [[sum(1 for x, y in zip(a, b) if round(4 * x) == i and round(4 * y) == j) for j in range(5)] for i in range(5)]

# lesson 0's open question: reads_well 9 of 40 after SFT, 3 of 40 after GRPO, on the same 40 requests
jd = json.load(open(os.path.join(L0, "judged.json")))
def rw(src):
    return {int(x["prompt"]): bool(x["judge"]["reads_well"]) for x in jd if x["source"] == src}
s_, g_ = rw("robin-sft"), rw("robin-grpo")
assert sorted(s_) == sorted(g_) and len(s_) == 40
dd = [int(g_[k]) - int(s_[k]) for k in sorted(s_)]
res["reads_well"] = {"sft": sum(s_.values()), "grpo": sum(g_.values()), "only_sft": sum(1 for k in s_ if s_[k] and not g_[k]),
                     "only_grpo": sum(1 for k in s_ if g_[k] and not s_[k]), "both": sum(1 for k in s_ if g_[k] and s_[k]),
                     "mean_diff": r4(st.mean(dd)), "sd_diff": r4(st.stdev(dd)), "se_paired": r4(st.stdev(dd) / math.sqrt(40))}
res["reads_well"]["z"] = round(res["reads_well"]["mean_diff"] / res["reads_well"]["se_paired"], 2)
res["reads_well"]["lo"] = r4(res["reads_well"]["mean_diff"] - Z * res["reads_well"]["se_paired"])
res["reads_well"]["hi"] = r4(res["reads_well"]["mean_diff"] + Z * res["reads_well"]["se_paired"])

# ---- section 5: seed twins ----
def pair(x, y):
    d = [v - u for u, v in zip(per[x], per[y])]
    s = st.stdev(d) / math.sqrt(200)
    return {"a": x, "b": y, "diff": r4(st.mean(d)), "se_paired": r4(s), "z": round(st.mean(d) / s, 2), "sd_diff": r4(st.stdev(d))}
seeds = {"SFT": ["robin-sft", "sft-seed1", "sft-seed2"], "DPO": ["robin-dpo", "dpo-seed1", "dpo-seed2"], "GRPO": ["robin-grpo", "grpo-seed1"]}
res["seeds"] = {}
for stage, ns in seeds.items():
    sc = [ck[n]["score"] for n in ns]
    res["seeds"][stage] = {"names": ns, "scores": sc, "range": r4(max(sc) - min(sc)), "sd": r4(st.stdev(sc)),
                           "se_eval": [ck[n]["se_clustered"] for n in ns], "pairs": [pair(ns[0], y) for y in ns[1:]]}
    if len(ns) == 3:
        res["seeds"][stage]["pairs"].append(pair(ns[1], ns[2]))

# ---- section 6: how many requests ----
def n_needed(sd_d, delta):
    return math.ceil(((Z + ZB) * sd_d / delta) ** 2)
def mde(sd_d, n):
    return (Z + ZB) * sd_d / math.sqrt(n)
def power(delta, se):
    nd = st.NormalDist()
    return nd.cdf(delta / se - Z) + nd.cdf(-delta / se - Z)
pw = {}
for lab, (x, y) in {"dpo_grpo": ("robin-dpo", "robin-grpo"), "dpo_twins": ("robin-dpo", "dpo-seed1"), "sft_twins": ("robin-sft", "sft-seed1")}.items():
    sd_d = pair(x, y)["sd_diff"]
    pw[lab] = {"sd_diff": sd_d, "n_for_3pts": n_needed(sd_d, 0.03), "mde_200": r4(mde(sd_d, 200)), "power_3pts_200": round(power(0.03, sd_d / math.sqrt(200)), 3)}
# an unpaired comparison at robin-dpo's level, one answer per request: sd of the difference sqrt(2 p (1 - p))
p = ck["robin-dpo"]["score"]
pw["unpaired_one_answer"] = {"sd_diff": r4(math.sqrt(2 * p * (1 - p))), "n_for_3pts": n_needed(math.sqrt(2 * p * (1 - p)), 0.03),
                             "mde_200": r4(mde(math.sqrt(2 * p * (1 - p)), 200))}
pw["miller"] = {"omega2": 1 / 9, "n_for_3pts": n_needed(math.sqrt(1 / 9), 0.03), "exact": round((Z + ZB) ** 2 * (1 / 9) / 0.03 ** 2, 1)}
pw["z_sum"] = round(Z + ZB, 2)
res["power"] = pw

# ---- section 7: the bootstrap ----
rng = random.Random(0)
B = 2000
bm, bd = [], []
for _ in range(B):
    idx = [rng.randrange(200) for _ in range(200)]
    bm.append(st.mean(per["robin-dpo"][i] for i in idx))
    bd.append(st.mean(dlt[i] for i in idx))
bm.sort(); bd.sort()
res["bootstrap"] = {"B": B, "seed": 0, "sd_mean": r4(st.stdev(bm)), "formula_se": ck["robin-dpo"]["se_clustered"],
                    "pct_lo": r4(bm[int(0.025 * B)]), "pct_hi": r4(bm[int(0.975 * B) - 1]),
                    "sd_diff": r4(st.stdev(bd)), "formula_se_diff": res["paired"]["se_paired"],
                    "diff_pct_lo": r4(bd[int(0.025 * B)]), "diff_pct_hi": r4(bd[int(0.975 * B) - 1]),
                    "hist_lo": 0.76, "hist_w": 0.005}
res["bootstrap"]["hist"] = [sum(1 for v in bm if 0.76 + 0.005 * j <= v < 0.76 + 0.005 * (j + 1)) for j in range(24)]
res["bootstrap"]["outside_hist"] = B - sum(res["bootstrap"]["hist"])
# one resample shown by hand: the first resample with seed 1, its first ten requests and its score
r1 = random.Random(1); idx1 = [r1.randrange(200) for _ in range(200)]
res["bootstrap"]["one"] = {"first_requests": idx1[:10], "score": r4(st.mean(per["robin-dpo"][i] for i in idx1)),
                           "distinct": len(set(idx1))}

# ---- closing: how often does a 200-request eval rank the seed twins one way or the other? ----
def flips(x, y, B=2000, seed=0):
    rr = random.Random(seed); d = [v - u for u, v in zip(per[x], per[y])]; c = sig = 0
    for _ in range(B):
        idx = [rr.randrange(200) for _ in range(200)]
        dd = [d[i] for i in idx]; m = st.mean(dd); s = st.stdev(dd) / math.sqrt(200)
        c += m > 0; sig += abs(m) > Z * s
    return {"a": x, "b": y, "b_ahead": round(c / B, 3), "significant": round(sig / B, 3)}
res["flips"] = {"sft": flips("robin-sft", "sft-seed1"), "dpo": flips("robin-dpo", "dpo-seed1"), "grpo": flips("robin-grpo", "grpo-seed1")}

# ---- optional runs ----
fp = os.path.join(HERE, "out/fresh.json")
if os.path.exists(fp):
    fr = json.load(open(fp)); gd, gg = fr["grades"]["robin-dpo"], fr["grades"]["robin-grpo"]
    sets = [(sum(gd[200 * s:200 * s + 200]) / 200, sum(gg[200 * s:200 * s + 200]) / 200) for s in range(len(gd) // 200)]
    pd, pg = sum(gd) / len(gd), sum(gg) / len(gg)
    res["fresh"] = {"n": len(gd), "n_candidates": fr["n_candidates"], "dpo": r4(pd), "grpo": r4(pg), "sets": [[r4(x), r4(y)] for x, y in sets],
                    "sd_sets_dpo": r4(st.stdev(x for x, _ in sets)), "sd_sets_grpo": r4(st.stdev(y for _, y in sets)),
                    "sd_sets_diff": r4(st.stdev(y - x for x, y in sets)),
                    "formula_se_dpo_200": r4(math.sqrt(pd * (1 - pd) / 200)), "formula_se_grpo_200": r4(math.sqrt(pg * (1 - pg) / 200)),
                    "range_dpo": [r4(min(x for x, _ in sets)), r4(max(x for x, _ in sets))],
                    "range_diff": [r4(min(y - x for x, y in sets)), r4(max(y - x for x, y in sets))],
                    "corr_sets": round(st.correlation([x for x, _ in sets], [y for _, y in sets]), 2)}
    dd_ = [y - x for x, y in zip(gd, gg)]
    res["fresh"]["se_paired_200"] = r4(st.stdev(dd_) / math.sqrt(200))
    se_all = st.stdev(dd_) / math.sqrt(len(dd_))      # the rise over all 2,000 fresh requests, paired by request
    res["fresh"]["rise"] = {"mean": r4(st.mean(dd_)), "se": r4(se_all), "lo": r4(st.mean(dd_) - Z * se_all), "hi": r4(st.mean(dd_) + Z * se_all)}
    # the fresh pool's level against the held-out score: is the gap inside the two error bars?
    se_pool = math.sqrt(pd * (1 - pd) / len(gd)); se_ho = ck["robin-dpo"]["se_clustered"]
    res["fresh"]["level_gap"] = {"gap": r4(ck["robin-dpo"]["score"] - pd), "se_pool": r4(se_pool), "se_gap": r4(math.sqrt(se_pool ** 2 + se_ho ** 2)),
                                 "z": round((ck["robin-dpo"]["score"] - pd) / math.sqrt(se_pool ** 2 + se_ho ** 2), 2)}
    res["fresh"]["se_unpaired_200"] = r4(math.sqrt(pd * (1 - pd) / 200 + pg * (1 - pg) / 200))
    # 2,000 random sets of 200 from the 2,000 (without replacement), to compare the spread with the formula
    rr = random.Random(3); sc = []
    for _ in range(2000):
        idx = rr.sample(range(len(gd)), 200); sc.append(sum(gd[i] for i in idx) / 200)
    res["fresh"]["sd_random_sets_dpo"] = r4(st.stdev(sc))
    res["fresh"]["fpc"] = r4(math.sqrt((len(gd) - 200) / (len(gd) - 1)))
gp = os.path.join(HERE, "out/greedy.json")
if os.path.exists(gp):
    gr = json.load(open(gp))
    res["greedy"] = {}
    for n, g in gr["grades"].items():
        q = sum(g) / 200
        res["greedy"][n] = {"score": r4(q), "passes": sum(g), "se": r4(math.sqrt(q * (1 - q) / 200)), "se_stdev": r4(st.stdev(g) / math.sqrt(200))}

# ---- review round 1: the hook's four draws, shared sampling seeds, the parts of the power gain, seed spreads ----
rv = {}
dr = ck["robin-dpo"]["draws"]; sd_pred = math.sqrt(ck["robin-dpo"]["within"] / 200)
rng = random.Random(11); hits = 0; T = 20000
for _ in range(T):          # sampling-only model: each request keeps its observed pass rate, four fresh draws of one answer each
    ds = [sum(1 for x in per["robin-dpo"] if rng.random() < x) / 200 for _ in range(4)]
    hits += max(ds) - min(ds) >= 0.095 - 1e-9
nd = st.NormalDist(); rng = random.Random(12); hn = 0   # the same with each draw normal, sd from the corrected sampling variance
for _ in range(T):
    ds = [nd.inv_cdf(min(max(rng.random(), 1e-12), 1 - 1e-12)) * sd_pred for _ in range(4)]
    hn += max(ds) - min(ds) >= 0.0925   # a 9.5-point range is at least 19 passes of 200: halfway to 18, 18.5 / 200
# pass/fail simulation: true pass rates drawn per request from a beta with robin-dpo's mean and question variance,
# then four draws of one answer per request; a fresh request set each time (round 4)
import numpy as np
g_ = np.random.default_rng(13); pm, qv = ck["robin-dpo"]["score"], ck["robin-dpo"]["between"]; kb = pm * (1 - pm) / qv - 1
hb = 0; TB = 20000
for _ in range(TB // 1000):
    xs = g_.beta(pm * kb, (1 - pm) * kb, (1000, 1, 200))
    cnt = g_.binomial(1, np.broadcast_to(xs, (1000, 4, 200))).sum(2)
    hb += int(np.sum(cnt.max(1) - cnt.min(1) >= 19))
rv["four_draws"] = {"p_range_beta": round(hb / TB, 4), "sd": r4(st.stdev(dr)), "sd_pred": r4(sd_pred), "z_0885": round((0.885 - st.mean(dr)) / sd_pred, 2),
                    "p_range_plugin": round(hits / T, 4), "p_range_normal": round(hn / T, 4)}
def corr(u, v):
    mu, mv = st.mean(u), st.mean(v); su, sv = st.pstdev(u), st.pstdev(v)
    return sum((x - mu) * (y - mv) for x, y in zip(u, v)) / len(u) / (su * sv)
def crn(x, y):   # answer k of request p has seed 1000p + k on every checkpoint: grades with the same seed against different seeds
    A, Bb = G[x], G[y]
    same = st.mean(corr(A[k::4], Bb[k::4]) for k in range(4))
    diff = st.mean(corr(A[k::4], Bb[j::4]) for k in range(4) for j in range(4) if j != k)
    # covariance of the two checkpoints' within-request deviations, per request; removing it gives the spread without shared seeds
    c = st.mean(sum((A[4 * q + k] - per[x][q]) * (Bb[4 * q + k] - per[y][q]) for k in range(4)) / 3 for q in range(200))
    d = [v - u for u, v in zip(per[x], per[y])]; v = st.variance(d); v0 = v + 2 * c / 4
    return {"corr_same_seed": round(same, 3), "corr_other_seed": round(diff, 3), "sd_diff": r4(math.sqrt(v)), "sd_diff_unshared": r4(math.sqrt(v0)),
            "n_3pts_unshared": n_needed(math.sqrt(v0), 0.03), "mde_200_unshared": r4(mde(math.sqrt(v0), 200))}
rv["shared_seeds"] = {"dpo_twins": crn("robin-dpo", "dpo-seed1"), "dpo_grpo": crn("robin-dpo", "robin-grpo"), "sft_twins": crn("robin-sft", "sft-seed1")}
# pairing alone (one answer per request, paired): the sd of single-answer differences, averaged over the 4 answer slots
def k1(x, y):
    s = math.sqrt(st.mean(st.variance([G[y][4 * q + k] - G[x][4 * q + k] for q in range(200)]) for k in range(4)))
    return {"sd": r4(s), "n_3pts": n_needed(s, 0.03)}
rv["paired_one_answer"] = {"dpo_twins": k1("robin-dpo", "dpo-seed1"), "dpo_grpo": k1("robin-dpo", "robin-grpo")}
sa, sb = st.stdev(per["robin-dpo"]), st.stdev(per["robin-grpo"])
rv["unpaired_sd_requests"] = r4(math.sqrt(sa ** 2 + sb ** 2))
# seed spreads: from the unrounded scores; SFT with the eval noise taken out; DPO upper 95% bound (chi-square, 2 degrees of freedom)
sft = [sum(G[n]) / 800 for n in seeds["SFT"]]; dpo_ = [sum(G[n]) / 800 for n in seeds["DPO"]]
# eval noise in a comparison between twins on the same requests (as the paired test sees it): each run's per-request
# deviation from the runs' average, its variance over requests, over 200
avg = [st.mean(per[n][q] for n in seeds["SFT"]) for q in range(200)]
# a run's deviation from the mean of R runs carries only (R - 1) / R of its noise variance, so scale by R / (R - 1)
R_ = len(seeds["SFT"])
noise = st.mean(st.variance([per[n][q] - avg[q] for q in range(200)]) for n in seeds["SFT"]) / 200 * R_ / (R_ - 1)
CHI2_2_025 = 0.0506356   # the 2.5% point of chi-square with 2 degrees of freedom (= -2 ln 0.975)
rv["seed_sd"] = {"sft": r4(st.stdev(sft)), "sft_noise_removed": r4(math.sqrt(max(st.variance(sft) - noise, 0))),
                 "dpo": r4(st.stdev(dpo_)), "dpo_upper95": r4(math.sqrt(2 * st.variance(dpo_) / CHI2_2_025))}
rv["seed_sd"]["sft_noise"] = r4(math.sqrt(noise))
gr_ = [sum(G[n]) / 800 for n in seeds["GRPO"]]
CHI2_1_025 = 0.000982069   # the 2.5% point of chi-square with 1 degree of freedom
rv["seed_sd"]["grpo_upper95"] = r4(math.sqrt(st.variance(gr_) / CHI2_1_025))
# pairing alone through section 5's formula: one answer each, r = the twins' same-seed grade correlation
pa, pb = sum(G["robin-dpo"]) / 800, sum(G["dpo-seed1"]) / 800; rr = rv["shared_seeds"]["dpo_twins"]["corr_same_seed"]
s1 = math.sqrt(pa * (1 - pa) + pb * (1 - pb) - 2 * rr * math.sqrt(pa * (1 - pa) * pb * (1 - pb)))
rv["paired_one_answer"]["formula"] = {"sd": r4(s1), "n_3pts": n_needed(s1, 0.03)}
# round 3: the design table for the twins (robin-dpo against dpo-seed1). Paired, one answer, no shared seeds: answer k of one
# checkpoint against answer j != k of the other (different seeds), the sd of single-answer differences pooled over the 12 slot pairs
x_, y_ = "robin-dpo", "dpo-seed1"
v_un = st.mean(st.variance([G[y_][4 * q + j] - G[x_][4 * q + k] for q in range(200)]) for k in range(4) for j in range(4) if j != k)
s_un = math.sqrt(v_un)
T1_ = rv["shared_seeds"]["dpo_twins"]
rv["design_table"] = [
    {"design": "unpaired, 1 answer", "sd": pw["unpaired_one_answer"]["sd_diff"], "mde_200": pw["unpaired_one_answer"]["mde_200"], "n_3pts": pw["unpaired_one_answer"]["n_for_3pts"], "how": "formula"},
    {"design": "paired, 1 answer, no shared seeds", "sd": r4(s_un), "mde_200": r4(mde(s_un, 200)), "n_3pts": n_needed(s_un, 0.03), "how": "measured (answers with different seeds)"},
    {"design": "paired, 1 answer, shared seeds", "sd": rv["paired_one_answer"]["dpo_twins"]["sd"], "mde_200": r4(mde(rv["paired_one_answer"]["dpo_twins"]["sd"], 200)), "n_3pts": rv["paired_one_answer"]["dpo_twins"]["n_3pts"], "how": "measured"},
    {"design": "paired, 4 answers, no shared seeds", "sd": T1_["sd_diff_unshared"], "mde_200": T1_["mde_200_unshared"], "n_3pts": T1_["n_3pts_unshared"], "how": "estimated (same-seed covariance added back)"},
    {"design": "paired, 4 answers, shared seeds", "sd": pw["dpo_twins"]["sd_diff"], "mde_200": pw["dpo_twins"]["mde_200"], "n_3pts": pw["dpo_twins"]["n_for_3pts"], "how": "measured"},
]
# round 5: exact coverage of the 1.96 (Wald) interval on 200 items near robin-grpo's score
def wald_cov(p, n=200):
    c = 0.0
    for k_ in range(n + 1):
        ph = k_ / n; se_ = math.sqrt(ph * (1 - ph) / n)
        if ph - Z * se_ <= p <= ph + Z * se_:
            c += math.comb(n, k_) * p ** k_ * (1 - p) ** (n - k_)
    return round(c, 4)
rv["wald_coverage_200"] = {"0.956": wald_cov(0.956), "0.965": wald_cov(0.965), "0.818": wald_cov(0.818)}
grid_ = [round(0.94 + 0.001 * i, 3) for i in range(31)]          # 0.940 to 0.970: the coverage jumps as the true score moves
cv_ = [wald_cov(p_) for p_ in grid_]
rv["wald_coverage_200"]["range_094_097"] = [min(cv_), max(cv_)]
res["round1"] = rv

json.dump(res, open(os.path.join(HERE, "out/lesson1.json"), "w"), indent=1)
print(json.dumps(res, indent=1)[:6000])
