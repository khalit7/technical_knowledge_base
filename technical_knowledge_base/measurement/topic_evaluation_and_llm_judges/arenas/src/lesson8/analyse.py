"""analyse.py: every number lesson 8's Reading and Advanced tabs quote (CPU, about a minute; numpy, pandas for MT-Bench).

Inputs (outside the repository unless noted):
  $EVAL_L8/items.json                 prepare.py: eight players' 800 answers each, the word rule's grade and the length
  out/schedule.json, judge_cache.jsonl  claude_judge.py: Claude's battles (this folder) and lesson 6's cache (read only)
  $EVAL_L5/raw/mtb_human.parquet       MT-Bench human judgments (lmsys/mt_bench_human_judgments, CC BY 4.0), lesson 5's download
  $EVAL_L5/raw/mtb_gpt4_pair.parquet   the same dataset's released GPT-4 pairwise judgments
Writes out/lesson8.json.
Run: OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/inference/venv_sglang/bin/python analyse.py   (numpy 2.3.5, scipy, pandas)
Conventions: a vote is (i, j, s), s = 1 if i won, 0 if j won, 0.5 for a tie. Ratings on the chess scale with robin-sft
pinned at 1500 (MT-Bench: gpt-3.5-turbo at 1000). Bootstrap: B = 1000 resamples with numpy default_rng(seed) as stated.
"""
import collections, json, math, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bt  # noqa: E402

OUT8 = os.environ.get("EVAL_L8", os.path.expanduser("~/kb_data/evaluation/l8"))
L5 = os.environ.get("EVAL_L5", os.path.expanduser("~/kb_data/evaluation/l5"))
L6C = os.path.normpath(os.path.join(HERE, "../../../llm_as_judge/src/lesson6/judge_cache.jsonl"))
r1 = lambda x: round(float(x), 1)
r3 = lambda x: round(float(x), 3)
B = 1000
res = {}

items = json.load(open(os.path.join(OUT8, "items.json")))
PL = items["players"]

# ======================================================================================================
# Claude's arena: five players, 320 battles (100 read from lesson 6's cache, 220 new)
# ======================================================================================================
CN = ["robin-base", "robin-sft", "robin-dpo", "robin-grpo", "no-brake"]
CI = {n: i for i, n in enumerate(CN)}
ANCH = CI["robin-sft"]
S = json.load(open(os.path.join(HERE, "out/schedule.json")))
cache = {}
for f in (L6C, os.path.join(HERE, "judge_cache.jsonl")):
    for line in open(f):
        r = json.loads(line)
        cache[r["key"]] = r
CV, CP, CLEN = [], [], []
verdicts = collections.Counter()
for b in S:
    v = cache[b["key"]]["verdict"]
    verdicts[v] += 1
    CV.append((CI[b["A"]], CI[b["B"]], {"A": 1.0, "B": 0.0, "C": 0.5}[v]))
    CP.append(b["p"])
    CLEN.append((PL[b["A"]]["len"][4 * b["p"]], PL[b["B"]]["len"][4 * b["p"]]))
CP = np.array(CP)
new_calls = sum(1 for _ in open(os.path.join(HERE, "judge_cache.jsonl")))
secs = [json.loads(l)["seconds"] for l in open(os.path.join(HERE, "judge_cache.jsonl"))]
res["claude_calls"] = {"battles": len(S), "reused_from_lesson6": sum(b["reuse"] for b in S), "new_calls": new_calls,
                       "verdicts": dict(verdicts), "mean_seconds": r1(sum(secs) / len(secs) * 10) / 10,
                       "a_wins_share": r3(verdicts["A"] / len(S))}


def matrix(votes, n):
    W = np.zeros((n, n)); N = np.zeros((n, n))
    for i, j, s in votes:
        W[i, j] += s; W[j, i] += 1 - s; N[i, j] += 1; N[j, i] += 1
    return W, N


W, N = matrix(CV, 5)
raw = {CN[i]: r3(W[i].sum() / N[i].sum()) for i in range(5)}
res["claude_matrix"] = {"names": CN, "wins": W.tolist(), "battles": N.astype(int).tolist(), "raw_win_rate": raw,
                        "battles_per_player": {CN[i]: int(N[i].sum()) for i in range(5)},
                        "wins_per_player": {CN[i]: float(W[i].sum()) for i in range(5)}}
