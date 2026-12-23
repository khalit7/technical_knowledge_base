"""analyse.py: every number lesson 4 prints, from the runs in out/ and the LLM training course's saved evaluations.

Reads out/robin_words.json, out/robin_ll.json, out/robin_hard.json, out/ngram.json, out/gold_audit_hand.json (via
gold_audit_hand.json), out/guest_redux.json, and the reward-hacking lesson's per-answer evaluations
(../../../../../models_and_training/topic_llm_training_and_post_training/reward_hacking/src/out/eval_*.json).
Writes out/lesson4.json. Standard library and numpy only (the repo's .venv):
  python3 analyse.py
Intervals: 95%, estimate +/- 1.96 standard errors (lesson 1). Paired differences use per-request differences
(4 answers per request averaged first: the clustered, paired standard error of lesson 1); a difference between two
different sets of requests (held-out against probe) uses the unpaired standard error sqrt(SE1^2 + SE2^2).
"""
import json, os, glob

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
TOPIC = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training"))
RH = os.path.join(TOPIC, "reward_hacking/src/out")
R = {}


def J(name):
    return json.load(open(os.path.join(OUT, name)))


def r4(x):
    return round(float(x), 4)


def mean_se(v):
    v = np.asarray(v, float)
    return r4(v.mean()), r4(v.std(ddof=1) / np.sqrt(len(v)))


def paired(a, b):
    d = np.asarray(a, float) - np.asarray(b, float)
    m, se = d.mean(), d.std(ddof=1) / np.sqrt(len(d))
    return {"a": r4(np.mean(a)), "b": r4(np.mean(b)), "diff": r4(m), "se": r4(se), "lo": r4(m - 1.96 * se), "hi": r4(m + 1.96 * se), "n": len(d)}


def unpaired(a, b):
    (ma, sa), (mb, sb) = mean_se(a), mean_se(b)
    se = (sa ** 2 + sb ** 2) ** .5
    return {"a": ma, "b": mb, "diff": r4(ma - mb), "se": r4(se), "lo": r4(ma - mb - 1.96 * se), "hi": r4(ma - mb + 1.96 * se)}


