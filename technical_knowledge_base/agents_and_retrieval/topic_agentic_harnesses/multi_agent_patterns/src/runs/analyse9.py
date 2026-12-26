"""Counts for lesson 9 from the kept records (no model). usage: python3 -B analyse9.py    Writes out.json. A range draws whole items (copies, features, tasks) with all their tries, 10,000 times (world/analyse.py: interval)."""
import collections, json, os, pathlib, statistics as st, sys
import faults, count_faults
COPY = {c['name']: c for c in faults.copies()}; SPOTS = {(f['file'], f['function']) for f in faults.FAULT.values()}      # the 23 functions in which some copy has a fault: in each copy 6 are faulty and 17 sound
from analyse import interval
R = pathlib.Path(os.environ.get("L9_RECORDS", pathlib.Path.home() / "kb_data/agents/l9/records")); HERE = pathlib.Path(__file__).resolve().parent
CHECK2 = json.loads((HERE / "check2.json").read_text())      # the writing part, judged again on 26 December 2026 with the corrected check (recheck.py); the records keep the first verdicts
SEEDS = {"read": (range(36, 39), range(41, 44)), "write": (range(36, 41), range(41, 46)), "review": (range(36, 38), range(41, 43)), "tasks": (range(36, 41), range(41, 46))}; ITEMS = {"read": 12, "write": 8, "review": 165, "tasks": 46}
def load(part, setup, batch):
    rows = [json.loads(p.read_text()) for p in sorted((R / part / setup).glob("*.json"))] if (R / part / setup).exists() else []; rows = [r for r in rows if r["seed"] in SEEDS[part][batch]]
    return rows if len(rows) == ITEMS[part] * len(SEEDS[part][batch]) else None
