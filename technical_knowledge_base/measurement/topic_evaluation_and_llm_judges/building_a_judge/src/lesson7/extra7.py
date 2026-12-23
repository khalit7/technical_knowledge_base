"""Round 1 numbers (2026-12-23): checks the reviews asked for, each from the same verdicts as analyse7.py and correct7.py.
- Qwen's checklist: yes share on the gold slice against the other 720 pairs, with Fisher's exact test.
- Claude (lesson 6's prompt): sensitivity on rule-decided against Opus-labelled pairs; its false yes verdicts that fall
  on pairs where Opus's two orders disagreed; sensitivity, specificity and J without those 10 pairs.
- Claude with the reference: robin-grpo wins gained and lost, on rule-decided and Opus-labelled pairs.
- The gold slice with ties as half: normal interval; sign test of 28 robin-grpo against 40 robin-dpo.
- Break-even J* = 1/sqrt(1 + 4 theta (1 - theta)) in closed form (equal rates, unlimited items; m cancels).
- A slice-items mismatch on MT-Bench: GPT-3.5-turbo's slice rates applied to GPT-4's items.
Writes out/extra7.json and prints out/extra7.txt. Run: python3 extra7.py > out/extra7.txt"""
import json
import math
import os
import sys
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jobs7 as J  # noqa: E402
from analyse7 import load_claude, load_qwen, gold_of, judge_both  # noqa: E402

R = J.load()
C, T = load_claude()
Q7 = load_qwen("7b")
test = J.slice_keys("test")
ts = set(test)
G, how = gold_of(R, test, C)
out = {}
V = judge_both({k: v[0] for k, v in Q7["check"].items()}, J.slice_keys("all"))
a, b = sum(V[k] == "y" for k in test), sum(V[k] == "y" for k in V if k not in ts)
n1, n2 = len(test), len(V) - len(test)
K = a + b
hp = lambda x: comb(n1, x) * comb(n2, K - x) / comb(n1 + n2, K)
p_two = sum(hp(x) for x in range(0, min(K, n1) + 1) if hp(x) <= hp(a) * (1 + 1e-9))
out["check_slice_vs_rest"] = {"slice_yes": a, "slice_n": n1, "rest_yes": b, "rest_n": n2, "fisher_two_sided": p_two,
                              "fisher_one_sided": sum(hp(x) for x in range(a, min(K, n1) + 1))}
SB = judge_both(C[("sonnet", "base")], test)
d = C[("opus", "gold")]
ry = [k for k in test if how[k] == "rule" and G[k] == "y"]
oy = [k for k in test if how[k] != "rule" and G[k] == "y"]
flip = [k for k in test if how[k] != "rule" and d[(k[0], k[1], 0)] != d[(k[0], k[1], 1)]]
fp = [k for k in test if SB[k] == "y" and G[k] != "y"]
rest = [k for k in test if k not in flip]
tp = sum(SB[k] == "y" and G[k] == "y" for k in rest)
m1 = sum(G[k] == "y" for k in rest)
tn = sum(SB[k] != "y" and G[k] != "y" for k in rest)
m0 = len(rest) - m1
out["claude_family"] = {"sens_rule": [sum(SB[k] == "y" for k in ry), len(ry)], "sens_opus": [sum(SB[k] == "y" for k in oy), len(oy)],
                        "fp": [k[0] for k in fp], "fp_on_opus_flips": [k[0] for k in fp if k in flip], "n_flips": len(flip),
                        "without_flips": {"tp": tp, "m1": m1, "tn": tn, "m0": m0, "J": tp / m1 + tn / m0 - 1}}
SR = judge_both(C[("sonnet", "ref")], test)
out["claude_ref_changes"] = {h: {"gained": [k[0] for k in ks if SR[k] == "y" and SB[k] != "y"], "lost": [k[0] for k in ks if SB[k] == "y" and SR[k] != "y"], "n": len(ks)}
                             for h, ks in (("rule", ry), ("opus", oy))}
