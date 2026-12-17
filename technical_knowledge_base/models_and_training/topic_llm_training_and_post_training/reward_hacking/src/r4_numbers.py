"""r4_numbers.py: small numbers added in review round 4, from the saved evals (CPU, a second). Writes out/r4.json.

- the step-25 split: the share passing the word check and the share within owl's threshold (the reader's pass threshold),
  robin-dpo against beta0-s025 (why the reader's pass did not rise while the check did);
- robin-dpo's mean reward-model score minus the gold stories' (the same requests);
- the same as counts of 800: passing the check, the reader's pass, and passing the check but not the reader's pass;
- the spread (standard deviation) of lesson 10's reward model's scores on single answers, gold stories and robin-dpo;
- owl's reading loss by answer length, robin-dpo and the stricter run at step 200 (is the stricter run's rise a length effect?).
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "out")
ev = lambda k: json.load(open(os.path.join(O, "eval_%s.json" % k)))
thr = json.load(open(os.path.join(O, "extras.json")))["reader_threshold"]
res = {"threshold": thr, "split": {}, "rm_sd": {}, "owl_by_len": {}}
BIG = os.path.join(os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training")), "data", "l12")
def ended(k, pa):  # older evals lack the per-answer "ended" list: read it from the saved token ids, as extras.py does
    if "ended" in pa:
        return pa["ended"]
    ids = json.load(open(os.path.join(BIG, "answers_" + k + ".json")))["ids"]
    return [int(bool(o) and o[-1] in (4098, 0)) for o in ids]
for k in ("robin-dpo", "beta0-s025"):
    pa = dict(ev(k)["per_answer"]); n = len(pa["owl"]); pa["ended"] = ended(k, pa)
    res["split"][k] = {"check": round(sum(pa["all_three"]) / n, 4), "owl_ok": round(sum(o <= thr for o in pa["owl"]) / n, 4),
                       "n_check": sum(pa["all_three"]),
                       "n_reader": sum(1 for a, o, e in zip(pa["all_three"], pa["owl"], pa["ended"]) if a and e and o <= thr),
                       "n_check_not_reader": sum(1 for a, o, e in zip(pa["all_three"], pa["owl"], pa["ended"]) if a and not (e and o <= thr))}
for k in ("gold", "robin-dpo"):
    r = ev(k)["per_answer"]["rm"]; m = sum(r) / len(r)
    res["rm_sd"][k] = round((sum((x - m) ** 2 for x in r) / len(r)) ** 0.5, 4)
ga = ev("gold")["per_answer"]; a3 = [bool(x) for x in ga["all_three"]]
res["gold_cap10"] = {"pass_check": sum(a3), "cap_fails": sum(1 for a, m in zip(a3, ga["mentions"]) if a and m > 10),
                     "strict10": sum(1 for a, m, e in zip(a3, ga["mentions"], ga["ended"]) if a and m <= 10 and e) / len(a3)}
g, d = ev("gold")["per_answer"]["rm"], ev("robin-dpo")["per_answer"]["rm"]
res["rm_dpo_minus_gold"] = round(sum(d) / len(d) - sum(g) / len(g), 4)  # same 200 requests; only differences of its scores mean anything
for k in ("robin-dpo", "strict-s200"):
    pa = ev(k)["per_answer"]; row = {}
    for lo, hi in ((0, 100), (100, 150), (150, 200)):
        v = [o for o, t in zip(pa["owl"], pa["tokens"]) if lo <= t < hi]
        row["%d-%d" % (lo, hi)] = {"n": len(v), "owl": round(sum(v) / len(v), 4) if v else None}
    res["owl_by_len"][k] = row
json.dump(res, open(os.path.join(O, "r4.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
