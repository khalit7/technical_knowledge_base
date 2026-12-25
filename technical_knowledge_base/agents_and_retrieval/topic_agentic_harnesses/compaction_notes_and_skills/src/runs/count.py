"""Lesson 7: the counts of the two runs, from the records. usage: python3 -B count.py [prefix of the labels: t (test) or p (practice)]    Writes out_test.json or out_practice.json.
A row of the main table is about all tries: those that never reach the branching point are the same in drop, compact, fresh and in "nothing done"; notes has its own."""
import collections, json, pathlib, random, statistics as st, sys
HERE = pathlib.Path(__file__).resolve().parent; W = HERE.parents[2] / "src/world"; sys.path.insert(0, str(W)); import analyse, finch
R = pathlib.Path.home() / "kb_data/agents/l7/records"; pre = sys.argv[1] if len(sys.argv) > 1 else "t"; SET = {"t": "test", "p": "practice"}[pre]
TASKS = [t["name"] for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == SET]
load = lambda l: {(r["task"], r["run"]): r for r in map(json.loads, (R / l / "results.jsonl").read_text().splitlines())}
events = lambda l, k: [json.loads(x) for x in (R / l / f"{k[0]}_{k[1]}.jsonl").read_text().splitlines()]
base = load(f"{pre}_base"); keys = sorted(base); N = len(keys); runs = N // len(TASKS); assert N == runs * len(TASKS), N
def branch(l): f = load(l); return {k: {**f[k], "branched": True} if k in f else {**base[k], "cuts": 0, "branched": False} for k in keys}
ways = {"nothing": {k: base[k]["small"] and {**base[k]["small"], "cuts": 0, "branched": True} or {**base[k], "cuts": 0, "branched": False} for k in keys}, "large": base, "drop": branch(f"{pre}_drop"), "compact": branch(f"{pre}_compact"), "fresh": branch(f"{pre}_fresh"), "early": branch(f"{pre}_early"), "notes": load(f"{pre}_notes")}
assert all(set(w) == set(keys) for w in ways.values())
half = lambda x: int(x + .5)
def share(w): return [st.mean(w[t, r]["passed"] for r in range(1, runs + 1)) for t in TASKS]
def diff(a, b): d = [x - y for x, y in zip(share(ways[a]), share(ways[b]))]; return dict(tries=sum(r["passed"] for r in ways[a].values()) - sum(r["passed"] for r in ways[b].values()), points=round(100 * st.mean(d), 2), range=[round(100 * x, 2) for x in analyse.interval(d)])
at6 = [k for k in keys if (pathlib.Path.home() / f"kb_data/agents/l7/states/{pre}_base/{k[0]}_{k[1]}_6000").exists()]; at4 = [k for k in keys if (pathlib.Path.home() / f"kb_data/agents/l7/states/{pre}_base/{k[0]}_{k[1]}_4000").exists()]
def again(l, ks):
    """Files read with read_file before the first cut and once more after it."""
    n = c = 0
    for k in ks:
        seen, cut, hit = set(), False, 0
        for e in events(l, k):
            if e["kind"] == "room": cut = True
            if e["kind"] == "tool" and e["name"] == "read_file":
                p = e["args"].get("path", "").lstrip("./")
                if cut and p in seen: hit += 1; seen.discard(p)
                if not cut: seen.add(p)
        n += hit > 0; c += hit
    return dict(tries=n, files=c, of=len(ks))
def table(w, ks):
    q = [w[k] for k in ks]; med = lambda f: st.median(r[f] for r in q); tot = lambda f: sum(r[f] for r in q)
    return dict(tries=len(q), passed=sum(r["passed"] for r in q), why=dict(collections.Counter(r["why"] for r in q)), solved_by_end={y: sum(r["passed"] for r in q if r["why"] == y) for y in {r["why"] for r in q}}, tokens_in=med("tokens_in"), tokens_cached_share=round(tot("tokens_cached") / tot("tokens_in"), 4), tokens_in_all=tot("tokens_in"), tokens_new_all=tot("tokens_in") - tot("tokens_cached"), tokens_out=med("tokens_out"), tokens_out_all=tot("tokens_out"), calls=med("calls"), seconds=med("seconds"), cuts=dict(collections.Counter(r["cuts"] for r in q)) if "cuts" in q[0] else {})
