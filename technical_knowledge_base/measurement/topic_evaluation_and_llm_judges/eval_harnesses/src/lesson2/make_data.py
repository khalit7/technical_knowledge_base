"""make_data.py: writes parts/40_js_l2_data.js (window.EH2) from out/lesson2.json and out/tokens.json.
  python3 make_data.py   (after analyse.py; seconds)"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
O = os.path.join(HERE, "out")
L2 = json.load(open(os.path.join(O, "lesson2.json")))
TK = json.load(open(os.path.join(O, "tokens.json")))
RU = json.load(open(os.path.join(O, "rules.json")))
W = re.compile(r"[a-z']+")

fm = L2["robin_formats"]["robin-dpo"]
rr = L2["robin_rules"]["robin-dpo"]
hero = {"formats": [{"label": "as trained", "score": fm["chat"]["score"]},
                    {"label": "no chat tokens", "score": fm["nochat"]["score"], "p": fm["nochat"]["vs_chat"]["p"]},
                    {"label": "words reversed", "score": fm["reversed"]["score"], "p": fm["reversed"]["vs_chat"]["p"]},
                    {"label": "words capitalised", "score": fm["caps"]["score"], "p": fm["caps"]["vs_chat"]["p"]}],
        "rules": [{"label": "exact word", "score": rr["exact"]},
                  {"label": "course's rule", "score": rr["world"], "p": rr["world_vs_exact"]["p"]},
                  {"label": "anywhere", "score": rr["substring"], "p": rr["substring_vs_world"]["p"], "vs": "course's rule"}]}


def forms_exact(w, text):
    return w in set(W.findall(text.lower()))


ex = []
for (p, k, cut) in [(1, 1, 175), (3, 2, 140)]:
    e = next(x for x in RU["disagree_examples_dpo"] if x["prompt"] == p and x["sample"] == k)
    ex.append({"request": p, "answer": k, "words": e["words"], "text": e["text"][:cut].rsplit(" ", 1)[0] + " ...",
               "verdict": {"exact": e["exact"], "world": e["world"], "substring": e["substring"]}, "per": e["per"]})

R2 = L2["robin_rules"]
def row(label, pr, col, bold=False, gap=None):
    q = pr["p"]
    r = {"label": label, "d": pr["diff"] * 100, "lo": pr["lo"] * 100, "hi": pr["hi"] * 100, "ds": q["diff"], "los": q["lo"], "his": q["hi"], "col": col, "bold": bold}
    if gap: r["gap"] = gap
    return r
close = {"rows": [row("GRPO stage, course's rule", R2["grpo_gain"]["world"], "var(--c1)", True),
                  row("GRPO stage, exact rule", R2["grpo_gain"]["exact"], "var(--c1)", gap=40),
                  row("Course's rule over exact, robin-dpo", R2["robin-dpo"]["world_vs_exact"], "var(--acc)", True)]}
from decimal import Decimal, ROUND_HALF_UP
for grp in hero.values():
    for r in grp:
        r["s"] = str(Decimal(str(r["score"])).quantize(Decimal("0.001"), ROUND_HALF_UP))
data = {"hero": hero, "tokens": TK["formats"], "rules_examples": ex, "close": close}
if "guest" in L2:
    import math
    GJ = json.load(open(os.path.join(O, "guest.json")))
    OLD = json.load(open(os.path.join(HERE, "../spread/data/repro_raw.json")))["rows"][:200]
    am = lambda v: max(range(len(v)), key=lambda i: v[i])
    B, I = GJ["Qwen/Qwen2.5-0.5B"]["rows"], GJ["Qwen/Qwen2.5-0.5B-Instruct"]["rows"]
    def ci(hits):
        p = sum(hits) / len(hits); se = math.sqrt(p * (1 - p) / len(hits))
        return {"acc": round(p, 4), "lo": round(p - 1.96 * se, 4), "hi": round(p + 1.96 * se, 4), "n": len(hits)}
    def read(rows, f):
        if f == "letter0": return [int(am(r["letter0"]) == r["g"]) for r in rows]
        if f == "cloze": return [int(am([x[0] for x in r["cloze0"]]) == r["g"]) for r in rows]
        if f == "norm": return [int(am([x[0] / (x[2] - 1) for x in r["cloze0"]]) == r["g"]) for r in rows]
        if f == "fmt:perm": return [int(am(r[f]) == 3 - r["g"]) for r in rows]
        return [int(am(r[f]) == r["g"]) for r in rows]
    GQ = json.load(open(os.path.join(O, "greedy.json")))      # December letters for the Instruct model (greedy.py)
    iold = [int(am(v) == g) for v, g in zip(GQ["letter0"], GQ["g"])] if "letter0" in GQ else [int(am(o["c2"]) == o["g"]) for o in OLD]
    def both(label, f):
        return {"label": label, "base": ci(read(B, f)), "instruct": ci(iold if f == "letter0" else read(I, f)) if (f == "letter0" or f in I[0] or f in ("cloze", "norm")) else None}
    mcf = [both("MCF (letter)", "letter0"), both("CF, acc", "cloze"), both("CF, acc_norm", "norm"), both("Options only", "noq")]
    fmts = [both("Original", "letter0"), both("(A) options", "fmt:paren"), both('"answer:"', "fmt:lower"), both('"Answer -"', "fmt:dash"),
            both("One line", "fmt:inline"), both("No subject line", "fmt:nohead"), both("Options reversed", "fmt:perm")]
    r = B[151]
    item = {"n": 151, "gold": r["g"], "letter_lp": r["letter0"], "cloze": r["cloze0"], "pick_letter": am(r["letter0"]),
            "pick_acc": am([x[0] for x in r["cloze0"]]), "pick_norm": am([x[0] / (x[2] - 1) for x in r["cloze0"]])}
    data["guest"] = {"item": item, "mcf": mcf, "fmts": fmts}
out = os.path.join(HERE, "../parts/40_js_l2_data.js")
open(out, "w").write("/* written by src/lesson2/make_data.py from src/lesson2/out/; do not edit by hand */\nwindow.EH2=" +
                     json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n")
print("wrote", out, os.path.getsize(out), "bytes")
