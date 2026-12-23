"""rules.py: the same robin answers graded by three versions of the word rule (lesson 2, the extraction rule).

The answers are the world's own: 200 held-out requests x 4 answers per checkpoint (<data>/samples_<checkpoint>.jsonl,
written by the world's evaluate.py on the GPU). Nothing is sampled here; only the rule that reads the answer changes.
  exact     a required word counts only as itself, whole word, any case ("dog", not "dogs")
  world     the world's rule (common.words_used): the word or a regular form (+s, +ed, +ing, ... ; README)
  substring the word appears anywhere in the lowercased text, even inside another word ("cat" in "catch")
  ~/kb_data/llm_training/venv/bin/python rules.py   (seconds; writes out/rules.json)
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402

W = re.compile(r"[a-z']+")


def exact(words, text):
    seen = set(W.findall(text.lower()))
    return [w.lower() in seen for w in words]


def substring(words, text):
    t = text.lower()
    return [w.lower() in t for w in words]


RULES = {"exact": exact, "world": C.words_used, "substring": substring}


def main():
    out = {"rules": list(RULES), "checkpoints": {}}
    for name in ("robin-base", "robin-sft", "robin-dpo", "robin-grpo"):
        rows = [json.loads(l) for l in open(os.path.join(C.DATA, f"samples_{name}.jsonl"))]
        per = {r: [0] * 200 for r in RULES}
        for x in rows:
            for r, f in RULES.items():
                per[r][x["prompt"]] += int(all(f(x["words"], x["text"])))
        out["checkpoints"][name] = {r: {"per_request_all_three": per[r], "score": round(sum(per[r]) / len(rows), 4)} for r in RULES}
        print(name, {r: out["checkpoints"][name][r]["score"] for r in RULES})
    # examples where exact and world disagree (robin-dpo), for the page
    rows = [json.loads(l) for l in open(os.path.join(C.DATA, "samples_robin-dpo.jsonl"))]
    ex = []
    for x in rows:
        a, b, c = all(exact(x["words"], x["text"])), all(C.words_used(x["words"], x["text"])), all(substring(x["words"], x["text"]))
        if (a, b, c) != (True, True, True) and (a, b, c) != (False, False, False):
            ex.append({"prompt": x["prompt"], "sample": x["sample"], "words": x["words"], "exact": a, "world": b, "substring": c,
                       "per": {r: f(x["words"], x["text"]) for r, f in RULES.items()}, "text": x["text"][:400]})
    out["disagree_examples_dpo"] = ex[:40]
    out["n_disagree_dpo"] = len(ex)
    json.dump(out, open(os.path.join(HERE, "out/rules.json"), "w"), indent=1)


main()