out = dict(set=SET, tries=N, reached_8000=len([k for k in keys if base[k]["small"]]), above_6000=len(at6), above_4000=len(at4), below_6000_passed=sum(base[k]["passed"] for k in keys if k not in set(at6)),
    all={n: table(w, keys) for n, w in ways.items()}, branched={n: table(ways[n], at6) for n in ("nothing", "large", "drop", "compact", "fresh")}, branched_early={n: table(ways[n], at4) for n in ("nothing", "large", "compact", "early")},
    compared={f"{a} minus {b}": diff(a, b) for a, b in [(x, "nothing") for x in ("drop", "compact", "notes", "fresh", "early", "large")] + [("early", "compact")] + [(x, "large") for x in ("drop", "compact", "notes", "fresh")] + [("fresh", "compact"), ("drop", "compact")]},
    again={n: again(f"{pre}_{n}", [k for k in keys if ways[n][k]["cuts"]]) for n in ("drop", "compact", "fresh", "early", "notes")})
S = [(k, e) for k in keys if ways["compact"][k]["cuts"] for e in events(f"{pre}_compact", k) if e["kind"] == "room"]; E = [(k, e) for k in keys if ways["early"][k]["cuts"] for e in events(f"{pre}_early", k) if e["kind"] == "room"]
out["summaries"] = {n: dict(written=len(x), bad=sum(e["bad"] for _, e in x), first_before=st.median([e["before"] for k, e in x]), after=st.median([e["after"] for k, e in x])) for n, x in (("compact", S), ("early", E)) if x}
nt = [e for k in keys for e in events(f"{pre}_notes", k)]; out["notes"] = dict(tries_with_a_note=sum(any(e["kind"] == "tool" and e["name"] == "note" for e in events(f"{pre}_notes", k)) for k in keys), notes=sum(e["kind"] == "tool" and e["name"] == "note" for e in nt), tries_cut=sum(ways["notes"][k]["cuts"] > 0 for k in keys), empty_at_first_cut=sum(next((not e["notes"].strip() for e in events(f"{pre}_notes", k) if e["kind"] == "room"), False) for k in keys))
if (R / f"{pre}_rules/results.jsonl").exists():
    r = load(f"{pre}_rules"); w = {(x["task"], x["run"]): x for x in map(json.loads, (pathlib.Path.home() / f"kb_data/agents/world/records/{'loop_small' if pre == 't' else 'prac_small'}/results.jsonl").read_text().splitlines())}; common = [k for k in r if k in w]
    REC = {"rules": R / f"{pre}_rules", "named": pathlib.Path.home() / f"kb_data/agents/world/records/{'loop_small' if pre == 't' else 'prac_small'}"}
    opened = lambda f: sum(any(e["kind"] == "tool" and "RULES.md" in json.dumps(e["args"]) for e in map(json.loads, (REC[f] / f"{k[0]}_{k[1]}.jsonl").read_text().splitlines())) for k in common)
    d = [st.mean(r[t, i]["passed"] - w[t, i]["passed"] for i in range(1, 6) if (t, i) in r) for t in TASKS]
    md = lambda x, f: st.median(x[k][f] for k in common)
    out["rules"] = dict(tries=len(common), inside=sum(r[k]["passed"] for k in common), named=sum(w[k]["passed"] for k in common), points=round(100 * st.mean(d), 2), range=[round(100 * x, 2) for x in analyse.interval(d)], opened_inside=opened("rules"), opened_named=opened("named"), tokens_in=[md(r, "tokens_in"), md(w, "tokens_in")], calls=[md(r, "calls"), md(w, "calls")], tokens_in_all=[sum(x[k]["tokens_in"] for k in common) for x in (r, w)], seconds=[md(r, "seconds"), md(w, "seconds")])
json.dump(out, open(HERE / f"out_{SET}.json", "w"), indent=1); print(json.dumps(out, indent=1)[:9000])
