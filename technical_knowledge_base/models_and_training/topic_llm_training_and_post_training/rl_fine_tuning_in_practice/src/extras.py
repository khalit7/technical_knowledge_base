"""extras.py: CPU-only numbers the page quotes, from this page's out/ (writes out/extras.json).

- se: for each evaluated checkpoint, the standard error of its all-three rate over the 200 held-out prompts
  (a prompt bootstrap: resample the 200 prompts with replacement, 2,000 times, seed 0; each prompt carries its 4 answers).
- diff_se: the same for the difference between two checkpoints on the same prompts and seeds (paired bootstrap).
- groups: for the worked step (step_one.json), the per-group pass counts, which groups are all the same, and the
  advantages of every answer of the worked group (chosen by a stated rule below), with the population and the
  sample (n - 1) standard deviation; grpo.py uses torch's default, the sample one.
- bent: section 8's example answers (the rule is in main).
- p_same: the chance that a group of G answers all score the same when each passes independently with probability p,
  p^G + (1 - p)^G, at the rates the page quotes.
"""
import json, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def load(name):
    p = os.path.join(OUT, name)
    return json.load(open(p)) if os.path.exists(p) else None


def boot(per, other=None, n=2000, seed=0):
    rng = random.Random(seed)
    P = len(per)
    vals = []
    for _ in range(n):
        ix = [rng.randrange(P) for _ in range(P)]
        a = sum(per[i] for i in ix) / (4 * P)
        if other is not None:
            a -= sum(other[i] for i in ix) / (4 * P)
        vals.append(a)
    m = sum(vals) / n
    return math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1))


def main():
    res = {"se": {}, "diff_se": {}}
    ev = {f[5:-5]: load(f) for f in sorted(os.listdir(OUT)) if f.startswith("eval_") and f.endswith(".json")}
    per = {k: v["per_prompt_all_three"] for k, v in ev.items() if v and "per_prompt_all_three" in v}
    for k, v in per.items():
        res["se"][k] = round(boot(v), 4)
    pairs = [("long-s200", "robin-dpo"), ("seed1", "long-s200"), ("g4", "long-s200"), ("g8", "long-s200"),
             ("beta0.01", "long-s200"), ("beta0.16", "long-s200"), ("frac", "long-s200"), ("rft", "long-s200"),
             ("dpo2", "long-s200"), ("from_sft", "long-s200"), ("long", "long-s200"), ("rft", "robin-dpo"), ("dpo2", "robin-dpo"), ("rft_lr1e-4", "long-s200"), ("rft_lr1e-4", "robin-dpo"), ("rft_lr1e-4", "rft")]
    for a, b in pairs:
        if a in per and b in per:
            res["diff_se"][f"{a} - {b}"] = {"diff": round((sum(per[a]) - sum(per[b])) / 800, 4), "se": round(boot(per[a], per[b]), 4)}
    s1 = load("step_one.json")
    if s1:
        G = []
        for g in s1["groups"]:
            r = [a["all_three"] for a in g["answers"]]
            G.append({"words": g["words"], "passes": sum(r), "all_same": len(set(r)) == 1})
        res["groups"] = {"per_group": G, "all_same": sum(g["all_same"] for g in G), "passes": sum(g["passes"] for g in G)}
        # the worked group, by rule: the first group (in the batch's order) with both passes and failures, whose pass
        # count is closest to the batch's mean pass count per group
        mean_pass = res["groups"]["passes"] / len(G)
        mixed = [i for i, g in enumerate(G) if not g["all_same"]]
        w = min(mixed, key=lambda i: (abs(G[i]["passes"] - mean_pass), i))
        r = [a["all_three"] for a in s1["groups"][w]["answers"]]
        mu = sum(r) / len(r)
        pop = math.sqrt(sum((x - mu) ** 2 for x in r) / len(r))
        smp = math.sqrt(sum((x - mu) ** 2 for x in r) / (len(r) - 1))
        res["worked"] = {"index": w, "words": s1["groups"][w]["words"], "r": r, "mean": round(mu, 4), "std_sample": round(smp, 4),
                         "std_population": round(pop, 4), "adv_pass": round((1 - mu) / (smp + 1e-4), 4),
                         "adv_fail": round((0 - mu) / (smp + 1e-4), 4), "rule": "first mixed group whose pass count is closest to the batch mean"}
    # the rare outcome gets the large weight: groups of 16 with 1, 15 and 8 passes, advantages as grpo.py computes them
    def advs(k, G_=16):
        r = [1] * k + [0] * (G_ - k); mu = sum(r) / G_
        sd = math.sqrt(sum((x - mu) ** 2 for x in r) / (G_ - 1)) + 1e-4
        a = [(x - mu) / sd for x in r]
        return {"pass": round(a[0], 4), "fail": round(a[-1], 4), "total_abs": round(sum(abs(x) for x in a), 4)}
    res["rare"] = {str(k): advs(k) for k in (1, 15, 8)}
    res["rare"]["1_population_std"] = round((1 - 1 / 16) / math.sqrt((1 / 16) * (15 / 16)), 4)   # RL lesson 8 divides by 16
    g = load("grpo_long.json")
    ps = pe = None
    if g:
        R = g["rows"][:200]
        ps = round(sum(r["reward"] for r in R[:10]) / 10, 4)
        pe = round(sum(r["reward"] for r in R[-10:]) / 10, 4)
    q = lambda p, G_: round(p ** G_ + (1 - p) ** G_, 4)
    res["p_same"] = {"p_start": ps, "p_end": pe, "curve": [dict(p=round(x / 100, 2), **{f"g{G_}": q(x / 100, G_) for G_ in (4, 8, 16)}) for x in range(50, 101)],
                     "at": {f"g{G_}": {"start": q(ps, G_), "end": q(pe, G_)} for G_ in (4, 8, 16)} if ps else None}
    # section 8's example: the first held-out request's first answer (seed 0) from robin-dpo and robin-grpo, by that
    # rule (no choosing); the answers are kept outside the repository by rl_runs.py, so the two texts are copied here
    big = os.path.join(os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training")), "data", "l11")
    world = os.path.normpath(os.path.join(HERE, "../../src/world"))
    bent = {"words": json.load(open(os.path.join(world, "runs", "splits.json")))["heldout_words"][0], "seed": 0}
    for ck in ("robin-dpo", "robin-grpo"):
        f = os.path.join(big, f"answers_{ck}.json")
        if os.path.exists(f):
            bent[ck] = json.load(open(f))["texts"][0]
    import sys
    sys.path.insert(0, world)
    try:   # common.py needs torch; with it, count the uses as rl_runs.py's mentions does
        C = __import__("common")
        for ck in ("robin-dpo", "robin-grpo"):
            if ck in bent:
                fs = [C._forms(w) for w in bent["words"]]
                bent[ck + "_uses"] = sum(1 for t in C._WORD.findall(bent[ck].lower()) if any(t in x for x in fs))
    except ImportError:
        old = load("extras.json") or {}
        for ck in ("robin-dpo", "robin-grpo"):
            if ck + "_uses" in old.get("bent", {}):
                bent[ck + "_uses"] = old["bent"][ck + "_uses"]
    res["bent"] = bent
    ca = load("check_audit.json")
    if ca:
        res["check"] = ca
        res["gold"] = {"heldout": ca["heldout"]["rate"], "train": ca["train_pool"]["rate"]}
    json.dump(res, open(os.path.join(OUT, "extras.json"), "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("se", "diff_se")}, indent=0)[:3000])
    if "worked" in res:
        print("worked", res["worked"])


if __name__ == "__main__":
    main()