def by(rows, f, key=lambda r: r["item"]): d = collections.defaultdict(list); [d[key(r)].append(f(r)) for r in rows]; return {k: st.mean(v) for k, v in d.items()}
def diff(a, b, f, key=lambda r: r["item"], scale=100): x, y = by(a, f, key), by(b, f, key); d = [x[k] - y[k] for k in x]; return dict(points=round(scale * st.mean(d), 3), range=[round(scale * v, 3) for v in interval(d)])
def cost(rows): return {"tokens in, mean": round(st.mean(r["tokens_in"] for r in rows)), "tokens out, mean": round(st.mean(r["tokens_out"] for r in rows)), "tokens in, sum": sum(r["tokens_in"] for r in rows), "cached share": round(sum(x["cached"] for r in rows for a in r["agents"] for x in a["replies"]) / sum(r["tokens_in"] for r in rows), 3), "seconds, median": st.median(r["seconds"] for r in rows), "largest window of the first agent, median": st.median(r["agents"][0]["largest"] for r in rows), "agents, mean": round(st.mean(len(r["agents"]) for r in rows), 2), "why": dict(collections.Counter(str(r["why"]) for r in rows).most_common(6))}
out = {}
for b in (0, 1):
    o = out[f"batch {b + 1}"] = {}
    X = {s: load("read", s, b) for s in ("one", "lead", "again", "split", "vague", "turns")}; X = {k: v for k, v in X.items() if v}; share = lambda r: len(r["found"]) / 6; gap = lambda r: len(r["found"]) / 6 - len(r["sound"]) / (len(SPOTS) - 6)      # gap: how much more often a function is named when it is faulty than when it is sound
    for k, v in X.items():
        for r in v:      # counted again, one way for all set-ups (count_faults.py); the strict count that run9.py made is kept beside it
            r["strict"] = len(r["found"]); s0 = count_faults.score(r, COPY[r["item"]]); r["found"], r["other"] = s0["found"], s0["other"]; bad = {(faults.FAULT[n]["file"], faults.FAULT[n]["function"]) for n in COPY[r["item"]]["faults"]}; r["sound"] = {" ".join(w) for w in count_faults.answer(r) if w in SPOTS - bad}
    if X:
        q = o["read"] = {k: dict(found=sum(len(r["found"]) for r in v), of=6 * len(v), other=sum(len(r["other"]) for r in v), found_strict=sum(r["strict"] for r in v), sound_named=sum(len(r["sound"]) for r in v), sound_of=(len(SPOTS) - 6) * len(v), **cost(v)) for k, v in X.items()}
        for k in X:
            if k != "one" and "one" in X: q[k + " minus one"] = diff(X[k], X["one"], share); q[f"gap, {k} minus one"] = diff(X[k], X["one"], gap)
        for a, c in (("lead", "again"), ("split", "again"), ("split", "lead"), ("split", "vague"), ("split", "turns"), ("turns", "one")):
            if a in X and c in X: q[f"{a} minus {c}"] = diff(X[a], X[c], share); q[f"gap, {a} minus {c}"] = diff(X[a], X[c], gap)
        if "one" in X:      # computed, not run: the three tries of "one" at each copy taken together as one list (its tokens: the sum of the three)
            one = collections.defaultdict(list); [one[r["item"]].append(r) for r in X["one"]]; J = list(one.values())
            q["one, three tries joined"] = dict(found=sum(len(set().union(*(r["found"] for r in v))) for v in J), of=6 * len(J), sound_named=sum(len(set().union(*(r["sound"] for r in v))) for v in J), sound_of=(len(SPOTS) - 6) * len(J), **{"tokens in, mean": round(st.mean(sum(r["tokens_in"] for r in v) for v in J)), "tokens out, mean": round(st.mean(sum(r["tokens_out"] for r in v) for v in J))})
    X = {s: load("write", s, b) for s in ("one", "two", "agreed", "fixed")}; X = {k: v for k, v in X.items() if v}; [r.update({x: CHECK2[f"{k}/{r['item']}_{r['seed']}"][x] for x in ("half1", "half2", "both")}) for k, v in X.items() for r in v]; fits = lambda r: r["both"] == "fits"
    if X:
        q = o["write"] = {k: dict(fits=sum(map(fits, v)), of=len(v), wrong_text=sum(r["both"] == "wrong text" for r in v), error=sum(r["both"] == "error" for r in v), both_halves_right=sum(r["half1"] and r["half2"] for r in v), both_halves_right_and_fit=sum(r["half1"] and r["half2"] and fits(r) for r in v), half1=sum(r["half1"] for r in v), half2=sum(r["half2"] for r in v), per_feature={i: sum(fits(r) for r in v if r["item"] == i) for i in sorted({r["item"] for r in v})}, **cost(v)) for k, v in X.items()}
        for a, c in (("agreed", "two"), ("one", "two"), ("agreed", "one"), ("fixed", "one"), ("agreed", "fixed")):
            if a in X and c in X: q[f"{a} minus {c}"] = diff(X[a], X[c], fits)
    X = {s: load("review", s, b) for s in ("clean", "whole")}; X = {k: v for k, v in X.items() if v}; task = lambda r: r["item"].rsplit("-", 1)[0]
    if X:
        q = o["review"] = {}
        for k, v in X.items():
            w, g = [r for r in v if not r["was"]], [r for r in v if r["was"]]; q[k] = dict(wrong=len(w), wrong_flagged=sum(r["verdict"] == "WRONG" for r in w), right=len(g), right_flagged=sum(r["verdict"] == "WRONG" for r in g), no_verdict=sum(r["verdict"] == "none" for r in v), solved_before=len(g), solved_after=sum(r["now"] for r in v), repaired=sum(r["now"] and not r["was"] for r in v), broken=sum(r["was"] and not r["now"] for r in v), of=len(v), tokens_review=round(st.mean(r["agents"][0]["tokens_in"] for r in v)), calls_review=st.mean(r["agents"][0]["calls"] for r in v), **cost(v))
        if len(X) == 2:
            W = {k: [r for r in v if not r["was"]] for k, v in X.items()}; G = {k: [r for r in v if r["was"]] for k, v in X.items()}; fl = lambda r: r["verdict"] == "WRONG"
            q["wrong flagged, clean minus whole"] = diff(W["clean"], W["whole"], fl, task); q["right flagged, clean minus whole"] = diff(G["clean"], G["whole"], fl, task); q["solved after, clean minus whole"] = diff(X["clean"], X["whole"], lambda r: r["now"], task)
    X = {s: load("tasks", s, b) for s in ("plain", "helper")}; X = {k: v for k, v in X.items() if v}
    if X:
        q = o["tasks"] = {k: dict(solved=sum(r["passed"] for r in v), of=len(v), helpers=sum(len(r["agents"]) - 1 for r in v), tries_with_a_helper=sum(len(r["agents"]) > 1 for r in v), helper_tokens=sum(a["tokens_in"] for r in v for a in r["agents"][1:]), **cost(v)) for k, v in X.items()}
        if len(X) == 2: q["helper minus plain"] = diff(X["helper"], X["plain"], lambda r: r["passed"])
o = out["both batches"] = {}; X = {s: load("write", s, 0) + load("write", s, 1) for s in ("one", "two", "agreed")}; [r.update({x: CHECK2[f"{k}/{r['item']}_{r['seed']}"][x] for x in ("half1", "half2", "both")}) for k, v in X.items() for r in v]; pair = lambda r: r["half1"] and r["half2"]      # looked at after the counts, not planned
o["write"] = {f"{n}, {a} minus {c}": diff(X[a], X[c], f) for n, f in (("fits", lambda r: r["both"] == "fits"), ("both halves right", pair)) for a, c in (("agreed", "two"), ("agreed", "one"), ("one", "two"))}
XS = {s: load("read", s, 0) + load("read", s, 1) for s in ("one", "split")}; named = lambda r: count_faults.score(r, COPY[r["item"]])["found"]; J = collections.defaultdict(set); [J[r["item"], r["seed"] > 40].update(named(r)) for r in XS["one"]]
S1 = by(XS["split"], lambda r: len(named(r)) / 6); d = [S1[k] - st.mean(len(J[k, b]) / 6 for b in (False, True)) for k in S1]; o["read"] = {"split minus three tries joined": dict(points=round(100 * st.mean(d), 3), range=[round(100 * v, 3) for v in interval(d)])}
(HERE / "out.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