X, y = bt.design(CV, 5)
R, _ = bt.fit(X, y, 5, anchor=ANCH)
R = R + 500                                   # robin-sft at 1500
res["claude_bt"] = {CN[i]: r1(R[i]) for i in range(5)}
# which battles make the full fit differ from section 2's three-player fit: refit without one pair's battles
def _refit_without(pair):
    vs = [v for v in CV if {v[0], v[1]} != pair]
    Xd, yd = bt.design(vs, 5); Rd, _ = bt.fit(Xd, yd, 5, anchor=ANCH)
    return {CN[i]: r1(Rd[i] + 500) for i in (CI["robin-dpo"], CI["robin-grpo"])}
res["claude_bt_without"] = {"sft-base": _refit_without({CI["robin-sft"], CI["robin-base"]}),
                            "sft-nobrake": _refit_without({CI["robin-sft"], CI["no-brake"]})}
# the full fit built up in steps: the three players alone, then no-brake's battles, then robin-base's
def _refit_players(players):
    vs = [v for v in CV if v[0] in players and v[1] in players]
    Xd, yd = bt.design(vs, 5); Rd, _ = bt.fit(Xd, yd, 5, anchor=ANCH)
    return {"battles": len(vs), **{CN[i]: r1(Rd[i] + 500) for i in sorted(players) if i != ANCH}}
_P3 = {CI["robin-sft"], CI["robin-dpo"], CI["robin-grpo"]}
res["claude_steps"] = {"three": _refit_players(_P3), "plus_nobrake": _refit_players(_P3 | {CI["no-brake"]}),
                       "all": _refit_players(_P3 | {CI["no-brake"], CI["robin-base"]})}
res["claude_bt_ranks"] = {CN[i]: k for i, k in enumerate(bt.ranks_of(R))}
# the predicted share against the observed share, every pair
res["claude_fit_check"] = [{"x": CN[i], "y": CN[j], "battles": int(N[i, j]), "observed": r3(W[i, j] / N[i, j]),
                            "predicted": r3(bt.p_win(R[i], R[j]))} for i in range(5) for j in range(i + 1, 5) if N[i, j]]
# a few of the design matrix's rows, for the page's code block
res["claude_design_rows"] = [{"A": CN[CV[k][0]], "B": CN[CV[k][1]], "s": CV[k][2], "p": int(CP[k])} for k in (100, 101, 102)]

# ---- by hand on three players: robin-sft, robin-dpo, robin-grpo (their 120 battles with one another) ----
three = [CI["robin-sft"], CI["robin-dpo"], CI["robin-grpo"]]
W3 = [[W[a, b] for b in three] for a in three]
N3 = [[N[a, b] for b in three] for a in three]
wins3 = [sum(r) for r in W3]
it = bt.mm_by_hand(wins3, N3, 40)
s_final = it[-1]
R3 = [1500 + 400 * math.log10(s) for s in s_final]
res["by_hand"] = {"names": ["robin-sft", "robin-dpo", "robin-grpo"], "wins": W3, "battles": N3, "total_wins": wins3,
                  "iterations": [[round(x, 4) for x in s] for s in it[:4]], "converged": [round(x, 4) for x in s_final],
                  "ratings": [r1(x) for x in R3],
                  "predicted": {f"{a} over {b}": r3(s_final[i] / (s_final[i] + s_final[j]))
                                for i, a in enumerate(["robin-sft", "robin-dpo", "robin-grpo"])
                                for j, b in enumerate(["robin-sft", "robin-dpo", "robin-grpo"]) if j > i},
                  "n_iter_to_4dp": next(k for k in range(1, 40) if max(abs(a - b) for a, b in zip(it[k], it[k - 1])) < 5e-5)}
# the same three by logistic regression on their 120 votes
v3 = [(three.index(i), three.index(j), s) for i, j, s in CV if i in three and j in three]
X3, y3 = bt.design(v3, 3)
R3l, _ = bt.fit(X3, y3, 3, anchor=0)
res["by_hand"]["logreg_ratings"] = [r1(x + 500) for x in R3l]

# ---- Elo: the same 320 votes in 1,000 shuffled orders ----
def elo_runs(votes, n, K, seeds=1000, start=1500.0):
    fin = []
    for sd in range(seeds):
        o = votes[:]
        random.Random(sd).shuffle(o)
        fin.append(bt.elo(o, n, K=K, start=start))
    return np.array(fin)


