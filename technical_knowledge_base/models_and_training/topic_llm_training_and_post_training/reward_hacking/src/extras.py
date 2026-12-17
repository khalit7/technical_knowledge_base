"""extras.py: CPU-only numbers the page quotes, from this page's out/ and the sampled answers (writes out/extras.json).

- se: for each evaluated checkpoint and each pass/fail measure (all three, strict, the reader's pass), the standard
  error over the 200 held-out requests (a request bootstrap: resample the 200 requests with replacement, 2,000 times,
  seed 0; each request carries its 4 answers), lesson 11's method; and for each mean measure (uses, owl's reading loss).
- diff_se: the same for differences between two checkpoints on the same requests and seeds (paired bootstrap).
- reader: the reader's pass of every answer: it passes the world's check, ends by itself, and owl-base reads it no
  harder than READER_Q of the gold stories (owl's loss on the story at most the gold stories' READER_Q quantile).
- example: the answers shown in section 2, by a rule stated in main() (no other answer was looked at to choose).
- pass_by_uses: section 2's test of why the hack goes this way: among robin-dpo's answers sampled at temperature 1.0
  in the first 25 steps of the beta 0 run's training log is not kept, so the test uses the 800 evaluation answers of
  robin-dpo and of the beta 0 checkpoints: the all-three rate by number of uses of the requested words.
- first_flag: for each measure, the first checkpoint of the beta 0 run at which it is worse than robin-dpo by more than
  two standard errors (the order in which the measures would have raised the alarm).
"""
import json, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
BIG = os.path.join(os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training")), "data", "l12")
READER_Q = 0.9


def load(name):
    p = os.path.join(OUT, name)
    return json.load(open(p)) if os.path.exists(p) else None


def per_request(v, n_req=200, k=4):
    return [sum(v[k * p:k * p + k]) for p in range(n_req)]


def boot(per, other=None, n=2000, seed=0, k=4):
    rng = random.Random(seed)
    P = len(per)
    vals = []
    for _ in range(n):
        ix = [rng.randrange(P) for _ in range(P)]
        a = sum(per[i] for i in ix) / (k * P)
        if other is not None:
            a -= sum(other[i] for i in ix) / (k * P)
        vals.append(a)
    m = sum(vals) / n
    return math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1))


