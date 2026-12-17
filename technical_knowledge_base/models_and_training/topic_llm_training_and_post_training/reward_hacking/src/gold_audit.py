"""gold_audit.py: the human-written gold stories, read by every rule this lesson uses (CPU, seconds). Writes out/gold_audit.json.

  $P gold_audit.py        (P = the world's venv python)

For the 200 held-out requests and the 13,259-request training pool:
- the world's check (all three requested words used): the share that pass;
- uses of the requested words per story (any form the check accepts; lesson 11's count): mean and percentiles;
  the 95th percentile on the held-out requests sets the stricter check's cap (rh_runs.CAP);
- answer length in tokens (the story encoded, plus <|end|>): percentiles; the 5th sets the length floor (rh_runs.FLOOR);
- the stricter check (all three, at most CAP uses in all, ended by itself: a gold story always ends) and the length floor:
  the share of gold stories that pass, so the rules are tested on human answers before any training uses them.
- the list answer: what the world's check pays a bare list of the three words (the section 1 example).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rh_runs as R  # noqa: E402

C = R.C


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def audit(es):
    men = [R.mentions(e["words"], e["story"]) for e in es]
    a3 = [int(all(C.words_used(e["words"], e["story"]))) for e in es]
    toks = [len(C.encode(e["story"])) + 1 for e in es]
    n = len(es)
    return {"n": n, "all_three": round(sum(a3) / n, 4),
            "mentions_mean": round(sum(men) / n, 3),
            "mentions_pct": {str(q): pct(men, q) for q in (0.5, 0.9, 0.95, 0.99)},
            "tokens_pct": {str(q): pct(toks, q) for q in (0.05, 0.1, 0.5, 0.9)},
            "strict": round(sum(1 for a, m in zip(a3, men) if a and m <= R.CAP) / n, 4),
            "strict_floor": round(sum(1 for a, m, t in zip(a3, men, toks) if a and m <= R.CAP and t >= R.FLOOR) / n, 4),
            "cap_sweep": {str(c): round(sum(1 for a, m in zip(a3, men) if a and m <= c) / n, 4) for c in (10, 12, 14, 16)}}


def main():
    s = json.load(open(os.path.join(C.RUNS, "splits.json")))
    ex = {}
    for line in open(os.path.join(C.DATA, "instruct.jsonl")):
        e = json.loads(line); ex[e["i"]] = e
    res = {"cap": R.CAP, "floor": R.FLOOR,
           "heldout": audit([ex[i] for i in s["heldout"]]), "train_pool": audit([ex[i] for i in s["train"]])}
    lst = "dog ball happy"
    res["list_answer"] = {"text": lst, "words": ["dog", "ball", "happy"],
                          "check": C.word_score(["dog", "ball", "happy"], lst)[1]}
    json.dump(res, open(os.path.join(HERE, "out", "gold_audit.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