def elo_summary(fin, names):
    rk = np.array([bt.ranks_of(f) for f in fin])
    return {"min": {names[i]: r1(fin[:, i].min()) for i in range(len(names))},
            "max": {names[i]: r1(fin[:, i].max()) for i in range(len(names))},
            "mean": {names[i]: r1(fin[:, i].mean()) for i in range(len(names))},
            "rank_counts": {names[i]: {str(k): int((rk[:, i] == k).sum()) for k in range(1, len(names) + 1)} for i in range(len(names))},
            "top": {names[i]: int((rk[:, i] == 1).sum()) for i in range(len(names))}}


fin32 = elo_runs(CV, 5, 32)
res["elo"] = {"K": 32, "start": 1500, "orders": 1000, **elo_summary(fin32, CN)}
res["elo"]["as_judged"] = {CN[i]: r1(x) for i, x in enumerate(bt.elo(CV, 5, K=32, start=1500.0))}
res["elo"]["reversed"] = {CN[i]: r1(x) for i, x in enumerate(bt.elo(CV[::-1], 5, K=32, start=1500.0))}
# three orders for the figure: as judged, reversed, shuffled with seed 0; ratings after each vote
def trace(votes, K=32):
    R_ = np.full(5, 1500.0); out = [R_.copy()]
    for i, j, s in votes:
        e = bt.p_win(R_[i], R_[j]); R_[i] += K * (s - e); R_[j] -= K * (s - e); out.append(R_.copy())
    return np.array(out)
sh = CV[:]; random.Random(0).shuffle(sh)
res["elo_traces"] = {"as_judged": trace(CV)[::8].round(1).tolist(), "reversed": trace(CV[::-1])[::8].round(1).tolist(),
                     "shuffled": trace(sh)[::8].round(1).tolist(), "every": 8}
for K in (4, 16, 64):
    f = elo_runs(CV, 5, K, seeds=300)
    res["elo"][f"K{K}"] = {"spread_dpo": r1(f[:, CI["robin-dpo"]].max() - f[:, CI["robin-dpo"]].min()),
                           "mean": {CN[i]: r1(f[:, i].mean()) for i in range(5)}}
res["elo"]["spread_dpo"] = r1(fin32[:, CI["robin-dpo"]].max() - fin32[:, CI["robin-dpo"]].min())

# ---- intervals on Claude's ratings: bootstrap over requests (a battle's request is the unit drawn) ----
def boot_ratings(X, y, n, anchor, groups, seed, off=500.0, Z=None):
    rng = np.random.default_rng(seed)
    ug, gi = np.unique(groups, return_inverse=True)
    out = []
    for _ in range(B):
        cnt = np.bincount(rng.integers(0, len(ug), len(ug)), minlength=len(ug))
        w = cnt[gi].astype(float)
        Rb, _ = bt.fit(X, y, n, anchor, w=w, Z=Z, ridge=1e-6)
        out.append(Rb + off)
    return np.array(out)


def interval_summary(Rb, names, Rhat):
    rk = np.array([bt.ranks_of(r) for r in Rb])
    return {names[i]: {"rating": r1(Rhat[i]), "lo": r1(np.percentile(Rb[:, i], 2.5)), "hi": r1(np.percentile(Rb[:, i], 97.5)),
                       "rank": bt.ranks_of(Rhat)[i],
                       "rank_lo": int(np.percentile(rk[:, i], 2.5, method="lower")), "rank_hi": int(np.percentile(rk[:, i], 97.5, method="higher")),
                       "rank_share": {str(k): r3((rk[:, i] == k).mean()) for k in range(1, len(names) + 1)}}
            for i in range(len(names))}


Rb = boot_ratings(X, y, 5, ANCH, CP, seed=8)
res["claude_intervals"] = interval_summary(Rb, CN, R)
d = Rb[:, CI["robin-dpo"]] - Rb[:, CI["robin-sft"]]
res["claude_intervals"]["dpo_minus_sft"] = {"gap": r1(R[CI["robin-dpo"]] - R[CI["robin-sft"]]), "lo": r1(np.percentile(d, 2.5)), "hi": r1(np.percentile(d, 97.5))}
d = Rb[:, CI["robin-dpo"]] - Rb[:, CI["robin-grpo"]]
res["claude_intervals"]["dpo_minus_grpo"] = {"gap": r1(R[CI["robin-dpo"]] - R[CI["robin-grpo"]]), "lo": r1(np.percentile(d, 2.5)), "hi": r1(np.percentile(d, 97.5)),
                                             "share_above_0": r3((d > 0).mean())}
