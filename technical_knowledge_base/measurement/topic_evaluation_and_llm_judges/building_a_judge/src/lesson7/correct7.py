"""correct7.py: lesson 7's correction, drift and "when not to use a judge" numbers on robin. Writes out/correct7.json.

The question: on what share of all 800 pairs (200 held-out requests x 4 answers) is robin-grpo's story the better one?
  gold alone   the 80 gold-slice labels used directly: 28 of 80, Wilson 95% interval
  raw          a judge's share of "robin-grpo's story" verdicts (both orders) over the 800 pairs
  corrected    Rogan-Gladen with the judge's sensitivity and specificity measured on the gold slice, Lee et al.'s interval
Drift: (a) a prompt change whose error rates were not re-measured (the old prompt's rates applied to the new prompt's raw
share), on the gold slice where the answer is known; (b) the same greedy judge rerun in another batch (lesson 6's run
against this one, 200 pairs x 2 orders).
Break-even: with a perfect judge-free estimate from m labels, the labels' own variance is theta(1 - theta)/m; with a
judge of sensitivity q1 and specificity q0 measured on the same m labels and applied to unlimited unlabelled items, the
corrected estimate's variance tends to [(1 - theta)^2 q0(1 - q0)/m0 + theta^2 q1(1 - q1)/m1] / (q0 + q1 - 1)^2
(Lee et al.'s eq. 8 without the test-set term); the judge saves labels only when that is smaller.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jobs7 as J  # noqa: E402
from analyse7 import load_claude, load_qwen, gold_of, judge_both, conf, rogan_gladen, wilson, maj  # noqa: E402

R = J.load()
C, _ = load_claude()
Q7, Q15 = load_qwen("7b"), load_qwen("1.5b")
test = J.slice_keys("test")
allk = J.slice_keys("all")
G, how = gold_of(R, test, C)
out = {"gold_alone": wilson(sum(G[k] == "y" for k in test), len(test)), "judges": {}}

judges = {"qwen7b_base": Q7["base"], "qwen7b_ref": Q7["ref"], "qwen7b_check": Q7["check"], "qwen7b_rubric": Q7["rubric"],
          "qwen7b_noreason": Q7["noreason"], "qwen7b_built": Q7["built"], "qwen1.5b_built": Q15["built"]}
for name, d in judges.items():
    V = judge_both({k: v[0] for k, v in d.items()}, allk)
    assert len(V) == 800, name
    c = conf(G, V, test)
    p = sum(V[k] == "y" for k in allk) / 800
    rg = rogan_gladen(p, 800, c["m0"], c["m1"], c["spec"], c["sens"]) if c["J"] > 0 else None
    out["judges"][name] = {"raw": p, "raw_y": sum(V[k] == "y" for k in allk), "sens": c["sens"], "spec": c["spec"],
                           "tp": c["tp"], "m1": c["m1"], "tn": c["tn"], "m0": c["m0"], "J": c["J"], "corrected": rg}
V = judge_both({k: maj(v) for k, v in Q7["sample"].items()}, allk)
c = conf(G, V, test)
p = sum(V[k] == "y" for k in allk) / 800
out["judges"]["qwen7b_sample3"] = {"raw": p, "raw_y": sum(V[k] == "y" for k in allk), "sens": c["sens"], "spec": c["spec"],
                                   "tp": c["tp"], "m1": c["m1"], "tn": c["tn"], "m0": c["m0"], "J": c["J"],
                                   "corrected": rogan_gladen(p, 800, c["m0"], c["m1"], c["spec"], c["sens"])}

# Sonnet: judged only the 80 gold-slice pairs. On those, the correction with its own rates returns the slice's 28/80 by
# construction; with the base prompt's rates applied to the reference prompt's raw share it does not (drift).
SB = judge_both(C[("sonnet", "base")], test)
SR = judge_both(C[("sonnet", "ref")], test)
cb, cr = conf(G, SB, test), conf(G, SR, test)
pb, pr = cb["judge_rate"], cr["judge_rate"]
out["sonnet"] = {"base": cb, "ref": cr,
                 "own": (pb + cb["spec"] - 1) / (cb["spec"] + cb["sens"] - 1),
                 "stale": (pr + cb["spec"] - 1) / (cb["spec"] + cb["sens"] - 1),
                 "fresh": (pr + cr["spec"] - 1) / (cr["spec"] + cr["sens"] - 1),
                 "truth": cb["gold_rate"]}
# what Sonnet's corrected interval would be if it judged all 800 pairs with the raw share it gives on the slice
# (a calculation from Lee et al.'s formula, not a measurement)
out["sonnet"]["if_800"] = rogan_gladen(pb, 800, cb["m0"], cb["m1"], cb["spec"], cb["sens"])

# drift (b): the same greedy judge and prompt, lesson 6's run against this one
l6 = json.load(open(os.path.join(HERE, "../../../llm_as_judge/src/lesson6/out/qwen_verdicts.json")))["verdicts"]
mine = {(p, i, o): v[0] for (p, i, o), v in Q7["base"].items()}
same = n = 0
for s, k, o, v in l6:
    if s == "main":
        n += 1
        same += mine[(k, 0, o)] == J.xy(v, o)
out["rerun"] = {"same": same, "n": n}

# drift (c): the same greedy judge rerun in a different batch: the test-slice run (first replies in qwen_raw_7b.jsonl)
# against the all-pairs run (the verdicts used everywhere else); verdicts changed and J of each run
import collections  # noqa: E402
first = collections.defaultdict(dict)
for line in open(os.path.join(J.OUT, "qwen_raw_7b.jsonl")):
    r = json.loads(line)
    if r["i"] == 0 and r["p"] % 5 in (0, 2) and r["kind"] in ("ref", "rubric", "check", "noreason"):
        k = (r["p"], r["i"], r["order"])
        if k not in first[r["kind"]]:
            v = J.check_verdict(r["text"]) if r["kind"] == "check" else J.parse(r["text"])
            first[r["kind"]][k] = J.xy(v, r["order"])
out["rerun_batch"] = {}
for kind, d1 in first.items():
    d2 = {k: v[0] for k, v in Q7[kind].items()}
    V1, V2 = judge_both(d1, test), judge_both(d2, test)
    out["rerun_batch"][kind] = {"changed": sum(d1[k] != d2[k] for k in d1), "n": len(d1), "J_first": conf(G, V1, test)["J"],
                                "J_used": conf(G, V2, test)["J"]}

# break-even: the specificity = sensitivity q a judge needs for the corrected estimate (unlimited unlabelled items) to be
# as narrow as the labels alone, at the gold slice's theta and m
th, m = out["gold_alone"]["est"], len(test)


def var_corr(q0, q1, theta, m):
    m1, m0 = theta * m, (1 - theta) * m
    return ((1 - theta) ** 2 * q0 * (1 - q0) / m0 + theta ** 2 * q1 * (1 - q1) / m1) / (q0 + q1 - 1) ** 2


lab = th * (1 - th) / m
q = 0.51
while var_corr(q, q, th, m) > lab:
    q += 0.0001
out["break_even"] = {"theta": th, "m": m, "q": q, "J": 2 * q - 1, "se_labels": math.sqrt(lab),
                     "curve": [[round(qq, 3), math.sqrt(var_corr(qq, qq, th, m))] for qq in [0.55 + 0.01 * i for i in range(45)]]}
json.dump(out, open(os.path.join(HERE, "out/correct7.json"), "w"), indent=1)

ga = out["gold_alone"]
print(f"gold alone 28/80 = {ga['est']:.3f} ({ga['lo']:.3f} to {ga['hi']:.3f})")
for name, r in out["judges"].items():
    c = r["corrected"]
    cs = f"corrected {c['est']:.3f} ({c['lo']:.3f} to {c['hi']:.3f})" if c else "no correction (J <= 0)"
    print(f"{name:16s} raw {r['raw_y']}/800 = {r['raw']:.3f}; sens {r['tp']}/{r['m1']} spec {r['tn']}/{r['m0']} J {r['J']:.3f}; {cs}")
s = out["sonnet"]
print(f"sonnet base rate {s['base']['judge_rate']:.4f} own-corrected {s['own']:.4f}; ref rate {s['ref']['judge_rate']:.4f}; stale {s['stale']:.4f} "
      f"fresh {s['fresh']:.4f} truth {s['truth']:.4f}; if 800: {s['if_800']['est']:.3f} ({s['if_800']['lo']:.3f} to {s['if_800']['hi']:.3f})")
print("rerun", out["rerun"])
for kind, r in out["rerun_batch"].items():
    print(f"rerun {kind}: {r['changed']}/{r['n']} verdicts changed; J {r['J_first']:.3f} (first run) against {r['J_used']:.3f} (used)")
b = out["break_even"]
print(f"break-even q {b['q']:.3f} J {b['J']:.3f} se labels {b['se_labels']:.4f}")
