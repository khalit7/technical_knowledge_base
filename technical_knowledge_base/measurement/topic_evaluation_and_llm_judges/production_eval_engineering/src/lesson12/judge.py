"""judge.py: the gate's judge stage (lesson 12): Claude Opus grades every release's answer to the same request in one call.

The judge is lesson 9's gold measure, unchanged: lesson 7's rubric (step 1 the words, used sensibly; step 2 a reading
level 1 to 4 with anchors), the dataset's story as an example of a good answer, each story graded on its own in a
list, a reason before each verdict, the reply ending "S<i>: yes|no <level>". Its prompt builder and parser are imported
from lesson 9 (when_the_score_becomes_the_target/src/lesson9/gold.py, read only), so it is the same instrument lesson 9
checked against lesson 7's gold slice.

Items: the 100 even-numbered held-out requests (p = 0, 2, ..., 198), as trained, answer 0 (k = 0) of each of the 7
releases (gen.py), in an order shuffled per request (random.Random(12000 + p)): 100 calls. The rerun: the first 40 of
them (p = 0, 2, ..., 78) sent again unchanged (repeat 1): 40 calls, to see how often an unchanged judge changes a grade.

  python3 judge.py plan | run [--limit N] | analyse      (analysis lives in gate.py; this writes out/judge.json)
"""
import json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import claude12 as CL  # noqa: E402
L9 = os.path.normpath(os.path.join(HERE, "../../../when_the_score_becomes_the_target/src/lesson9"))
sys.path.insert(0, L9)
import gold as G9  # noqa: E402  (lesson 9's gold judge: SYS, MODEL, user_prompt, parse)

RELEASES = ["robin-sft", "robin-dpo", "l10-seed1", "l10-noref", "robin-grpo", "l11/seed1", "l12/beta0-s400"]
REQS = list(range(0, 200, 2))
RERUN = REQS[:40]


def answers():
    a = {}
    for r in RELEASES:
        for line in open(os.path.join(CL.BIG, f"ans_{r.replace('/', '_')}_as_trained.jsonl")):
            x = json.loads(line)
            if x["k"] == 0:
                a[(r, x["p"])] = x
    return a


def jobs():
    a = answers()
    gold = json.load(open(os.path.join(CL.BIG, "..", "l0", "gold200.json")))
    J = []
    for rep, reqs in ((0, REQS), (1, RERUN)):
        for p in reqs:
            order = list(RELEASES)
            random.Random(12000 + p).shuffle(order)
            u = G9.user_prompt(a[(order[0], p)]["words"], gold[p], [a[(r, p)]["text"] for r in order])
            J.append({"model": G9.MODEL, "system": G9.SYS, "user": u, "rep": rep, "p": p, "order": order,
                      "tag": f"judge-p{p}-r{rep}"})
    return J


def main():
    J = jobs()
    cache = CL.load_cache()
    if sys.argv[1] == "plan":
        print(len(J), "jobs,", sum(CL.reply(cache, j) is None for j in J), "to call")
        return
    if sys.argv[1] == "run":
        lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
        CL.run(J, limit=lim)
        return
    out, bad = {"model": G9.MODEL, "releases": RELEASES, "requests": REQS, "rerun": RERUN, "grades": {}}, []
    secs = []
    for j in J:
        rep = CL.reply(cache, j)
        g = G9.parse(rep, len(j["order"])) if rep else None
        if g is None:
            bad.append(j["tag"])
            continue
        r = cache[CL.key_of(j["model"], j["system"], j["user"], j["rep"])]
        secs.append(r["seconds"])
        for rel, (yes, lev) in zip(j["order"], g):
            out["grades"].setdefault(rel, {}).setdefault(str(j["rep"]), {})[str(j["p"])] = [int(yes), lev]
    out["unparsed"] = bad
    out["seconds_median"] = sorted(secs)[len(secs) // 2] if secs else None
    out["calls"] = len(secs)
    json.dump(out, open(os.path.join(HERE, "out/judge.json"), "w"))
    print("graded calls", len(secs), "unparsed", bad, "median s", out["seconds_median"])


if __name__ == "__main__":
    main()