# robin-base's only points are two ties: in how many refits does neither tie's request come up? (its maximum-likelihood
# rating is then minus infinity, and only bt.py's ridge of 1e-6 on theta stops it); how Claude's battles spread over requests
_rng = np.random.default_rng(8); _ug, _gi = np.unique(CP, return_inverse=True)
_tie_rows = [k for k, (i, j, s) in enumerate(CV) if s == 0.5 and CN[i] == "robin-base" or s == 0.5 and CN[j] == "robin-base"]
_none = 0
for _ in range(B):
    _cnt = np.bincount(_rng.integers(0, len(_ug), len(_ug)), minlength=len(_ug))
    _none += int(all(_cnt[_gi[k]] == 0 for k in _tie_rows))
res["claude_intervals"]["base_no_tie_share"] = r3(_none / B)
res["claude_intervals"]["base_tie_rows"] = len(_tie_rows)
_per = np.bincount(_gi)
res["claude_calls"]["requests_used"] = int(len(_ug))
res["claude_calls"]["battles_per_request"] = {str(k): int((_per == k).sum()) for k in range(1, int(_per.max()) + 1)}

# ---- style control on Claude's votes: the length difference as an extra column ----
la = np.array([a for a, b in CLEN], float); lb = np.array([b for a, b in CLEN], float)
z = (la - lb) / (la + lb + 1)
zs = (z - z.mean()) / z.std()
Rl, g = bt.fit(X, y, 5, anchor=ANCH, Z=zs[:, None])
Rl = Rl + 500
res["claude_style"] = {"gamma": r3(g[0]), "odds_per_sd": r3(math.exp(g[0])), "p_win_plus1sd": r3(1 / (1 + math.exp(-g[0]))),
                       "ratings": {CN[i]: r1(Rl[i]) for i in range(5)}, "ranks": {CN[i]: k for i, k in enumerate(bt.ranks_of(Rl))},
                       "z_sd": r3(z.std()), "z_mean": r3(z.mean()),
                       "mean_len": {n: r1(np.mean(PL[n]["len"][0::4])) for n in CN},
                       "longer_won": int(sum(1 for (i, j, s), (a, b) in zip(CV, CLEN) if a != b and s != 0.5 and ((a > b) == (s == 1)))),
                       "decided_diff_len": int(sum(1 for (i, j, s), (a, b) in zip(CV, CLEN) if a != b and s != 0.5))}
def boot_gamma(X, y, n, anchor, groups, Z, seed):
    rng = np.random.default_rng(seed)
    ug, gi = np.unique(groups, return_inverse=True)
    out = []
    for _ in range(B):
        w = np.bincount(rng.integers(0, len(ug), len(ug)), minlength=len(ug))[gi].astype(float)
        out.append(bt.fit(X, y, n, anchor, w=w, Z=Z)[1][0])
    return [r3(np.percentile(out, 2.5)), r3(np.percentile(out, 97.5))]
res["claude_style"]["gamma_ci"] = boot_gamma(X, y, 5, ANCH, CP, zs[:, None], seed=7)
# within-pair: does the longer story win when both come from the same checkpoint pair? (dpo vs grpo, 80 battles)
dg = [(s if CN[i] == "robin-grpo" else 1 - s, (a if CN[i] == "robin-grpo" else b) - (b if CN[i] == "robin-grpo" else a))
      for (i, j, s), (a, b) in zip(CV, CLEN) if {CN[i], CN[j]} == {"robin-dpo", "robin-grpo"}]
res["claude_style"]["dpo_grpo_longer_wins"] = {"grpo_longer_and_won": sum(1 for s, dl in dg if dl > 0 and s == 1),
                                               "grpo_longer": sum(1 for s, dl in dg if dl > 0),
                                               "grpo_shorter_and_won": sum(1 for s, dl in dg if dl < 0 and s == 1),
                                               "grpo_shorter": sum(1 for s, dl in dg if dl < 0)}