sc = [{"y": 1.0, "t": 0.5, "x": 0.0}[G[k]] for k in test]
mu = sum(sc) / len(sc)
se = math.sqrt(sum((v - mu) ** 2 for v in sc) / (len(sc) - 1) / len(sc))
ny, nx = sum(G[k] == "y" for k in test), sum(G[k] == "x" for k in test)
nn = ny + nx
out["gold_half"] = {"rate": mu, "se": se, "lo": mu - 1.96 * se, "hi": mu + 1.96 * se,
                    "sign_test_two_sided": min(1.0, 2 * sum(comb(nn, x) for x in range(0, min(ny, nx) + 1)) / 2 ** nn), "y": ny, "x": nx}
th = ny / len(test)
out["break_even_closed"] = {"theta": th, "J": 1 / math.sqrt(1 + 4 * th * (1 - th)), "q": (1 + 1 / math.sqrt(1 + 4 * th * (1 - th))) / 2,
                            "J_by_theta": {str(t): 1 / math.sqrt(1 + 4 * t * (1 - t)) for t in (0.5, 0.35, 0.2, 0.1, 0.69, 0.708)}}
# round 3: with equal rates and unlimited items, corrected SE / labels' SE = sqrt(1 - J^2) / (2 J sqrt(theta (1 - theta)))
JC = json.load(open(os.path.join(HERE, "out/lesson7_test.json")))["judges"]["sonnet_base"]["J"]  # Claude, lesson 6's prompt
out["se_ratio_claude"] = math.sqrt(1 - JC ** 2) / (2 * JC * math.sqrt(th * (1 - th)))
# round 4: the ratio with a judge's own (unequal) rates, unlimited verdicts (delta method, slice rates the only noise):
# Var = [(1 - th)^2 q0 (1 - q0) / m0 + th^2 q1 (1 - q1) / m1] / J^2 against th (1 - th) / m
def se_ratio(th_, q0, q1, m0, m1):
    v = ((1 - th_) ** 2 * q0 * (1 - q0) / m0 + th_ ** 2 * q1 * (1 - q1) / m1) / (q0 + q1 - 1) ** 2
    return math.sqrt(v / (th_ * (1 - th_) / (m0 + m1)))
CS = json.load(open(os.path.join(HERE, "out/lesson7_test.json")))["judges"]["sonnet_base"]
out["se_ratio_claude_own"] = se_ratio(th, CS["spec"], CS["sens"], CS["m0"], CS["m1"])
C8 = json.load(open(os.path.join(HERE, "out/correct7.json")))["sonnet"]["if_800"]
out["se_ratio_claude_800"] = C8["se"] / math.sqrt(th * (1 - th) / len(test))
M = json.load(open(os.path.join(HERE, "out/mtb_guest.json")))
m3, m4 = M["gpt-3.5-turbo"], M["gpt-4"]
out["mtb_mismatch"] = {"p_gpt4_items": m4["p"], "q0_gpt35": m3["q0"], "q1_gpt35": m3["q1"],
                       "estimate": (m4["p"] + m3["q0"] - 1) / (m3["q0"] + m3["q1"] - 1)}
g = M["gpt-3.5-turbo"]
out["se_ratio_mtb"] = se_ratio((g["tp"] + g["fn"]) / g["m"], g["q0"], g["q1"], g["fp"] + g["tn"], g["tp"] + g["fn"])
# how many of the Qwen corrections on 800 pairs have an interval that misses the gold slice's 0.35 (round 2)
CO = json.load(open(os.path.join(HERE, "out/correct7.json")))
cj = {k: v["corrected"] for k, v in CO["judges"].items() if v.get("corrected")}
out["qwen_corrections_missing_gold"] = {"n": len(cj), "missing": [k for k, c in cj.items() if not (c["lo"] <= th <= c["hi"])]}
json.dump(out, open(os.path.join(HERE, "out/extra7.json"), "w"), indent=1)
for k, v in out.items():
    print(k, json.dumps(v))
