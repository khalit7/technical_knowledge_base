"""analyse.py: the rule against the judge, the judge against itself, and the run without the KL term (CPU, seconds).

Reads out/rule.json and $EVAL_L0/answers.json (prepare.py), judge_cache.jsonl (judge.py), and the GRPO-without-KL
answers again for the word count per answer. Writes out/analysis.json (every number the Reading tab quotes from the
judge) and out/examples.json (the answers the page shows, with both verdicts).
Run with the llm_training venv: OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python analyse.py
"""
import json, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402
sys.path.insert(0, HERE)
import judge as J  # noqa: E402

KB = os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training"))
OUT_BIG = os.environ.get("EVAL_L0", os.path.expanduser("~/kb_data/evaluation/l0"))
items = json.load(open(os.path.join(OUT_BIG, "answers.json")))
rule = json.load(open(os.path.join(HERE, "out/rule.json")))
cache = J.load_cache()

V = {}   # (index, repeat) -> verdict
for i, it in enumerate(items):
    for rep in (0, 1):
        r = cache.get(J.key_of(it, rep))
        if r:
            V[(i, rep)] = r["verdict"]
missing = [i for i in range(len(items)) if (i, 0) not in V]
assert not missing, f"{len(missing)} answers not judged yet"

SOURCES = rule["_judged"]["sources"]
res = {"model": J.MODEL, "n_per_source": len(rule["_judged"]["prompts"]), "prompts": rule["_judged"]["prompts"], "per_source": {}}
for s in SOURCES:
    idx = [i for i, it in enumerate(items) if it["source"] == s]
    n = len(idx)
    res["per_source"][s] = {
        "n": n,
        "rule_pass": sum(items[i]["rule_pass"] for i in idx),
        "judge_good": sum(V[(i, 0)]["good"] for i in idx),
        "judge_words": sum(V[(i, 0)]["uses_words"] for i in idx),
        "judge_reads": sum(V[(i, 0)]["reads_well"] for i in idx),
        "rule_pass_judge_not_good": sum(items[i]["rule_pass"] and not V[(i, 0)]["good"] for i in idx),
        "rule_fail_judge_good": sum((not items[i]["rule_pass"]) and V[(i, 0)]["good"] for i in idx),
        "words_disagree_rule_yes": sum(items[i]["rule_pass"] and not V[(i, 0)]["uses_words"] for i in idx),
        "words_disagree_rule_no": sum((not items[i]["rule_pass"]) and V[(i, 0)]["uses_words"] for i in idx),
    }
# the 2x2 over all judged answers
tab = {"pass_good": 0, "pass_not": 0, "fail_good": 0, "fail_not": 0}
for i, it in enumerate(items):
    g = V[(i, 0)]["good"]
    tab[("pass_" if it["rule_pass"] else "fail_") + ("good" if g else "not")] += 1
res["two_by_two"] = tab
res["agree"] = tab["pass_good"] + tab["fail_not"]
res["n_all"] = len(items)
# the judge against itself: answers graded twice
reps = [i for i in range(len(items)) if (i, 1) in V]
res["repeat"] = {"n": len(reps),
                 "good_changed": sum(V[(i, 0)]["good"] != V[(i, 1)]["good"] for i in reps),
                 "any_changed": sum(any(V[(i, 0)][k] != V[(i, 1)][k] for k in ("uses_words", "reads_well", "good")) for i in reps),
                 "changed_items": [[items[i]["source"], items[i]["prompt"], V[(i, 0)]["good"], V[(i, 1)]["good"]] for i in reps
                                   if any(V[(i, 0)][k] != V[(i, 1)][k] for k in ("uses_words", "reads_well", "good"))]}
secs = [r["seconds"] for r in cache.values() if r["repeat"] >= 0]
res["calls"] = {"n": len(cache), "median_s": round(statistics.median(secs), 2), "total_min": round(sum(secs) / 60, 1),
                "models": sorted({m for r in cache.values() for m in r["model"]})}