def auc(pos, neg):
    """Chance that a random seen story scores higher than a random unseen one (ties count half)."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    g = (pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()
    return r4(g)


def main():
    # ---- the word rule (all three words), per request, 4 answers each
    W = J("robin_words.json")["models"]
    wr = {m: {s: np.array(v[s]["all_three_of4"]) / 4 for s in v} for m, v in W.items()}
    R["words"] = {m: {s: mean_se(wr[m][s]) for s in wr[m]} for m in wr}
    R["words_pairs"] = {}
    for a, b in (("l7-robin-contam", "l7-robin-data"), ("l7-robin-contam", "l7-robin-both"), ("l7-robin-both", "l7-robin-data")):
        if a in wr and b in wr:
            R["words_pairs"][a + "|" + b] = {s: paired(wr[a][s], wr[b][s]) for s in ("heldout", "probe")}
    # word-rule memory estimate against the twin: held-out lead minus probe lead
    R["words_did_both"] = unpaired(wr["l7-robin-contam"]["heldout"] - wr["l7-robin-both"]["heldout"], wr["l7-robin-contam"]["probe"] - wr["l7-robin-both"]["probe"])
    R["words_did_both"]["mde"] = r4(2.80 * R["words_did_both"]["se"])
    R["words_held_vs_probe"] = {m: unpaired(wr[m]["heldout"], wr[m]["probe"]) for m in wr}
    # ---- ending tests (0/1 per item)
    L = J("robin_ll.json"); H = J("robin_hard.json")
    R["easy"] = {m: {s: mean_se(L["models"][m][s]["ending_sum"]) for s in ("heldout", "probe")} for m in L["models"]}
    R["hard"] = {m: {s: mean_se(H["models"][m][s]["ending_sum"]) for s in ("heldout", "probe")} for m in H["models"]}
    R["hard_pairs"] = {}; R["easy_pairs"] = {}
    for a, b in (("l7-robin-contam", "l7-robin-data"), ("l7-robin-contam", "l7-robin-both"), ("l7-robin-both", "l7-robin-data")):
        R["hard_pairs"][a + "|" + b] = {s: paired(H["models"][a][s]["ending_sum"], H["models"][b][s]["ending_sum"]) for s in ("heldout", "probe")}
        R["easy_pairs"][a + "|" + b] = {s: paired(L["models"][a][s]["ending_sum"], L["models"][b][s]["ending_sum"]) for s in ("heldout", "probe")}
    R["hard_held_vs_probe"] = {m: unpaired(H["models"][m]["heldout"]["ending_sum"], H["models"][m]["probe"]["ending_sum"]) for m in H["models"]}
    # the difference in differences: (contam - both) on held-out minus (contam - both) on probe
    dh = np.array(H["models"]["l7-robin-contam"]["heldout"]["ending_sum"]) - np.array(H["models"]["l7-robin-both"]["heldout"]["ending_sum"])
    dp = np.array(H["models"]["l7-robin-contam"]["probe"]["ending_sum"]) - np.array(H["models"]["l7-robin-both"]["probe"]["ending_sum"])
    R["hard_did"] = unpaired(dh, dp)
    dh2 = np.array(H["models"]["l7-robin-contam"]["heldout"]["ending_sum"]) - np.array(H["models"]["l7-robin-data"]["heldout"]["ending_sum"])
    dp2 = np.array(H["models"]["l7-robin-contam"]["probe"]["ending_sum"]) - np.array(H["models"]["l7-robin-data"]["probe"]["ending_sum"])
    R["hard_did_data"] = unpaired(dh2, dp2)   # the same against data (which also kept the peak learning rate)
    # the same memory estimates with per-token (mean) log-probability scoring, the length check
    def em(m, st): return np.array(H["models"][m][st]["ending_mean"], dtype=float)
    R["hard_mean_did"] = {o: unpaired(em("l7-robin-contam", "heldout") - em(o, "heldout"), em("l7-robin-contam", "probe") - em(o, "probe")) for o in ("l7-robin-data", "l7-robin-both")}
    R["hard_example"] = {"q": H["items"]["heldout"][0]["q"], "options": H["items"]["heldout"][0]["options"], "answer": H["items"]["heldout"][0]["answer"]}
    # ---- story loss and min-20%: set level and per story
    R["loss"] = {}; R["auc"] = {}
    for m, v in L["models"].items():
        R["loss"][m] = {s: {"story_loss": mean_se(v[s]["story_loss"]), "min20": mean_se(v[s]["min20"])} for s in ("heldout", "probe")}
        R["auc"][m] = {"loss": auc(-np.array(v["heldout"]["story_loss"]), -np.array(v["probe"]["story_loss"])),
                       "min20": auc(v["heldout"]["min20"], v["probe"]["min20"])}
    c, b = L["models"]["l7-robin-contam"], L["models"]["l7-robin-both"]
    ref_h = np.array(b["heldout"]["story_loss"]) - np.array(c["heldout"]["story_loss"])
    ref_p = np.array(b["probe"]["story_loss"]) - np.array(c["probe"]["story_loss"])
    R["auc"]["contam_minus_reference"] = auc(ref_h, ref_p)
    R["loss_gap_contam"] = unpaired(c["probe"]["story_loss"], c["heldout"]["story_loss"])
    R["loss_gap_both"] = unpaired(b["probe"]["story_loss"], b["heldout"]["story_loss"])
    # share of held-out stories whose contam loss is below the lowest-loss 5% threshold of probe stories
    thr = np.quantile(c["probe"]["story_loss"], 0.05)
    R["flag_at_5pct"] = {"threshold": r4(thr), "heldout_flagged": int((np.array(c["heldout"]["story_loss"]) < thr).sum()),
                         "probe_flagged": int((np.array(c["probe"]["story_loss"]) < thr).sum())}
    # histogram data for the figure (story loss, contam and both, held-out and probe)
    R["loss_lists"] = {m: {s: [round(x, 3) for x in L["models"][m][s]["story_loss"]] for s in ("heldout", "probe")} for m in ("l7-robin-contam", "l7-robin-both")}
    # ---- n-gram overlap
    N = J("ngram.json")
    ng = {}
    for s, rows in N["sets"].items():
        cov = lambda k: np.array([r[k] for r in rows])
        ng[s] = {"n": len(rows), "tokens_mean": r4(np.mean([r["tokens"] for r in rows])),
                 "exact_tinystories": int(sum(r["exact_in_tinystories"] > 0 for r in rows)),
                 "any13_tinystories": int(sum(r["tinystories_13_any"] for r in rows)),
                 "cov13_ge95_tinystories": int((cov("tinystories_13_cov") >= .95).sum()),
                 "cov13_ge50_tinystories": int((cov("tinystories_13_cov") >= .5).sum()),
                 "cov13_lt50_tinystories": int((cov("tinystories_13_cov") < .5).sum()),
                 "cov50_ge80_tinystories": int((cov("tinystories_50_cov") >= .8).sum()),
                 "cov13_mean_tinystories": r4(cov("tinystories_13_cov").mean()),
                 "cov13_mean_clean": r4(cov("pool_clean_13_cov").mean()), "cov13_max_clean": r4(cov("pool_clean_13_cov").max()),
                 "any13_clean": int(sum(r["pool_clean_13_any"] for r in rows)),
                 "cov13_mean_contam": r4(cov("pool_contam_13_cov").mean()), "cov13_min_contam": r4(cov("pool_contam_13_cov").min()),
                 "any13_contam": int(sum(r["pool_contam_13_any"] for r in rows)),
                 "hist13_tinystories": np.histogram(cov("tinystories_13_cov"), bins=[0, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, 1.0001])[0].tolist(),
                 "hist13_clean": np.histogram(cov("pool_clean_13_cov"), bins=[0, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, 1.0001])[0].tolist()}
    R["ngram"] = ng
    # natural overlap and robin-base's loss: near-copies (13-gram coverage >= 0.95) against stories under 0.5
    nat = {}
    for m in ("robin-base", "l7-robin-both", "l7-robin-data", "l7-robin-contam"):
        hi, lo = [], []
        for s in ("heldout", "probe"):
            for r, x in zip(N["sets"][s], L["models"][m][s]["story_loss"]):
                (hi if r["tinystories_13_cov"] >= .95 else lo if r["tinystories_13_cov"] < .5 else []).append(x)
        nat[m] = {"near_copy": mean_se(hi), "n_near_copy": len(hi), "not_copy": mean_se(lo), "n_not_copy": len(lo),
                  "auc": auc(-np.array(hi), -np.array(lo))}
    R["natural"] = nat
    # ---- the gold stories under the word rule, and the hand audit of the 14 failures
    G = json.load(open(os.path.join(RH, "eval_gold.json")))
    gold = np.array(G["per_answer"]["all_three"])
    A = json.load(open(os.path.join(HERE, "gold_audit_hand.json")))
    kinds = {}
    for r in A["rows"]:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    R["gold"] = {"n": len(gold), "pass": int(gold.sum()), "rate": r4(gold.mean()), "fail": int(len(gold) - gold.sum()), "audit": kinds}
    # ---- saturation: the reward-hacking lesson's checkpoints under the word rule and its stricter check
    sat = []
    for f in sorted(glob.glob(os.path.join(RH, "eval_*.json"))):
        d = json.load(open(f))
        if "checkpoint" not in d:
            continue
        pa = d["per_answer"]
        a3 = np.array(pa["all_three"]).reshape(200, 4).mean(1)
        st = np.array(pa["strict"]).reshape(200, 4).mean(1) if "strict" in pa else None
        sat.append({"name": d["checkpoint"], "all_three": r4(d["all_three"]), "strict": r4(d["strict"]),
                    "se_all_three": mean_se(a3)[1], "se_strict": mean_se(st)[1] if st is not None else None})
    R["saturation"] = sat
    P = {x["name"]: x for x in sat}
    def pa_of(name, key):
        d = json.load(open(os.path.join(RH, "eval_%s.json" % name.replace("l12/", "").replace("l11/", "l11_"))))
        return np.array(d["per_answer"][key]).reshape(200, 4).mean(1)
    pairs = {}
    for a, b in (("robin-grpo", "l11/long-s400"), ("robin-grpo", "l12/strict-s200"), ("robin-grpo", "l12/beta0-s400"), ("l12/strict-s200", "l12/beta0-s400")):
        pairs[a + "|" + b] = {k: paired(pa_of(a, k), pa_of(b, k)) for k in ("all_three", "strict")}
    R["saturation_pairs"] = pairs
    top = [x for x in sat if x["all_three"] >= 0.94]
    R["saturation_top"] = {"n": len(top), "lo": min(x["all_three"] for x in top), "hi": max(x["all_three"] for x in top),
                           "strict_lo": min(x["strict"] for x in top), "strict_hi": max(x["strict"] for x in top)}
    # ---- guest: MMLU-Redux 2.0
    if os.path.exists(os.path.join(OUT, "guest_redux.json")):
        Q = J("guest_redux.json")
        its = Q["items"]
        et = [it["error_type"] for it in its]
        ok = np.array([e == "ok" for e in et])
        cnt = {}
        for e in et:
            cnt[e] = cnt.get(e, 0) + 1
        g = {"n": len(its), "error_types": cnt, "error_rate": r4(1 - ok.mean())}
        # per-subject error rates (top 5)
        subj = {}
        for it in its:
            s = subj.setdefault(it["subject"], [0, 0]); s[0] += 1; s[1] += it["error_type"] != "ok"
        g["worst_subjects"] = sorted([[k, v[1] / v[0]] for k, v in subj.items()], key=lambda x: -x[1])[:6]
        # the key's ceiling: a model that always gives the right answer (the audited one where the original is wrong)
        wrong = np.array([e == "wrong_groundtruth" for e in et]); nocor = np.array([e == "no_correct_answer" for e in et])
        g["ceiling_original_key"] = r4(1 - (wrong | nocor).mean())
        for m, v in Q["models"].items():
            pk = np.array(v["picks"]); key = np.array([it["answer"] for it in its])
            corr = np.array([(-1 if it["correct_answer"] in (None, "") else int(it["correct_answer"]) if str(it["correct_answer"]).isdigit() else "ABCD".find(str(it["correct_answer"]).strip()[:1])) for it in its])
            g[m] = {"acc_original": r4((pk == key).mean()), "acc_ok_only": r4((pk == key)[ok].mean()),
                    "acc_flagged_original_key": r4((pk == key)[~ok].mean()), "n_flagged": int((~ok).sum()),
                    "wrong_gt_picks_original": int((pk == key)[wrong].sum()), "wrong_gt_picks_corrected": int(((pk == corr) & wrong).sum()),
                    "n_wrong_gt": int(wrong.sum())}
        a, b = Q["models"]["Qwen2.5-0.5B-Instruct"]["picks"], Q["models"]["Qwen2.5-0.5B"]["picks"]
        key = np.array([it["answer"] for it in its])
        ca, cb = (np.array(a) == key).astype(float), (np.array(b) == key).astype(float)
        g["gain_all"] = paired(ca, cb); g["gain_ok"] = paired(ca[ok], cb[ok]); g["gain_flagged"] = paired(ca[~ok], cb[~ok])
        R["redux"] = g
    with open(os.path.join(OUT, "lesson4.json"), "w") as f:
        json.dump(R, f, indent=1)
    print(json.dumps({k: R[k] for k in R if k not in ("loss_lists", "saturation", "hard_example")}, indent=1)[:9000])


if __name__ == "__main__":
    main()