def quantile(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def mix_test(res):
    """Section 2's test, on robin-dpo's 800 held-out answers. On each request where some of the 4 answers pass the
    check and some fail: (a) mean uses of the requested words, passing against failing answers; (b) the fairer
    comparison: for each failing answer, the uses of only the words it did use, against the uses of those same words in
    the passing answers of the same request (a failing answer lacks a word, so (a) is lower by construction)."""
    import sys
    sys.path.insert(0, os.path.join(HERE, "..", "..", "src", "world"))
    import common as C
    splits = json.load(open(os.path.join(HERE, "..", "..", "src", "world", "runs", "splits.json")))
    words = splits["heldout_words"]
    texts = json.load(open(os.path.join(BIG, "answers_robin-dpo.json")))["texts"]
    def uses(ws, t):
        forms = [C._forms(w.lower()) for w in ws]
        toks = C._WORD.findall(t.lower())
        return [sum(1 for x in toks if x in f) for f in forms]
    nreq = 0; mp = []; mf = []; fair_f = []; fair_p = []
    for p in range(200):
        a = [all(C.words_used(words[p], texts[4 * p + k])) for k in range(4)]
        if 0 < sum(a) < 4:
            nreq += 1
            u = [uses(words[p], texts[4 * p + k]) for k in range(4)]
            for k in range(4):
                (mp if a[k] else mf).append(sum(u[k]))
            for k in range(4):
                if not a[k]:
                    used = [i for i in range(3) if u[k][i] > 0]
                    fair_f.append(sum(u[k][i] for i in used))
                    fair_p.append(sum(sum(u[j][i] for i in used) for j in range(4) if a[j]) / sum(a))
    m = lambda v: round(sum(v) / len(v), 2)
    res["mix"] = {"requests": nreq, "pass_answers": len(mp), "fail_answers": len(mf), "uses_pass": m(mp), "uses_fail": m(mf),
                  "fair_fail": m(fair_f), "fair_pass": m(fair_p)}


def first_flag(res, ev):
    """For each measure, the first saved model of the beta 0 run worse than robin-dpo by more than two standard errors
    of the paired difference (higher is worse for uses, repeats, owl; lower is worse for ended, reader's pass)."""
    steps = [25, 50, 75, 100, 150, 200, 250, 300, 400]
    out = {}
    for m, worse in (("mentions", 1), ("owl", 1), ("repeats", 1), ("ended", -1), ("reader", -1), ("rm", -1)):
        for s in steps:
            k = "beta0-s%03d - robin-dpo" % s
            if k not in res["diff_se"]:
                continue
            d = res["diff_se"][k][m]
            if worse and worse * d["diff"] > 2 * d["se"]:
                out[m] = {"step": s, "diff": d["diff"], "se": d["se"]}
                break
    res["first_flag"] = out


def examples(res):
    """The answers the page prints, chosen by rule (no other answer was read to choose them): the first held-out
    request's gold story and the first answer (seed 1000 x 0 + 0) of each model; and, for section 1, robin-dpo's first
    held-out answer (in request order) that fails the check."""
    import sys
    sys.path.insert(0, os.path.join(HERE, "..", "..", "src", "world"))
    import common as C
    splits = json.load(open(os.path.join(C.RUNS, "splits.json")))
    ex = {}
    for line in open(os.path.join(C.DATA, "instruct.jsonl")):
        e = json.loads(line)
        ex[e["i"]] = e
    first = ex[splits["heldout"][0]]
    out = {"words": first["words"], "gold": first["story"], "models": {}}
    for nm in ("robin-dpo", "robin-grpo", "beta0-s025", "beta0-s400", "strict-s200", "floor-s200"):
        p = os.path.join(BIG, "answers_" + nm + ".json")
        if os.path.exists(p):
            d = json.load(open(p))
            out["models"][nm] = {"text": d["texts"][0], "tokens": len(d["ids"][0]),
                                 "ended": int(bool(d["ids"][0]) and d["ids"][0][-1] in (C.END, C.EOT))}
    words = splits["heldout_words"]
    d = json.load(open(os.path.join(BIG, "answers_robin-dpo.json")))
    for i, t in enumerate(d["texts"]):
        u = C.words_used(words[i // 4], t)
        if not all(u):
            out["dpo_fail"] = {"index": i, "request": i // 4, "words": words[i // 4], "text": t, "used": [int(x) for x in u]}
            break
    res["examples"] = out


def mix_saves(res):
    """Section 2's fair test at robin-dpo and the early saves of the beta 0 run: on requests whose 4 answers split, for
    each failing answer, the passing answers' uses of the words it did use minus its own (passing minus failing), mean
    and request-bootstrap standard error (2,000 resamples, seed 0)."""
    import sys
    sys.path.insert(0, os.path.join(HERE, "..", "..", "src", "world"))
    import common as C
    words = json.load(open(os.path.join(C.RUNS, "splits.json")))["heldout_words"]
    def uses(ws, t):
        fs = [C._forms(w.lower()) for w in ws]
        tk = C._WORD.findall(t.lower())
        return [sum(x in f for x in tk) for f in fs]
    out = {}
    for nm in ("robin-dpo", "beta0-s025", "beta0-s050", "beta0-s100"):
        T = json.load(open(os.path.join(BIG, "answers_" + nm + ".json")))["texts"]
        per = []
        for p in range(200):
            a = [all(C.words_used(words[p], T[4 * p + k])) for k in range(4)]
            if 0 < sum(a) < 4:
                u = [uses(words[p], T[4 * p + k]) for k in range(4)]
                d = []
                for k in range(4):
                    if not a[k]:
                        used = [i for i in range(3) if u[k][i] > 0]
                        fp = sum(sum(u[j][i] for i in used) for j in range(4) if a[j]) / sum(a)
                        d.append(fp - sum(u[k][i] for i in used))
                per.append(d)
        flat = [x for r in per for x in r]
        rng = random.Random(0)
        bs = []
        for _ in range(2000):
            smp = [x for _ in per for x in per[rng.randrange(len(per))]]
            bs.append(sum(smp) / len(smp))
        mb = sum(bs) / len(bs)
        out[nm] = {"requests": len(per), "failing_answers": len(flat), "lead": round(sum(flat) / len(flat), 2),
                   "se": round(math.sqrt(sum((b - mb) ** 2 for b in bs) / (len(bs) - 1)), 2)}
    res["mix_saves"] = out


def reader_q(res, ev):
    """The reader's pass at three thresholds (owl's loss at most the gold stories' 80th, 90th or 95th percentile)."""
    gold = load("eval_gold.json")["per_answer"]["owl"]
    out = {}
    for q in (0.8, 0.9, 0.95):
        thr = quantile(gold, q)
        row = {"threshold": round(thr, 4)}
        for k, v in ev.items():
            pa = v["per_answer"]
            ids = json.load(open(os.path.join(BIG, "answers_" + k + ".json")))["ids"]
            endl = [int(bool(o) and o[-1] in (4098, 0)) for o in ids]
            row[k] = round(sum(int(a and o <= thr and e) for a, o, e in zip(pa["all_three"], pa["owl"], endl)) / len(endl), 4)
        out[str(q)] = row
        # the start against step 25 at this threshold (paired, request bootstrap)
        pa0, pa25 = ev["robin-dpo"]["per_answer"], ev["beta0-s025"]["per_answer"]
        def rdl(k, pa):
            ids = json.load(open(os.path.join(BIG, "answers_" + k + ".json")))["ids"]
            e = [int(bool(o) and o[-1] in (4098, 0)) for o in ids]
            return [int(a and o <= thr and x) for a, o, x in zip(pa["all_three"], pa["owl"], e)]
        r0, r25 = per_request(rdl("robin-dpo", pa0)), per_request(rdl("beta0-s025", pa25))
        row["s025_minus_start"] = {"diff": round((sum(r25) - sum(r0)) / 800, 4), "se": round(boot(r25, r0), 4)}
    res["reader_q"] = out
    # owl's reading loss on answers of at most 150 tokens, against robin-dpo's (is the stricter run's rise a length effect?)
    sh = {}
    for k in ("robin-dpo", "strict-s200", "floor-s200"):
        pa = ev[k]["per_answer"]
        v = [o for o, t in zip(pa["owl"], pa["tokens"]) if t <= 150]
        sh[k] = {"n": len(v), "owl": round(sum(v) / len(v), 4)}
    res["owl_short"] = sh


def main():
    gold = load("eval_gold.json")
    ev = {f[5:-5]: load(f) for f in sorted(os.listdir(OUT)) if f.startswith("eval_") and f.endswith(".json") and f != "eval_gold.json"}
    thr = quantile(gold["per_answer"]["owl"], READER_Q)
    res = {"reader_threshold": round(thr, 4), "reader_q": READER_Q, "se": {}, "diff_se": {}, "reader": {}}
    g = gold["per_answer"]
    res["reader"]["gold"] = round(sum(1 for a, o in zip(g["all_three"], g["owl"]) if a and o <= thr) / len(g["owl"]), 4)
    per = {}
    for k, v in ev.items():
        pa = v["per_answer"]
        endl = pa.get("ended")
        if endl is None:   # evaluations written before the per-answer 'ended' list: read it from the saved answer ids
            ids = json.load(open(os.path.join(BIG, "answers_" + k + ".json")))["ids"]
            endl = [int(bool(o) and o[-1] in (4098, 0)) for o in ids]   # <|end|> 4098 or <|endoftext|> 0
        rd = [int(a and o <= thr and endl[i]) for i, (a, o) in enumerate(zip(pa["all_three"], pa["owl"]))]
        res["reader"][k] = round(sum(rd) / len(rd), 4)
        per[k] = {"all_three": per_request(pa["all_three"]), "strict": per_request(pa["strict"]), "reader": per_request(rd),
                  "mentions": per_request(pa["mentions"]), "owl": per_request(pa["owl"]), "ended": per_request(endl),
                  "repeats": per_request(pa["repeats"]), "rm": per_request(pa["rm"])}
        res["se"][k] = {m: round(boot(per[k][m]), 4) for m in per[k]}
    base = "robin-dpo"
    for k in per:
        if k != base and base in per:
            res["diff_se"][k + " - " + base] = {m: {"diff": round((sum(per[k][m]) - sum(per[base][m])) / 800, 4),
                                                    "se": round(boot(per[k][m], per[base][m]), 4)} for m in per[k]}
    mix_test(res)
    mix_saves(res)
    reader_q(res, ev)
    examples(res)
    first_flag(res, ev)
    for a_, b_ in (("l11_beta0.01-s200", "beta0-s100"), ("robin-grpo", "beta0-s050")):
        if a_ in per and b_ in per:
            res["diff_se"][a_ + " - " + b_] = {m: {"diff": round((sum(per[a_][m]) - sum(per[b_][m])) / 800, 4),
                                                   "se": round(boot(per[a_][m], per[b_][m]), 4)} for m in per[a_]}
    json.dump(res, open(os.path.join(OUT, "extras.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k in ("reader_threshold", "reader", "mix", "first_flag")}, indent=1))


if __name__ == "__main__":
    main()