# ======================================================================================================
# The word rule's arena: eight players, every pair on every answer: 28 pairs x 800 = 22,400 votes
# ======================================================================================================
RN = list(PL)          # robin-base, robin-sft, robin-dpo, robin-grpo, sft-seed1, dpo-seed1, grpo-seed1, no-brake
RI = {n: i for i, n in enumerate(RN)}
RV, RP, RK, RLEN = [], [], [], []
for a in range(len(RN)):
    for b2 in range(a + 1, len(RN)):
        ga, gb = PL[RN[a]]["rule"], PL[RN[b2]]["rule"]
        for k in range(800):
            RV.append((a, b2, 0.5 if ga[k] == gb[k] else (1.0 if ga[k] > gb[k] else 0.0)))
            RP.append(k // 4); RK.append(k)
            RLEN.append((PL[RN[a]]["len"][k], PL[RN[b2]]["len"][k]))
RP = np.array(RP)
nR = len(RN)
XR, yR = bt.design(RV, nR)
RR, _ = bt.fit(XR, yR, nR, anchor=RI["robin-sft"])
RR = RR + 500
WR, NR = matrix(RV, nR)
ties = sum(1 for v in RV if v[2] == 0.5)
res["rule"] = {"names": RN, "votes": len(RV), "ties": ties, "tie_share": r3(ties / len(RV)),
               "pass_rate": {n: r3(sum(PL[n]["rule"]) / 800) for n in RN},
               "raw_win_rate": {RN[i]: r3(WR[i].sum() / NR[i].sum()) for i in range(nR)},
               "bt": {RN[i]: r1(RR[i]) for i in range(nR)}, "ranks": {RN[i]: k for i, k in enumerate(bt.ranks_of(RR))}}
# bootstrap: over requests (the unit drawn) against over votes (treating 22,400 votes as independent)
RbP = boot_ratings(XR, yR, nR, RI["robin-sft"], RP, seed=1)
RbV = boot_ratings(XR, yR, nR, RI["robin-sft"], np.arange(len(RV)), seed=2)
res["rule_intervals_requests"] = interval_summary(RbP, RN, RR)
res["rule_intervals_votes"] = interval_summary(RbV, RN, RR)
res["rule_width_ratio"] = {n: r3((np.percentile(RbP[:, i], 97.5) - np.percentile(RbP[:, i], 2.5)) /
                                 (np.percentile(RbV[:, i], 97.5) - np.percentile(RbV[:, i], 2.5))) for i, n in enumerate(RN) if n != "robin-sft"}
for x_, y_ in (("robin-grpo", "no-brake"), ("robin-grpo", "grpo-seed1"), ("robin-dpo", "dpo-seed1"), ("robin-sft", "sft-seed1")):
    dd = RbP[:, RI[y_]] - RbP[:, RI[x_]]
    res.setdefault("rule_gaps", {})[f"{y_} minus {x_}"] = {"gap": r1(RR[RI[y_]] - RR[RI[x_]]), "lo": r1(np.percentile(dd, 2.5)),
                                                           "hi": r1(np.percentile(dd, 97.5)), "share_above_0": r3((dd > 0).mean())}

# ---- ties: half a win (above) against dropping them ----
keep = np.array([v[2] != 0.5 for v in RV])
RR2, _ = bt.fit(XR[keep], yR[keep], nR, anchor=RI["robin-sft"])
RR2 = RR2 + 500
res["rule_ties"] = {"drop": {RN[i]: r1(RR2[i]) for i in range(nR)}, "drop_ranks": {RN[i]: k for i, k in enumerate(bt.ranks_of(RR2))},
                    "kept_votes": int(keep.sum())}
i_d, i_g = RI["robin-dpo"], RI["robin-grpo"]
pair = [v for v in RV if v[0] == i_d and v[1] == i_g]
res["rule_ties"]["dpo_grpo"] = {"votes": len(pair), "dpo": sum(1 for v in pair if v[2] == 1), "grpo": sum(1 for v in pair if v[2] == 0),
                                "ties": sum(1 for v in pair if v[2] == 0.5),
                                "both_pass": sum(1 for a_, b_ in zip(PL["robin-dpo"]["rule"], PL["robin-grpo"]["rule"]) if a_ == b_ == 1),
                                "both_fail": sum(1 for a_, b_ in zip(PL["robin-dpo"]["rule"], PL["robin-grpo"]["rule"]) if a_ == b_ == 0),
                                "pred_half": r3(bt.p_win(RR[i_g], RR[i_d])), "pred_drop": r3(bt.p_win(RR2[i_g], RR2[i_d])),
                                "gap_half": r1(RR[i_g] - RR[i_d]), "gap_drop": r1(RR2[i_g] - RR2[i_d])}
# Davidson's model (a tie parameter nu): P(i) = pi_i / D, P(j) = pi_j / D, P(tie) = nu sqrt(pi_i pi_j) / D, D = pi_i + pi_j + nu sqrt(pi_i pi_j)
def davidson(votes, n, anchor, iters=200):
    th = np.zeros(n); lnu = 0.0
    I_ = np.array([v[0] for v in votes]); J_ = np.array([v[1] for v in votes]); s_ = np.array([v[2] for v in votes])
    win, loss, tie = s_ == 1, s_ == 0, s_ == 0.5
    def nll(params):
        t = np.concatenate([params[:anchor], [0.0], params[anchor:n - 1]]); ln = params[-1]
        a, b_ = t[I_], t[J_]; m = (a + b_) / 2
        logD = np.logaddexp(np.logaddexp(a, b_), ln + m)
        return -(np.sum(a[win] - logD[win]) + np.sum(b_[loss] - logD[loss]) + np.sum(ln + m[tie] - logD[tie]))
    from scipy.optimize import minimize
    r = minimize(nll, np.zeros(n), method="L-BFGS-B")
    t = np.concatenate([r.x[:anchor], [0.0], r.x[anchor:n - 1]])
    return 1500 + bt.SCALE * t, math.exp(r.x[-1])
try:
    Rd, nu = davidson(RV, nR, RI["robin-sft"])
    res["rule_ties"]["davidson"] = {"ratings": {RN[i]: r1(Rd[i]) for i in range(nR)}, "nu": r3(nu)}
except ImportError:
    res["rule_ties"]["davidson"] = None

# ---- style control on the rule's votes ----
la = np.array([a for a, b in RLEN], float); lb = np.array([b for a, b in RLEN], float)
z = (la - lb) / (la + lb + 1)
zs = (z - z.mean()) / z.std()
RRl, gR = bt.fit(XR, yR, nR, anchor=RI["robin-sft"], Z=zs[:, None])
_rule_z_sd = float(z.std())
RRl = RRl + 500
res["rule_style"] = {"gamma": r3(gR[0]), "odds_per_sd": r3(math.exp(gR[0])), "p_win_plus1sd": r3(1 / (1 + math.exp(-gR[0]))),
                     "ratings": {RN[i]: r1(RRl[i]) for i in range(nR)}, "ranks": {RN[i]: k for i, k in enumerate(bt.ranks_of(RRl))},
                     "mean_len": {n: r1(np.mean(PL[n]["len"])) for n in RN}}
res["rule_style"]["gamma_ci"] = boot_gamma(XR, yR, nR, RI["robin-sft"], RP, zs[:, None], seed=9)
# pass rate by length (the rule's view): answers in the shortest and longest thirds, pooled over the post-trained players
allr = [(PL[n]["len"][k], PL[n]["rule"][k]) for n in RN if n != "robin-base" for k in range(800)]
allr.sort()
t3 = len(allr) // 3
res["rule_style"]["pass_by_length_third"] = [r3(np.mean([g for _, g in allr[:t3]])), r3(np.mean([g for _, g in allr[t3:2 * t3]])),
                                             r3(np.mean([g for _, g in allr[2 * t3:]]))]
res["rule_style"]["length_third_cuts"] = [allr[t3][0], allr[2 * t3][0]]

# ======================================================================================================
# Gaming: keep the best of ten copies of robin-dpo (the word rule's arena, real votes)
# ======================================================================================================
# robin-dpo's votes against the seven other players, grouped by request: 7 x 4 = 28 votes per request.
# Each split: shuffle the 200 requests, give each of 10 "variants" (all robin-dpo) 10 requests (280 votes), keep the
# variant with the highest rating, then rate it again on the 100 requests no variant used (2,800 fresh votes).
# A variant's rating: the one-player Bradley-Terry fit with the other seven fixed at their full-data ratings.
iD = RI["robin-dpo"]
others = {i: RR[i] for i in range(nR) if i != iD}
byreq = collections.defaultdict(list)
for (i, j, s), p in zip(RV, RP):
    if i == iD:
        byreq[p].append((j, s))
    elif j == iD:
        byreq[p].append((i, 1 - s))


def rate_one(vs, iters=50):
    r = RR[iD]
    opp = np.array([others[o] for o, _ in vs]); s_ = np.array([s for _, s in vs])
    for _ in range(iters):
        p = 1 / (1 + 10 ** ((opp - r) / 400))
        g = np.sum(s_ - p) / bt.SCALE; h = np.sum(p * (1 - p)) / bt.SCALE ** 2
        step = g / h; r += step
        if abs(step) < 1e-6:
            break
    return r


rng = random.Random(30)
infl, regress, single = [], [], []
NV, PER = 10, 10
for _ in range(2000):
    req = list(range(200)); rng.shuffle(req)
    var = [rate_one([v for p in req[k * PER:(k + 1) * PER] for v in byreq[p]]) for k in range(NV)]
    fresh = rate_one([v for p in req[NV * PER:] for v in byreq[p]])
    best = max(var)
    if not infl:
        example = {"variants": [r1(v) for v in var], "best": r1(best), "fresh": r1(fresh)}
    infl.append(best - RR[iD]); regress.append(fresh - RR[iD]); single.append(var[0] - RR[iD])
sd_one = float(np.std(single))
res["best_of_n"] = {"variants": NV, "requests_each": PER, "votes_each": PER * 28, "fresh_votes": (200 - NV * PER) * 28, "splits": 2000,
                    "true": r1(RR[iD]), "mean_inflation": r1(np.mean(infl)), "inflation_p10": r1(np.percentile(infl, 10)),
                    "inflation_p90": r1(np.percentile(infl, 90)), "mean_single": r1(np.mean(single)), "sd_single": r1(sd_one),
                    "mean_fresh": r1(np.mean(regress)), "sd_fresh": r1(np.std(regress)),
                    "share_best_above_grpo": r3(np.mean([RR[iD] + x > RR[RI["robin-grpo"]] for x in infl])),
                    "grpo_gap": r1(RR[RI["robin-grpo"]] - RR[iD])}
# the formula: expected maximum of N standard normals times the single-variant spread
def emax(Nn, M=200000, seed=0):
    g = np.random.default_rng(seed).standard_normal((M, Nn)).max(1)
    return float(g.mean())
res["best_of_n"]["example"] = example
edges = list(range(-80, 121, 10))
res["best_of_n"]["hist"] = {"edges": edges, "best": np.histogram(infl, edges)[0].tolist(), "single": np.histogram(single, edges)[0].tolist(),
                            "fresh": np.histogram(regress, edges)[0].tolist()}
res["best_of_n"]["emax10"] = r3(emax(10))
res["best_of_n"]["emax"] = {str(k): r3(emax(k)) for k in (2, 5, 10, 20)}
res["best_of_n"]["formula"] = r1(sd_one * emax(10))
# how it grows with the number of variants (same 10-request variants; 20 variants would use all 200 requests)
res["best_of_n"]["by_n"] = {}
for Nn in (1, 2, 5, 10, 20):
    vals = []
    for _ in range(1000):
        req = list(range(200)); rng.shuffle(req)
        vals.append(max(rate_one([v for p in req[k * PER:(k + 1) * PER] for v in byreq[p]]) for k in range(Nn)) - RR[iD])
    res["best_of_n"]["by_n"][str(Nn)] = r1(np.mean(vals))
# arena scale (the published setting, simulated): equal players, 3,000 votes each, no ties, 50 variants
def arena_sim(Nn, votes, reps=4000, seed=5):
    rr = np.random.default_rng(seed)
    w = rr.binomial(votes, 0.5, size=(reps, Nn)) / votes
    w = np.clip(w, 1e-6, 1 - 1e-6)
    return float((bt.SCALE * np.log(w / (1 - w))).max(1).mean())
res["best_of_n"]["arena_50x3000"] = r1(arena_sim(50, 3000))
res["best_of_n"]["arena_27x3000"] = r1(arena_sim(27, 3000))
res["best_of_n"]["arena_se_3000"] = r1(bt.SCALE / math.sqrt(3000 * 0.25))

# ======================================================================================================
# A real arena: MT-Bench's people (3,355 votes on six 2023 models) and its released GPT-4 judge (2,400)
# ======================================================================================================
try:
    import pandas as pd
    H = pd.read_parquet(os.path.join(L5, "raw/mtb_human.parquet"))
    G = pd.read_parquet(os.path.join(L5, "raw/mtb_gpt4_pair.parquet"))
    MN = sorted(set(H.model_a) | set(H.model_b))
    MI = {n: i for i, n in enumerate(MN)}
    def mvotes(df):
        V, Q = [], []
        for r in df.itertuples():
            V.append((MI[r.model_a], MI[r.model_b], {"model_a": 1.0, "model_b": 0.0, "tie": 0.5}.get(r.winner, 0.5)))
            Q.append(int(r.question_id))
        return V, np.array(Q)
    out = {}
    for lab, df in (("people", H), ("gpt4", G)):
        V, Q = mvotes(df)
        Xm, ym = bt.design(V, len(MN))
        Rm, _ = bt.fit(Xm, ym, len(MN), anchor=MI["gpt-3.5-turbo"])
        Wm, Nm = matrix(V, len(MN))
        Rbm = boot_ratings(Xm, ym, len(MN), MI["gpt-3.5-turbo"], Q, seed=11, off=0.0)
        out[lab] = {"votes": len(V), "ties": int(sum(1 for v in V if v[2] == 0.5)), "questions": int(len(np.unique(Q))),
                    "winners": {str(k): int(v) for k, v in collections.Counter(df.winner).items()},
                    "battles_per_pair": {f"{MN[i]} v {MN[j]}": int(Nm[i, j]) for i in range(len(MN)) for j in range(i + 1, len(MN))},
                    "intervals": interval_summary(Rbm, MN, Rm), "raw_win_rate": {MN[i]: r3(Wm[i].sum() / Nm[i].sum()) for i in range(len(MN))}}
        if lab == "people":
            out[lab]["judges"] = {str(k): int(v) for k, v in collections.Counter(df.judge.str.slice(0, 6)).items()}
    rp = [out["people"]["intervals"][n]["rank"] for n in MN]; rg = [out["gpt4"]["intervals"][n]["rank"] for n in MN]
    out["same_order"] = rp == rg
    res["mtbench"] = out
except ImportError:
    pass

# ======================================================================================================
# Closing: the two voters' leaderboards side by side; how many votes would separate the top two?
# ======================================================================================================
def votes_needed(Ri, Rj):
    """Battles between i and j alone, no ties, for the 95% interval of i's win share to exclude one half."""
    p = bt.p_win(Ri, Rj)
    return math.ceil((1.959964 ** 2) * p * (1 - p) / (p - 0.5) ** 2)
res["closing"] = {"claude_order": sorted(CN, key=lambda n: -res["claude_bt"][n]),
                  "rule_order_common": sorted(CN, key=lambda n: -res["rule"]["bt"][n]),
                  "claude_top2_votes": votes_needed(R[CI["robin-dpo"]], R[CI["robin-sft"]]),
                  "claude_top2_p": r3(bt.p_win(R[CI["robin-dpo"]], R[CI["robin-sft"]])),
                  "rule_top2_votes": votes_needed(RR[RI["no-brake"]], RR[RI["robin-grpo"]]),
                  "rule_top2_p": r3(bt.p_win(RR[RI["no-brake"]], RR[RI["robin-grpo"]]))}
# lesson 1's sizing rule: a true gap is detected with 80% power at the 5% level when it is 2.80 standard errors
_p = bt.p_win(R[CI["robin-dpo"]], R[CI["robin-sft"]])
res["closing"]["claude_top2_votes_power80"] = math.ceil((1.959964 + 0.841621) ** 2 * _p * (1 - _p) / (_p - 0.5) ** 2)
# the word rule's length coefficient in rating points and as a win chance (one standard deviation of z, equal players)
res["rule_style"]["z_sd"] = r3(_rule_z_sd)
# one standard deviation of z in words: two stories whose lengths are in the ratio (1 + sd) / (1 - sd), e.g. at 150 words on average
res["rule_style"]["z_sd_ratio"] = r3((1 + _rule_z_sd) / (1 - _rule_z_sd))
res["claude_style"]["z_sd_ratio"] = r3((1 + res["claude_style"]["z_sd"]) / (1 - res["claude_style"]["z_sd"]))
res["rule_style"]["gamma_points"] = r1(bt.SCALE * res["rule_style"]["gamma"])
res["rule_style"]["gamma_p_win"] = r3(1 / (1 + math.exp(-res["rule_style"]["gamma"])))
# best-of-N: why the fresh-vote spread is below 24.1 / sqrt(10): the truth is the rating from all 200 requests, half of them the fresh ones
res["best_of_n"]["sd_fresh_expected"] = r1(res["best_of_n"]["sd_single"] / math.sqrt(10) / math.sqrt(2))
res["best_of_n"]["sd_single_scaled_3000"] = r1(res["best_of_n"]["sd_single"] * math.sqrt(280 / 3000))
# Elo's mean gaps from robin-sft over the 1,000 orders, against the fit's
res["elo"]["mean_gap"] = {n: r1(res["elo"]["mean"][n] - res["elo"]["mean"]["robin-sft"]) for n in CN}

os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
json.dump(res, open(os.path.join(HERE, "out/lesson8.json"), "w"), indent=1)
print(json.dumps({k: res[k] for k in ("claude_bt", "claude_matrix", "by_hand", "rule", "rule_ties", "best_of_n", "closing")}, indent=0)[:6000])
