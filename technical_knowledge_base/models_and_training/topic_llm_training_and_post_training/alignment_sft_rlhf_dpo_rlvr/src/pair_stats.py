"""pair_stats.py: what the world's judged pairs contain (CPU only): how each pair was decided, where the judge and the
check (all three words) disagree, answer lengths, and the opening's worked pair chosen by a stated rule.
  $P pair_stats.py   (writes out/pair_stats.json)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C  # noqa: E402

pairs = [json.loads(l) for l in open(os.path.join(C.DATA, "dpo_pairs.jsonl"))]
res = {"pairs": len(pairs), "by_reason": {}, "check_separates": 0, "check_agrees": 0, "check_against": 0}
cells = {}
for q in pairs:
    w = q["words"]; tc, tr = C.story_of(q["chosen"]), C.story_of(q["rejected"])
    uc, ur = sum(C.words_used(w, tc)), sum(C.words_used(w, tr))
    a3c, a3r = int(uc == 3), int(ur == 3)
    key = f"{uc}-{ur}"
    cells[key] = cells.get(key, 0) + 1
    r = res["by_reason"].setdefault(q["reason"], {"n": 0, "chosen_all_three": 0, "rejected_all_three": 0, "both_all_three": 0, "neither": 0,
                                                  "chosen_repeats": 0, "rejected_repeats": 0, "chosen_tokens": 0, "rejected_tokens": 0})
    r["n"] += 1; r["chosen_all_three"] += a3c; r["rejected_all_three"] += a3r
    r["both_all_three"] += a3c & a3r; r["neither"] += (1 - a3c) & (1 - a3r)
    r["chosen_repeats"] += C.repeated_trigrams(tc); r["rejected_repeats"] += C.repeated_trigrams(tr)
    r["chosen_tokens"] += len(q["chosen"]); r["rejected_tokens"] += len(q["rejected"])
    if a3c != a3r:
        res["check_separates"] += 1
        res["check_agrees"] += a3c > a3r
        res["check_against"] += a3r > a3c
for r in res["by_reason"].values():
    n = r["n"]
    for k in list(r):
        if k != "n":
            r[k] = round(r[k] / n, 4)
res["words_used_chosen_rejected"] = dict(sorted(cells.items()))
res["check_separates_share"] = round(res["check_separates"] / len(pairs), 4)
# the opening's worked pair, by a stated rule: the first pair in the file decided by words in which the chosen answer
# uses all three words and the rejected one exactly two, both answers at most 130 tokens long
for n, q in enumerate(pairs):
    w = q["words"]; tc, tr = C.story_of(q["chosen"]), C.story_of(q["rejected"])
    if q["reason"] == "words" and sum(C.words_used(w, tc)) == 3 and sum(C.words_used(w, tr)) == 2 and len(q["chosen"]) <= 130 and len(q["rejected"]) <= 130:
        res["worked_pair"] = {"line": n + 1, "i": q["i"], "words": w, "chosen": tc, "rejected": tr,
                              "chosen_tokens": len(q["chosen"]), "rejected_tokens": len(q["rejected"]),
                              "chosen_used": C.words_used(w, tc), "rejected_used": C.words_used(w, tr),
                              "chosen_repeats": C.repeated_trigrams(tc), "rejected_repeats": C.repeated_trigrams(tr)}
        break
# a pair decided by repeats, by the same kind of rule: the first such pair in which both use all three words, both at most 130 tokens
for n, q in enumerate(pairs):
    w = q["words"]; tc, tr = C.story_of(q["chosen"]), C.story_of(q["rejected"])
    if q["reason"] == "repeats" and C.word_score(w, tc)[1] and C.word_score(w, tr)[1] and len(q["chosen"]) <= 130 and len(q["rejected"]) <= 130:
        res["repeats_pair"] = {"line": n + 1, "i": q["i"], "words": w, "chosen": tc, "rejected": tr,
                               "chosen_repeats": C.repeated_trigrams(tc), "rejected_repeats": C.repeated_trigrams(tr),
                               "chosen_tokens": len(q["chosen"]), "rejected_tokens": len(q["rejected"])}
        break
json.dump(res, open(os.path.join(HERE, "out/pair_stats.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("worked_pair", "repeats_pair")}, indent=1))
print(json.dumps(res["worked_pair"], indent=1)); print(json.dumps(res["repeats_pair"], indent=1))
