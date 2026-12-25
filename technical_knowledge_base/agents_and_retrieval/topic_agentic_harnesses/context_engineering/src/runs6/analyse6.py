"""Lesson 6: every number of the lesson, from the records. usage: python3 -B analyse6.py    Writes facts6.json. No model.
Reads the world's records of the plain loop (loop_small) and this lesson's own (cap500, cap2000, pad, replay.jsonl, whole.json; made by run6.py and replay.py). Ranges: the world's analyse.py (tasks drawn with replacement, each with its five tries)."""
import collections, json, math, pathlib, random, re, statistics as st, sys
HERE = pathlib.Path(__file__).resolve().parent; W = HERE.parents[2] / "src/world"; sys.path.insert(0, str(W)); import analyse
REC = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; MINE = pathlib.Path.home() / "kb_data/agents/l6"; WIN = 32768
def events(folder, r): return [json.loads(x) for x in open(folder / f"{r['task']}_{r['run']}.jsonl")]
def opened(ev):
    """one entry for each reply: front (standing text, tools, task), own (what the model wrote before), res (results), out, cached; and the size of each result in tokens"""
    m = [e for e in ev if e["kind"] == "model"]; own = res = 0; out = []; grew = []
    for i, a in enumerate(m):
        if i: p = m[i - 1]; own += p["tokens_out"]; g = a["tokens_in"] - p["tokens_in"] - p["tokens_out"]; res += g; grew.append(g)
        assert m[0]["tokens_in"] + own + res == a["tokens_in"]
        out.append(dict(front=m[0]["tokens_in"], own=own, res=res, out=a["tokens_out"], cached=a["tokens_cached"], read=a["tokens_in"]))
    return out, grew
def rng(values): return analyse.interval(values)
rows = analyse.load("loop_small"); F = {}; tot = collections.Counter(); by = collections.defaultdict(list); full = []; keep = {}; rule = [0, 0]; xs = []; quarter = collections.Counter()
for r in rows:
    ev = events(REC, r); o, grew = opened(ev); s = sum(a["read"] for a in o); by[len(o)].append(s)
    for k in ("front", "own", "res", "read", "out", "cached"): tot[k] += sum(a[k] for a in o)
    for p, a in zip(o, o[1:]): rule[1] += 1; rule[0] += a["cached"] == (p["read"] + p["out"]) // 576 * 576
    if len(o) >= 3: xs.append((math.log(len(o)), math.log(s)))
    if r["why"] == "window full" or any(a["read"] + a["out"] >= WIN for a in o):
        cut = r["why"] != "window full"; last = o[-1]; results = [e for e in ev if e["kind"] == "tool"]
        full.append(dict(task=r["task"], run=r["run"], why=r["why"], passed=r["passed"], replies=len(o), parts=dict(front=last["front"], own=last["own"], res=last["res"]), last_read=last["read"], last_out=last["out"], results_20000=sum(len(e["result"]) >= 20000 for e in results), biggest_reply=max(a["out"] for a in o), journal_reads=sum("journal.log" in json.dumps(e) for e in ev if e["kind"] == "model")))
    if (r["task"], r["run"]) in (("hour-totals", 1), ("five-cents", 1), ("written-twice", 1), ("written-twice", 4)): keep[f"{r['task']}_{r['run']}"] = dict(replies=o, grew=grew, passed=r["passed"], seconds=r["seconds"])
mx, my = st.mean(x for x, _ in xs), st.mean(y for _, y in xs); slope = sum((x - mx) * (y - my) for x, y in xs) / sum((x - mx) ** 2 for x, _ in xs)
F["records"] = dict(tries=len(rows), replies=sum(len(events(REC, r)) and r["replies"] for r in rows), total=dict(tot), rule=rule, slope=round(slope, 3), full=full,
    by_replies=[dict(lo=a, hi=b, tries=len(v), median=st.median(v)) for a, b in ((1, 5), (6, 10), (11, 15), (16, 20), (21, 25), (26, 31)) for v in [[s for n, l in by.items() if a <= n <= b for s in l]]])
F["kept"] = keep
def setup(name, rs):
    a = analyse.rates(rs); why = collections.Counter(r["why"] for r in rs); return dict(passed=sum(r["passed"] for r in rs), of=len(rs), share=round(st.mean(a.values()), 4), range=rng(list(a.values())), why=dict(why), tokens_in=sum(r["tokens_in"] for r in rs), cached=sum(r["tokens_cached"] for r in rs), tokens_out=sum(r["tokens_out"] for r in rs), calls=sum(r["calls"] for r in rs), median_calls=st.median(r["calls"] for r in rs), median_in=st.median(r["tokens_in"] for r in rs), median_out=st.median(r["tokens_out"] for r in rs), median_seconds=st.median(r["seconds"] for r in rs), full=sum(r["why"] == "window full" or r["largest"] >= WIN for r in rs) if name != "pad" else None, solved_tasks=[t for t, v in a.items() if v > 0])
