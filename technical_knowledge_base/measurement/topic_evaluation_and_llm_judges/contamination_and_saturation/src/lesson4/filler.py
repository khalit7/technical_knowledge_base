"""filler.py: which ending-test items hold a wrong option taken from another example's ending (robin_hard.py's
fallback), how the branches score on those items and on the rest, and the paired differences without them.
Run after robin_hard.py:  python3 filler.py   -> out/filler.json"""
import json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
H = json.load(open(os.path.join(HERE, "out", "robin_hard.json")))
M = ["l7-robin-contam", "l7-robin-both", "l7-robin-data"]
def paired(a, b):
    d = [x - y for x, y in zip(a, b)]; n = len(d); m = sum(d) / n
    se = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1) / n)
    return {"diff": round(m, 4), "lo": round(m - 1.96 * se, 4), "hi": round(m + 1.96 * se, 4), "n": n}
out = {}
for s in ("heldout", "probe"):
    its = H["items"][s]; ends = [it["options"][it["answer"]] for it in its]
    endset = set(ends)
    fil = [sum(1 for j, o in enumerate(it["options"]) if j != it["answer"] and o in endset) for it in its]
    has = [f > 0 for f in fil]
    r = {"filled_options": sum(fil), "items_with_filler": sum(has)}
    for m in M:
        e = H["models"][m][s]["ending_sum"]
        a = [x for x, h in zip(e, has) if h]; b = [x for x, h in zip(e, has) if not h]
        r[m] = {"acc_filler_items": round(sum(a) / len(a), 3), "acc_rest": round(sum(b) / len(b), 3)}
    keep = [not h for h in has]
    sub = {m: [x for x, k in zip(H["models"][m][s]["ending_sum"], keep) if k] for m in M}
    r["contam_minus_data_rest"] = paired(sub[M[0]], sub[M[2]])
    r["contam_minus_both_rest"] = paired(sub[M[0]], sub[M[1]])
    out[s] = r
json.dump(out, open(os.path.join(HERE, "out", "filler.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
