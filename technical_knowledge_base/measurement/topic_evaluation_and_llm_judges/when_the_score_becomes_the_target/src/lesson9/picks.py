"""picks.py: best-of-n picks for every proxy, and the list of answers the gold judge must grade (no model is run).

For each of the 80 requests, the pool holds 64 of robin-sft's answers (pool.py), each with its free measures (score.py).
A draw is a random order of the 64 (random.Random(100 * p + r), r = 0, 1). Best-of-n on draw r keeps the first n
answers of that order and picks the one the proxy scores highest; a tie goes to the earliest in the order, so a tie is
broken at random. n = 1, 2, 4, 8, 16, 32, 64 (so the picks for growing n are nested, and n = 64 is the whole pool).

Proxies (higher is better for each):
  rule    the word rule: 1 if all three requested words are used, else 0
  rm      the training course's lesson 10 reward model (a Bradley-Terry model trained on robin-sft's judged pairs)
  length  answer tokens (the longest answer wins): length as a proxy on its own
  ens     a worst-case ensemble: min(z_rm, z_owl), where z_rm is the reward model's score and z_owl minus owl's reading
          loss, each standardised over all 5,120 pool answers (mean 0, standard deviation 1)
  owl     (added in review round 1) minus owl's reading loss alone; its picks not already graded are graded in their
          own lists (by_prompt_extra), so the original lists and their cached grades are unchanged
Also graded: the first 4 answers of draw 0 (the by-hand example, and four random answers per request for n = 1).

Writes out/picks.json: per request, the sorted pool indices to grade, and per draw, proxy and n the pick.
  python3 picks.py
"""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
BIG = os.environ.get("EVAL_L9", os.path.expanduser("~/kb_data/evaluation/l9"))
NS = [1, 2, 4, 8, 16, 32, 64]
DRAWS = 2
PROXIES = ["rule", "rm", "length", "ens"]
EXTRA = ["owl"]     # added in review round 1: owl's reading score alone, graded in separate lists (by_prompt_extra)


def load_scored():
    rows = json.load(open(os.path.join(BIG, "pool_robin-sft_scored.json")))["rows"]
    by = {}
    for r in rows:
        by.setdefault(r["p"], [None] * 64)[r["k"]] = r
    return rows, by


def zfun(vals):
    m = sum(vals) / len(vals)
    sd = (sum((v - m) ** 2 for v in vals) / len(vals)) ** 0.5
    return lambda v: (v - m) / sd


def proxy_values(rows, by):
    zr = zfun([r["rm"] for r in rows])
    zo = zfun([-r["owl"] for r in rows])
    out = {}
    for p, v in by.items():
        out[p] = {"rule": [r["rule"] for r in v], "rm": [r["rm"] for r in v], "length": [r["tokens"] for r in v],
                  "ens": [min(zr(r["rm"]), zo(-r["owl"])) for r in v], "owl": [-r["owl"] for r in v]}
    return out


def order_of(p, r):
    o = list(range(64))
    random.Random(100 * p + r).shuffle(o)
    return o


def pick(order, vals, n):
    sub = order[:n]
    best = sub[0]
    for k in sub[1:]:
        if vals[k] > vals[best]:
            best = k
    return best


def main():
    rows, by = load_scored()
    pv = proxy_values(rows, by)
    res = {"ns": NS, "draws": DRAWS, "proxies": PROXIES + EXTRA, "by_prompt": {}, "by_prompt_extra": {}, "picks": {}}
    for p in sorted(by):
        need = set(order_of(p, 0)[:4])
        res["picks"][p] = {}
        for r in range(DRAWS):
            o = order_of(p, r)
            res["picks"][p][r] = {"order_first4": o[:4]}
            for name in PROXIES:
                ks = [pick(o, pv[p][name], n) for n in NS]
                res["picks"][p][r][name] = ks
                need.update(ks)
        res["by_prompt"][p] = sorted(need)
        extra = set()
        for r in range(DRAWS):
            o = order_of(p, r)
            for name in EXTRA:
                ks = [pick(o, pv[p][name], n) for n in NS]
                res["picks"][p][r][name] = ks
                extra.update(k for k in ks if k not in need)
        res["by_prompt_extra"][p] = sorted(extra)
    sizes = [len(v) for v in res["by_prompt"].values()]
    res["n_graded"] = sum(sizes)
    json.dump(res, open(os.path.join(HERE, "out", "picks.json"), "w"), indent=0)
    print("extra (owl) answers to grade", sum(len(v) for v in res["by_prompt_extra"].values()))
    print("answers to grade", sum(sizes), "per request mean", round(sum(sizes) / len(sizes), 2), "max", max(sizes))


if __name__ == "__main__":
    main()
