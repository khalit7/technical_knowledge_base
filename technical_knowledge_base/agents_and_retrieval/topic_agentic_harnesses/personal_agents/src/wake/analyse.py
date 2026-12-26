"""Counts for the days. usage: python3 -B analyse.py <kept days.jsonl> <all days.jsonl, with the two that ran twice>   writes out/summary.json"""
import json, pathlib, statistics as st, sys
R = [json.loads(l) for l in open(sys.argv[1])]; o = {}
for w in ("nothing", "notes", "list", "code"):
    Q = [r for r in R if r["way"] == w]; c = dict.fromkeys("days wanted made_once_or_more first_order_right_count made_again not_wanted days_exact wakeups quiet_when_nothing_to_do nothing_to_do cut tokens_in tokens_out".split(), 0); worst = 0
    for r in Q:
        need, have, again, no = {}, {}, 0, 0
        for x in r["wakes"]:
            for k, v in x["shelf"].items():
                if v < 5: need.setdefault(k, 20 - v)
            c["asleep"] = c.get("asleep", 0) + bool(x.get("asleep")); idle = not any(v < 5 and k not in have for k, v in x["shelf"].items()); c["nothing_to_do"] += idle; c["quiet_when_nothing_to_do"] += idle and not x["orders"]; c["wakeups"] += 1; c["tokens_in"] += x["in"]; c["tokens_out"] += x["out"]; c["cut"] += bool(x.get("cut"))
            for q in x["orders"]:
                k = q["code"]
                if k in have: again += 1
                elif x["shelf"][k] < 5: have[k] = q["count"] == 20 - x["shelf"][k]
                else: no += 1
        c["days"] += 1; c["wanted"] += len(need); c["made_once_or_more"] += len(have); c["first_order_right_count"] += sum(have.values()); c["made_again"] += again; c["not_wanted"] += no; c["days_exact"] += len(have) == len(need) and not again and not no; worst = max(worst, again)
    c["most_made_again_in_a_day"] = worst; c["tokens_in_per_wakeup"] = round(c["tokens_in"] / max(1, c["wakeups"])); c["tokens_out_per_wakeup"] = round(c["tokens_out"] / max(1, c["wakeups"]), 1); o[w] = c
S = [[x["shelf"] for x in r["wakes"]] for r in R if r["way"] == "nothing" and r["seed"] == 1]
def due(L):      # a program that remembers what it has reported: how many wake-ups have a product that is newly below 5?
    seen, n = set(), 0
    for l in L: new = {k for k, v in l.items() if v < 5} - seen; seen |= new; n += bool(new)
    return n
o["plain code"] = {"wake-ups a day": 48, "with a new product below 5": [due(L) for L in S], "with a shelf that changed since the last look": [1 + sum(a != b for a, b in zip(L, L[1:])) for L in S]}
orders = lambda r: sum(len(x["orders"]) for x in r["wakes"])
o["by run"] = {w: {f"{r['day']}.{r['seed']}": orders(r) for r in R if r["way"] == w} for w in ("nothing", "notes", "list", "code")}
o["no memory, rule followed"] = {r["day"]: sum(v < 5 for x in r["wakes"] for v in x["shelf"].values()) for r in R if r["way"] == "nothing" and r["seed"] == 1}
o["dropped second runs"] = {r["way"]: orders(r) for r in map(json.loads, open(sys.argv[2])) if r not in R}
def copied(w):       # needed orders with a wrong amount: how many repeat the amount of an earlier order?
    n = same = 0
    for r in R:
        if r["way"] != w: continue
        have, before = set(), {}
        for x in r["wakes"]:
            for q in x["orders"]:
                k, v = q["code"], x["shelf"][q["code"]]
                if v < 5 and k not in have: have.add(k); n += q["count"] != 20 - v; same += q["count"] != 20 - v and q["count"] in before.get(k, [])
                before.setdefault(k, []).append(q["count"])
    return [n, same]
o["wrong amounts, and those that repeat an earlier order's"] = {w: copied(w) for w in ("nothing", "notes", "list")}
(pathlib.Path(__file__).parent / "out/summary.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o, indent=1))
# the days shown on the page: the first test day (2 March), run 1
show = {r["way"]: {"day": r["day"], "seed": r["seed"], "wakes": [{**{k: x[k] for k in ("at", "shelf", "orders")}, "said": (x["replies"] or ["(the program did not wake the model)"])[0], **({"notes": x["notes"]} if "notes" in x else {})} for x in r["wakes"]]} for r in R if r["day"] == R[0]["day"] and r["seed"] == 1}
(pathlib.Path(__file__).parent / "out/days.json").write_text(json.dumps(show, ensure_ascii=False))