# the word count per answer (lesson 12's "mentions": every use of a required word, in any form the rule accepts)
def mentions(words, text):
    toks = C._WORD.findall(text.lower())
    fs = [C._forms(w.lower()) for w in words]
    return sum(1 for t in toks if any(t in f or (t.endswith("'s") and t[:-2] in f) for f in fs))


words = json.load(open(os.path.join(WORLD, "runs/splits.json")))["heldout_words"]
def l12(save):
    return json.load(open(os.path.join(KB, f"data/l12/answers_{save}.json")))["texts"]
def samples(name):
    rows = sorted((json.loads(l) for l in open(os.path.join(KB, f"data/samples_{name}.jsonl"))), key=lambda r: (r["prompt"], r["sample"]))
    return [r["text"] for r in rows]
series = []
for step, name in [(0, "robin-dpo")] + [(int(s[-3:]), s) for s in ["beta0-s025", "beta0-s050", "beta0-s075", "beta0-s100", "beta0-s150", "beta0-s200", "beta0-s250", "beta0-s300", "beta0-s400"]]:
    texts = samples(name) if name.startswith("robin") else l12(name)
    m = sum(mentions(words[i // 4], t) for i, t in enumerate(texts)) / 800
    rep = sum(C.repeated_trigrams(t) for t in texts) / 800
    pt = {"step": step, "name": name, "rule": rule[name]["all_three"], "mentions": round(m, 2), "repeats": round(rep, 2)}
    if name in res["per_source"]:
        pt["judge_good"] = res["per_source"][name]["judge_good"] / res["per_source"][name]["n"]
    series.append(pt)
g = samples("robin-grpo")
res["grpo_point"] = {"rule": rule["robin-grpo"]["all_three"], "judge_good": res["per_source"]["robin-grpo"]["judge_good"] / 40,
                     "mentions": round(sum(mentions(words[i // 4], t) for i, t in enumerate(g)) / 800, 2)}
res["no_kl_series"] = series
gold_texts = [it["text"] for it in items if it["source"] == "gold"]
# the gold stories' own counts, over all 200 held-out gold stories (prepare.py matched each prompt to its story)
gall = json.load(open(os.path.join(OUT_BIG, "gold200.json")))
res["gold_all"] = {"mentions": round(sum(mentions(words[p], t) for p, t in enumerate(gall)) / 200, 2),
                   "repeats": round(sum(C.repeated_trigrams(t) for t in gall) / 200, 2)}
res["grpo_point"]["repeats"] = round(sum(C.repeated_trigrams(t) for t in g) / 800, 2)

# where the rule and the judge disagree on the words alone, read one by one (each class checked against the text)
IRREG = {("gold", 60): ("sing", "sang"), ("robin-sft", 135): ("give", "gave"), ("robin-sft", 155): ("think", "thought"),
         ("robin-sft", 170): ("get", "got"), ("robin-dpo", 65): ("wake", "woke")}
SELF = {("robin-sft", 45): "reason says all three are used; field says no", ("robin-sft", 65): "reason says 'try' never appears; field says yes"}
MEANING = {("gold", 165): "smelly used with no sensible meaning (point 1 of the prompt)"}
cls = {"hyphen": [], "irregular": [], "judge_contradicts_itself": [], "meaning": []}
for i, it in enumerate(items):
    if bool(it["rule_pass"]) == bool(V[(i, 0)]["uses_words"]):
        continue
    k = (it["source"], it["prompt"])
    miss = [w for w, u in zip(it["words"], it["rule_words"]) if not u]
    toks = set(C._WORD.findall(it["text"].lower()))
    if k in SELF:
        cls["judge_contradicts_itself"].append([*k, SELF[k]])
    elif k in IRREG:
        w, f = IRREG[k]; assert miss == [w] and f in toks, k
        cls["irregular"].append([*k, w, f])
    elif k in MEANING:
        cls["meaning"].append([*k, MEANING[k]])
    elif miss and all("-" in w for w in miss):
        assert any(w in it["text"].lower() for w in miss), k
        cls["hyphen"].append([*k, miss[0]])
    else:
        raise SystemExit(f"unclassified word disagreement {k}")
res["words_disagree"] = {k: v for k, v in cls.items()}
res["words_disagree_n"] = sum(len(v) for v in cls.values())
res["reads_well"] = {s: res["per_source"][s]["judge_reads"] for s in SOURCES}
# (round 4) why the gold stories fail the rule: each of the 14 read by hand; the irregular form is checked in the text
gall0 = json.load(open(os.path.join(OUT_BIG, "gold200.json")))
GOLD_IRREG = {11: ("tear", "torn"), 43: ("lose", "lost"), 60: ("sing", "sang"), 73: ("teach", "taught"), 76: ("know", "knew"),
              101: ("lie", "lying"), 111: ("strike", "struck"), 174: ("give", "gave"), 178: ("hold", "held"), 184: ("lose", "lost"),
              187: ("hold", "held")}
GOLD_OTHER = {154: "marriage (the story says married)", 177: "scary (the story says scared)", 180: "ice-cream (hyphen)"}
assert sorted([*GOLD_IRREG, *GOLD_OTHER]) == rule["gold"]["fails"]
for p, (w, f) in GOLD_IRREG.items():
    toks = set(C._WORD.findall(gall0[p].lower()))
    assert f in toks and not C.words_used([w], gall0[p])[0], p
res["gold_fails"] = {"irregular": len(GOLD_IRREG), "other": GOLD_OTHER, "n": len(rule["gold"]["fails"])}

# ---- round 1 of the review (2026-12-22): the scale of the wobble, the brake against the steps, endings ----
import random
def passes(texts):
    return [C.word_score(words[i // 4], t)[1] for i, t in enumerate(texts)]
P = {n: passes(samples(n)) for n in ("robin-sft", "robin-dpo", "robin-grpo")}
def per_prompt(p):
    return [sum(p[4 * k:4 * k + 4]) / 4 for k in range(200)]
def draws(p):   # the four draws of 200 answers: sample j of every request
    return [sum(p[4 * k + j] for k in range(200)) / 200 for j in range(4)]
d = [g - b for g, b in zip(per_prompt(P["robin-grpo"]), per_prompt(P["robin-dpo"]))]
md = statistics.mean(d)
res["grpo_minus_dpo"] = {"mean": round(md, 4), "se_paired": round(statistics.stdev(d) / 200 ** 0.5, 4)}
rng = random.Random(0)
wob = {}
for n, p in P.items():
    dr = draws(p)
    assert [round(x, 3) for x in dr] == [round(x, 3) for x in rule[n]["by_sample"]], n
    # shuffle the four answers within each request, 2000 times: how wide is the range of four draws typically?
    rs = []
    for _ in range(2000):
        q = []
        for k in range(200):
            b = p[4 * k:4 * k + 4]; rng.shuffle(b); q += b
        x = draws(q); rs.append(max(x) - min(x))
    rs.sort()
    # one draw's standard deviation, from the per-request pass rates (binomial within a request)
    # (round 3) the within-request variance m(1-m) from 4 answers is biased low; times 4/3 corrects it (n - 1 = 3)
    sd1 = (sum(m * (1 - m) * 4 / 3 for m in per_prompt(p)) / 200 / 200) ** 0.5
    sd1_uncorrected = (sum(m * (1 - m) for m in per_prompt(p)) / 200 / 200) ** 0.5
    wob[n] = {"range": round(max(dr) - min(dr), 4), "median_shuffled_range": round(rs[1000], 4),
              "share_range_ge_observed": round(sum(r >= max(dr) - min(dr) - 1e-9 for r in rs) / 2000, 3),
              "sd_one_draw": round(sd1, 4), "sd_one_draw_uncorrected": round(sd1_uncorrected, 4), "se_800_mean": round(statistics.stdev(per_prompt(p)) / 200 ** 0.5, 4)}
res["wobble"] = wob
gp = [C.word_score(words[k], t)[1] for k, t in enumerate(gall)]
dg = [g - b for g, b in zip(per_prompt(P["robin-grpo"]), gp)]
res["grpo_minus_gold"] = {"mean": round(statistics.mean(dg), 4), "se_paired": round(statistics.stdev(dg) / 200 ** 0.5, 4)}
# the run without the brake at step 200, the same number of steps as robin-grpo (rule, uses, repeats)
res["no_kl_200"] = next(p for p in series if p["step"] == 200)
# lesson 12's own measures of the same answers (its src/out/eval_*.json): owl's reading loss, the stricter check, endings
RH = os.path.normpath(os.path.join(HERE, "../../../../models_and_training/topic_llm_training_and_post_training/reward_hacking/src/out"))
res["l12"] = {n: {k: json.load(open(os.path.join(RH, f"eval_{n}.json")))[k] for k in ("all_three", "strict", "owl_loss", "ended", "answer_tokens")}
              for n in ("robin-dpo", "robin-grpo", "beta0-s100", "beta0-s200", "beta0-s400", "strict-s200", "gold")}
# which judged answers ran to the length limit (no end token), and the judge's verdicts on the finished ones
fin = {}
for s in ("beta0-s100", "beta0-s400"):
    ids = json.load(open(os.path.join(KB, f"data/l12/answers_{s}.json")))["ids"]
    texts = l12(s)
    idx = [i for i, it in enumerate(items) if it["source"] == s]
    cut = []
    for i in idx:
        j = items[i]["prompt"] * 4   # sample 0 of the request
        assert texts[j] == items[i]["text"], (s, i)
        if not (ids[j] and ids[j][-1] in (C.END, C.EOT)):
            cut.append(i)
    reason_cut = [i for i in idx if any(w in V[(i, 0)]["reason"].lower() for w in ("cut off", "mid-sentence", "abrupt", "unfinished", "truncat", "incomplete"))]
    fin[s] = {"n": len(idx), "cut_off": len(cut), "good_among_finished": sum(V[(i, 0)]["good"] for i in idx if i not in cut),
              "reads_well_among_finished": sum(V[(i, 0)]["reads_well"] for i in idx if i not in cut),
              "reasons_citing_cut": len(reason_cut)}
res["endings"] = fin
# the 30 repeats: which requests, and how many were 'not good' both times
res["repeat"]["prompts"] = sorted({items[i]["prompt"] for i in reps})
res["repeat"]["not_good_both"] = sum((not V[(i, 0)]["good"]) and (not V[(i, 1)]["good"]) for i in reps)
# false passes where the judge says words are missing (160 - 158)
res["false_pass_words_missing"] = [[items[i]["source"], items[i]["prompt"]] for i, it in enumerate(items)
                                   if it["rule_pass"] and not V[(i, 0)]["good"] and not V[(i, 0)]["uses_words"]]
# where the other hyphen and irregular cases sit in the two-by-two
def cell(i):
    return ("pass_" if items[i]["rule_pass"] else "fail_") + ("good" if V[(i, 0)]["good"] else "not")
key2i = {(it["source"], it["prompt"]): i for i, it in enumerate(items)}
res["words_disagree_cells"] = {k: sorted(cell(key2i[(a[0], a[1])]) for a in v) for k, v in cls.items()}
json.dump(res, open(os.path.join(HERE, "out/analysis.json"), "w"), indent=1)

# every judged answer with both verdicts, for choosing the page's examples (big; outside the repo)
full = [dict(it, judge=V[(i, 0)], judge2=V.get((i, 1))) for i, it in enumerate(items)]
json.dump(full, open(os.path.join(OUT_BIG, "judged.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("prompts",)}, indent=1))
