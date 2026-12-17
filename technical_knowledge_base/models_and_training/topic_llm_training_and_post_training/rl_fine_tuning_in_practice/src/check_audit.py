"""check_audit.py: what the word check (the reward) accepts and refuses, on human-written stories (CPU, seconds).

  $P check_audit.py        (P = the world's venv python; writes out/check_audit.json)

- The gold stories (the human-quality stories TinyStories-Instruct gives with each request) of the 200 held-out
  requests and of the 13,259-request training pool: the share that pass for all three words, and for each failure
  which word was missed (and how often a gold story uses the requested words, in any accepted form) and whether the story uses a form of it the rule does not accept: an irregular form (the
  story has a word that starts with the same three letters, such as "lost" for "lose"), or nothing like it at all.
- Requests that no answer can pass: a required word with a character the rule's word splitter drops (a hyphen,
  as in "ice-cream"), so the word can never be found.
- The page's example of an irregular form, chosen by a rule: the first held-out request (in the split's order) whose
  gold story fails only because of a form starting with the same three letters.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402


def audit(exs):
    fails, kinds, impossible = 0, {"irregular_form": 0, "absent": 0}, 0
    for e in exs:
        if any(not re.fullmatch(r"[a-z']+", w.lower()) for w in e["words"]):
            impossible += 1
        u = C.words_used(e["words"], e["story"])
        if all(u):
            continue
        fails += 1
        toks = C._WORD.findall(e["story"].lower())
        for w, ok in zip(e["words"], u):
            if not ok:
                kinds["irregular_form" if any(t[:3] == w.lower()[:3] for t in toks) else "absent"] += 1
    return {"n": len(exs), "pass_all_three": len(exs) - fails, "rate": round((len(exs) - fails) / len(exs), 4),
            "missed_words": kinds, "impossible_requests": impossible}


def main():
    s = json.load(open(os.path.join(C.RUNS, "splits.json")))
    ex = {}
    for line in open(os.path.join(C.DATA, "instruct.jsonl")):
        e = json.loads(line); ex[e["i"]] = e
    ho = [ex[i] for i in s["heldout"]]
    tr = [ex[i] for i in s["train"]]
    res = {"heldout": audit(ho), "train_pool": audit(tr)}
    # uses of the requested words per gold story (any accepted form), counted as rl_runs.py's mentions counts answers
    men = lambda e: sum(1 for t in C._WORD.findall(e["story"].lower()) if any(t in C._forms(w.lower()) for w in e["words"]))
    res["heldout"]["mentions"] = round(sum(men(e) for e in ho) / len(ho), 3)
    res["impossible_examples"] = sorted({w for e in tr + ho for w in e["words"] if not re.fullmatch(r"[a-z']+", w.lower())})[:20]
    for e in ho:
        u = C.words_used(e["words"], e["story"])
        if all(u):
            continue
        toks = C._WORD.findall(e["story"].lower())
        miss = [w for w, ok in zip(e["words"], u) if not ok]
        if len(miss) == 1 and any(t[:3] == miss[0][:3] for t in toks):
            forms = sorted({t for t in toks if t[:3] == miss[0][:3]})
            res["example"] = {"words": e["words"], "missed": miss[0], "story_form": forms, "story": e["story"]}
            break
    json.dump(res, open(os.path.join(HERE, "out", "check_audit.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "example"}, indent=1))
    print(res.get("example", {}).get("words"), res.get("example", {}).get("story_form"))


if __name__ == "__main__":
    main()
