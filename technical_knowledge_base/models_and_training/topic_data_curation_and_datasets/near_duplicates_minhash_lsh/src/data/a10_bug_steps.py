"""Lesson 6, review round 2: checks each step of the bug's mechanism on random 32-bit x (no world data needed).
(b) with A, B below 2^31: A*x + B < 4P, so mod P subtracts P at most 3 times; how much order survives (Spearman of x vs value).
(c) the share of 112 functions whose minimum falls on the shingle with the smallest x, for a page of 300 shingles.
(e) with the 32-bit cut: P = 2^61 - 1 is -1 mod 2^32, so the kept value is (A*x + B + k) mod 2^32: order gone.
Also: in the fixed code the uint64 product A*x wraps around 2^64 before mod P. Writes out/bug_steps.json."""
import json, os
import numpy as np
P = (1 << 61) - 1
rng = np.random.default_rng(1)
A = rng.integers(1, 1 << 31, 112, dtype=np.uint64); B = rng.integers(0, 1 << 31, 112, dtype=np.uint64)
def rank(v): return np.argsort(np.argsort(v))
res = {}
xs = rng.integers(0, 1 << 32, 300, dtype=np.uint64)
with np.errstate(over="ignore"):
    raw = np.outer(xs, A) + B                              # exact: below 2^63 + 2^31, no wrap
    assert int(max(int(a) * ((1 << 32) - 1) + int(b) for a, b in zip(A, B))) < (1 << 64)
    k = raw // np.uint64(P)                                # how many times mod P subtracts P
    v = raw % np.uint64(P); m = v & np.uint64(0xFFFFFFFF)
res["max_subtractions"] = int(k.max())
res["share_functions_never_subtract_on_this_page"] = round(float((k.max(axis=0) == 0).mean()), 3)
rx = rank(xs)
res["spearman_x_vs_modP_mean"] = round(float(np.mean([np.corrcoef(rx, rank(v[:, t]))[0, 1] for t in range(112)])), 3)
res["spearman_x_vs_cut_mean"] = round(float(np.mean([np.corrcoef(rx, rank(m[:, t]))[0, 1] for t in range(112)])), 3)
res["share_min_on_smallest_x_no_cut"] = round(float((v.argmin(axis=0) == xs.argmin()).mean()), 3)
res["distinct_winners_no_cut"] = int(len(set(v.argmin(axis=0).tolist())))
res["distinct_winners_cut"] = int(len(set(m.argmin(axis=0).tolist())))
assert ((m.astype(object) - ((raw.astype(object) + k.astype(object)) % (1 << 32))) == 0).all()   # cut = (A x + B + k) mod 2^32
res["cut_equals_Ax_plus_B_plus_k_mod_2^32"] = True
A2 = rng.integers(1, P, 112, dtype=np.uint64)
res["fixed_code_product_wraps_2^64_share"] = round(float(np.mean([int(a) * int(x) >= (1 << 64) for a in A2[:20] for x in xs[:50]])), 3)
json.dump(res, open(os.path.expanduser("~/kb_data/data/l6/out/bug_steps.json"), "w"), indent=1); print(res)

# where each function's minimum falls, without the cut: the smallest x, or the smallest x just past one of its wrap points
# (where k, the number of subtractions, steps up). Checked for pages of 300 and 1,000 random shingles.
for n in (300, 1000):
    xs = np.sort(rng.integers(0, 1 << 32, n, dtype=np.uint64))
    with np.errstate(over="ignore"):
        raw = np.outer(xs, A) + B; k = raw // np.uint64(P); v = raw % np.uint64(P)
    w = v.argmin(axis=0); ok = 0
    for t in range(112):
        starts = [0] + [i for i in range(1, n) if k[i, t] != k[i - 1, t]]   # first shingle of each stretch with one k
        ok += int(w[t] in starts)
    res[f"n{n}_min_at_smallest_x_or_first_past_a_wrap"] = round(ok / 112, 3)
    res[f"n{n}_share_min_on_smallest_x"] = round(float((w == 0).mean()), 3)
    res[f"n{n}_distinct_winners"] = int(len(set(w.tolist())))
json.dump(res, open(os.path.expanduser("~/kb_data/data/l6/out/bug_steps.json"), "w"), indent=1); print(res)

# why about half: with A below 2^31 a page's line passes P k = 0, 1, 2 or 3 times (each about a quarter of the A's),
# and the smallest x competes on equal terms with each of the k stretch starts, so it wins about 1/(k+1) of the time:
# (1 + 1/2 + 1/3 + 1/4) / 4 = 0.521. Checked by simulation on random pages of 300 shingles, 4,000 functions.
rs = np.random.default_rng(7); wins = {0: [], 1: [], 2: [], 3: []}
for _ in range(4000):
    a = np.uint64(rs.integers(1, 1 << 31)); b = np.uint64(rs.integers(0, 1 << 31))
    xs = np.sort(rs.integers(0, 1 << 32, 300, dtype=np.uint64))
    with np.errstate(over="ignore"):
        raw = xs * a + b
    kk = int((raw // np.uint64(P)).max()); wins[kk].append(int((raw % np.uint64(P)).argmin() == 0))
res["half_theory"] = round((1 + 1 / 2 + 1 / 3 + 1 / 4) / 4, 3)
res["half_sim_overall"] = round(float(np.mean(sum(wins.values(), []))), 3)
res["half_sim_by_drops"] = {k: round(float(np.mean(v)), 3) for k, v in wins.items() if v}
res["half_sim_share_by_drops"] = {k: round(len(v) / 4000, 3) for k, v in wins.items()}
json.dump(res, open(os.path.expanduser("~/kb_data/data/l6/out/bug_steps.json"), "w"), indent=1)
print(res["half_theory"], res["half_sim_overall"], res["half_sim_by_drops"], res["half_sim_share_by_drops"])