S = {"20000": rows}
for n in ("cap2000", "cap500", "note2000", "pad"):
    p = MINE / "records" / n / "results.jsonl"
    if p.exists():
        rs = [json.loads(x) for x in open(p)]
        if {(r["task"], r["run"]) for r in rs} != {(t, i) for t in analyse.TASKS for i in range(1, 6)}: print("NOT COMPLETE", n, len(rs)); continue
        S[n] = rs
def after_a_cut(folder, rs):
    """what the model asks for right after a result that was cut: exactly the same again (the same tool with the same file or command), or something else"""
    c = collections.Counter(); arg = lambda t: (lambda m: m and (m[1], m[2]))(re.search(r"<function=(\w+)>.*?<parameter=(?:path|command)>\n(.*?)\n</parameter>", t, re.S))
    for r in rs:
        last = waiting = None
        for e in events(folder, r):
            if e["kind"] == "model":
                a = arg(e["text"])
                if waiting and a: c["then a call"] += 1; c["the same again"] += a == waiting
                waiting = None; last = a
            elif e["kind"] == "tool":
                c["results"] += 1
                if "\n[cut here: " in e["result"][-300:]: c["cut"] += 1; waiting = last
    return dict(c)
F["after_a_cut"] = {n: after_a_cut(REC if n == "20000" else MINE / "records" / n, rs) for n, rs in S.items()}
if "note2000" in S and "cap2000" in S:
    a, b = analyse.rates(S["note2000"]), analyse.rates(S["cap2000"]); d = [a[t] - b[t] for t in a]; F["note_against_none"] = dict(difference=round(st.mean(d), 4), range=rng(d))
F["setups"] = {n: setup(n, rs) for n, rs in S.items()}; F["compared"] = {}
base = analyse.rates(rows)
for n, rs in S.items():
    if n == "20000": continue
    a = analyse.rates(rs); d = [a[t] - base[t] for t in base]; F["compared"][n] = dict(tries=sum(r["passed"] for r in rs) - sum(r["passed"] for r in rows), difference=round(st.mean(d), 4), range=rng(d))
    # the ratio of all tokens read, tasks drawn
    f = lambda R: {t: sum(r["tokens_in"] for r in R if r["task"] == t) for t in base}; x, y = f(rs), f(rows); T = list(base); rr = random.Random(0); q = sorted((lambda c: sum(x[t] for t in c) / sum(y[t] for t in c))(rr.choices(T, k=len(T))) for _ in range(10000))
    F["compared"][n].update(read_ratio=round(sum(x.values()) / sum(y.values()), 4), read_ratio_range=[round(q[250], 4), round(q[9750], 4)], per_task={t: [round(5 * base[t]), round(5 * a[t])] for t in base})
if (MINE / "replay.jsonl").exists():
    R = [json.loads(x) for x in open(MINE / "replay.jsonl")]; V = {}
    for v in ("fixed", "front", "end"):
        z = [r for r in R if r["version"] == v]; a = [q for r in z for q in r["replies"]]; V[v] = dict(tries=len(z), replies=len(a), read=sum(q["in"] for q in a), cached=sum(q["cached"] for q in a), seconds=round(sum(q["seconds"] for q in a), 2), median_reply_ms=round(1000 * st.median(q["seconds"] for q in a), 1), median_try=round(st.median(sum(q["seconds"] for q in r["replies"]) for r in z), 3))
        k = [r for r in z if r["task"] == "hour-totals_1"]; V[v]["hour"] = [[q["in"], q["cached"], round(q["seconds"] * 1000)] for q in k[0]["replies"]] if k else None
        big = [q["seconds"] for q in a if q["in"] >= 16000]; V[v]["big"] = [len(big), round(1000 * st.median(big), 1)]
    F["replay"] = V
    w = json.loads((MINE / "whole.json").read_text()); F["whole"] = {k: dict(seconds=[round(sum(q["seconds"] for q in r), 2) for r in v], read=sum(q["in"] for q in v[0]), cached=sum(q["cached"] for q in v[0]), out=sum(q["out"] for q in v[0])) for k, v in w.items()}
(HERE / "facts6.json").write_text(json.dumps(F, indent=1) + "\n"); print(json.dumps({k: v for k, v in F.items() if k != "kept"}, indent=None)[:6500])
