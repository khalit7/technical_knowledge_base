"""Score the guest's 400 Natural Questions answers with every metric of lesson 3; writes out/guest.json.

Inputs (outside the repo, EVAL_L3): qwen05b_nq.jsonl, qwen05i_nq.jsonl (guest.py), match_base.jsonl,
match_instruct.jsonl (matcher.py); in this folder: claude_cache.jsonl (claude_free.py) and read_all.json, the verdict
on every one of the 400 answers, read against the question and the full reference list (its "rule" says how), by the
model that wrote the page (not a person). Round 1 (2026-12-23) replaced reviewed.json, which covered only the 148
answers four graders disagreed on.
  python3 score_guest.py list     print every answer whose graders (all six, with Claude where run) disagree
  python3 score_guest.py          write out/guest.json
"""
import json, math, os, sys
import metrics as M

HERE = os.path.dirname(os.path.abspath(__file__))
L3 = os.environ.get("EVAL_L3", os.path.expanduser("~/kb_data/evaluation/l3"))
FILES = {"base": ("qwen05b_nq.jsonl", "match_base.jsonl"), "instruct": ("qwen05i_nq.jsonl", "match_instruct.jsonl")}


def load():
    rows = {}
    for name, (a, mfile) in FILES.items():
        R = [json.loads(l) for l in open(os.path.join(L3, a))][:200]
        mt = {json.loads(l)["index"]: json.loads(l) for l in open(os.path.join(L3, mfile))}
        for r in R:
            o, refs = r["output"], r["answers"]
            m = mt[r["index"]]
            r.update(model=name, em_raw=M.exact_raw(o, refs), em=M.exact(o, refs), contains=M.contains(o, refs),
                     f1=M.f1(o, refs), f1_5=int(M.f1(o, refs) >= 0.5), match_with=int(m["p_yes_with"] > 0.5),
                     match_without=int(m["p_yes_without"] > 0.5), p_with=m["p_yes_with"], p_without=m["p_yes_without"])
        rows[name] = R
    cl = {}
    p = os.path.join(HERE, "claude_cache.jsonl")
    if os.path.exists(p):
        for l in open(p):
            c = json.loads(l); cl[(c["model"], c["index"])] = int(c["verdict"]["correct"])
    for name, R in rows.items():
        for r in R:
            if (name, r["index"]) in cl:
                r["claude_free"] = cl[(name, r["index"])]
    return rows


GR = ["em", "contains", "f1_5", "match_with"]


def mean(v):
    return sum(v) / len(v)


def main():
    rows = load()
    rv = {(x["model"], x["index"]): x for x in json.load(open(os.path.join(HERE, "read_all.json")))["verdicts"]}
    if len(sys.argv) > 1 and sys.argv[1] == "list":
        for name, R in rows.items():
            for r in R:
                v = {g: r[g] for g in GR + ["match_without"]}
                if "claude_free" in r:
                    v["claude_free"] = r["claude_free"]
                if len(set(v.values())) > 1:
                    print(json.dumps({"model": name, "index": r["index"], "q": r["question"], "refs": r["answers"],
                                      "out": r["output"], **v}))
        return
    out = {"n": 200, "models": {}, "agree": {}, "examples": {}}
    for name, R in rows.items():
        for r in R:
            k = (name, r["index"])
            r["reviewed"] = int(rv[k]["correct"]); r["note"] = rv[k].get("note", "")
        out["models"][name] = {g: mean([r[g] for r in R]) for g in
                               ["em_raw", "em", "contains", "f1", "f1_5", "match_with", "match_without", "reviewed"]}
        out["models"][name]["mean_words"] = mean([len(r["output"].split()) for r in R])
    # agreement of each grader with the reviewed verdict, over all 400 answers (and the 60 Claude graded)
    allr = rows["base"] + rows["instruct"]
    for g in ["em_raw", "em", "contains", "f1_5", "match_with", "match_without"]:
        tp = sum(1 for r in allr if r[g] and r["reviewed"]); fp = sum(1 for r in allr if r[g] and not r["reviewed"])
        fn = sum(1 for r in allr if not r[g] and r["reviewed"]); tn = len(allr) - tp - fp - fn
        out["agree"][g] = {"agree": (tp + tn) / len(allr), "false_pass": fp, "false_fail": fn, "tp": tp, "tn": tn, "n": len(allr)}
    sub = [r for r in allr if "claude_free" in r]
    for g in ["em", "contains", "f1_5", "match_with", "match_without", "claude_free"]:
        tp = sum(1 for r in sub if r[g] and r["reviewed"]); fp = sum(1 for r in sub if r[g] and not r["reviewed"])
        fn = sum(1 for r in sub if not r[g] and r["reviewed"])
        out["agree"]["sub60_" + g] = {"agree": (len(sub) - fp - fn) / len(sub), "false_pass": fp, "false_fail": fn, "n": len(sub)}
    # AUC of the matcher's probability of Yes (ties counted as half): how often a right answer outranks a wrong one
    def auc(key):
        pos = [r[key] for r in allr if r["reviewed"]]; neg = [r[key] for r in allr if not r["reviewed"]]
        return sum((p > q) + 0.5 * (p == q) for p in pos for q in neg) / (len(pos) * len(neg))
    out["auc"] = {"p_with": auc("p_with"), "p_without": auc("p_without")}
    out["n_correct"] = {"base": sum(r["reviewed"] for r in rows["base"]), "instruct": sum(r["reviewed"] for r in rows["instruct"]),
                        "sub60": sum(r["reviewed"] for r in sub)}
    # paired: instruct minus base, same 200 questions, per metric
    out["paired"] = {}
    B = {r["index"]: r for r in rows["base"]}
    for g in ["em", "contains", "f1", "match_with", "reviewed"]:
        d = [r[g] - B[r["index"]][g] for r in rows["instruct"]]
        m = mean(d); s = math.sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1)) / math.sqrt(len(d))
        out["paired"][g] = {"diff": m, "se": s, "lo": m - 1.96 * s, "hi": m + 1.96 * s}
    # Instruct answers that apologise or decline (a word search), and how many the matcher with the reference passes
    dec = [r for r in rows["instruct"] if any(w in r["output"].lower() for w in
                                              ("sorry", "apologize", "artificial intelligence", "ai language"))]
    out["declines"] = {"n": len(dec), "matcher_with_yes": sum(r["match_with"] for r in dec),
                       "reviewed_correct": sum(r["reviewed"] for r in dec)}
    out["rows"] = {name: [{k: r.get(k) for k in ["index", "question", "answers", "output", "em_raw", "em", "contains", "f1",
                                                  "match_with", "match_without", "p_with", "p_without", "claude_free",
                                                  "reviewed", "note"]} for r in R] for name, R in rows.items()}
    json.dump(out, open(os.path.join(HERE, "out/guest.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("rows", "examples")}, indent=1))


if __name__ == "__main__":
    main()
