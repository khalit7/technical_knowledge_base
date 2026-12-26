"""Counts for the form. usage (python of the model environment, for its tokenizer): python -B analyse.py <screen.jsonl> <form.json>   writes out/summary.json"""
import collections, json, pathlib, random, statistics as st, sys
from tasks import TEST
S = pathlib.Path(__file__).parent; R = [json.loads(l) for l in open(sys.argv[1])]; D = json.loads(open(sys.argv[2]).read()); o = {}; W = ["picture", "large", "tree", "bare"]
def far(s, t): return sum(abs(a - b) for a, b in zip(s["n"], t["n"])) + (s["day"] != t["day"])
T = {t["id"]: t for t in TEST}
def slips(r):     # the clicks that did not help, played again on an empty form: did they change it?
    n, day, out = [0] * 10, None, []
    for x in r["turns"]:
        h, before = x["hit"] or "", (list(n), day)
        if h == "clear": n, day = [0] * 10, None
        elif h[:1] == "d" and h[1:].isdigit(): day = int(h[1:])
        elif h[:1] in ("+", "-") and h[1:].isdigit(): n[int(h[1:])] = max(0, n[int(h[1:])] + (1 if h[0] == "+" else -1))
        if not x["right"]: out.append("placed" if h == "place" else "changed" if (n, day) != before else "no change")
    return out
for w in W:
    Q = [r for r in R if r["way"] == w]; C = [x for r in Q for x in r["turns"]]; p = sum(x["right"] for x in C) / len(C); by = {}
    for n in (3, 5, 8, 11, 14): q = [r for r in Q if r["clicks"] == n]; c = [x for r in q for x in r["turns"]]; by[n] = {"tries": len(q), "solved": sum(r["solved"] for r in q), "right clicks": sum(x["right"] for x in c), "clicks": len(c), "p to the n": round(p ** n, 4), "own p to the n": round((sum(x["right"] for x in c) / len(c)) ** n, 4)}
    slip = [r for r in Q if any(not x["right"] for x in r["turns"])]; first = collections.Counter("nothing hit" if not x["hit"] else x["hit"] if x["hit"] in ("place", "clear") else x["hit"][0] for r in slip for x in [next(x for x in r["turns"] if not x["right"])])
    o[w] = {"tries": len(Q), "solved": sum(r["solved"] for r in Q), "clicks": len(C), "right clicks": sum(x["right"] for x in C), "p": round(p, 4), "expected solved by the formula": round(sum(by[n]["tries"] * p ** n for n in by), 1), "by length": by, "ends": dict(collections.Counter(r["end"] for r in Q)),
            "tries with a wrong click": len(slip), "tries without": len(Q) - len(slip), "same wrong click 3 times or more": sum(collections.Counter(x["hit"] or x["said"] for x in r["turns"] if not x["right"]).most_common(1)[0][1] > 2 for r in slip), "of these solved": sum(r["solved"] for r in slip), "tries with a slip before the last click, placed": sum(r["end"] == "placed" for r in slip), "first wrong click": dict(first.most_common()), "nothing hit": sum(not x["hit"] for x in C),
            "placed wrong: how far": dict(sorted(collections.Counter(far(r["final"], T[r["task"]]) for r in Q if r["end"] == "placed" and not r["solved"]).items())),
            "tokens read, first question": round(st.mean(r["turns"][0]["in"] for r in Q)), "tokens read, all": sum(x["in"] for x in C), "tokens written, all": sum(x["out"] for x in C), "seconds per click, median": st.median(x["s"] for x in C), "tokens read per solved order": round(sum(x["in"] for x in C) / max(1, sum(r["solved"] for r in Q))), "clicks repaired: tries with a harmful click, solved": sum(r["solved"] for r in Q if any(x["hit"] and not x["right"] for x in r["turns"])), "tries with a harmful click": sum(any(x["hit"] and not x["right"] for x in r["turns"]) for r in Q), "slips": dict(collections.Counter(k for r in Q for k in slips(r))), "solved after a click that made the form wrong": sum(r["solved"] and "changed" in slips(r) for r in Q), "p, clicks that did no harm": round(1 - sum(k != "no change" for r in Q for k in slips(r)) / len(C), 4), "failed: placed with too few boxes": sum(r["end"] == "placed" and sum(r["final"]["n"]) < sum(T[r["task"]]["n"]) for r in Q), "useless clicks on a minus": sum(not x["right"] and (x["hit"] or "")[:1] == "-" for x in C), "first click hits what it needs": sum(r["turns"][0]["right"] for r in Q),
            "per task": {t: sum(r["solved"] for r in Q if r["task"] == t) for t in T}}
rnd = random.Random(1); ids = list(T); n = 5
def rng(a, b): d = [100 * (o[b]["per task"][t] - o[a]["per task"][t]) / n for t in ids]; m = sorted(sum(rnd.choices(d, k=len(d))) / len(d) for _ in range(10000)); return {"points": round(sum(d) / len(d), 1), "range": [round(m[250], 1), round(m[9749], 1)]}
PAIRS = [("large", "tree"), ("large", "picture"), ("tree", "picture"), ("tree", "bare")]
for a, b in PAIRS: o[f"{a} minus {b}"] = rng(b, a)
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True); N = lambda L: len(tok("\n".join(L))["input_ids"])
o["tokens of one look"] = {"picture 1280 x 800, Qwen3.5 (one per 32 x 32 pixels)": 40 * 25, "picture 2560 x 1600, Qwen3.5": 80 * 50, "picture 1280 x 800, Claude (one per 28 x 28 pixels)": -(-1280 // 28) * -(-800 // 28), "tree of the form": N(D["tree"]), "tree of the form, buttons without names": N(D["tree_bare"]), "parts of the form": len(D["tree"]),
    "pages of our own, whole": {k: {"parts": len(v["tree"]), "tokens": N(v["tree"]), "height px": v["height"]} for k, v in D["long"].items()}}
(S / "out/summary.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o, indent=1))
