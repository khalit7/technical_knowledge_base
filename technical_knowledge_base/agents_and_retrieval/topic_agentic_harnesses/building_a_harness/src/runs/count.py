"""All counts of lesson 2. usage: python3 -B count.py <practice|test>    Reads records/, scores.json; writes out_<set>.json. No model."""
import collections, json, pathlib, random, statistics as st, sys
W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
import finch
HERE = pathlib.Path(__file__).resolve().parent; SET = sys.argv[1]; SC = json.loads((HERE / "scores.json").read_text())
TASKS = [t for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == SET]; NAMES = [t["name"] for t in TASKS]; SEEDS = range(11, 16); CUTS = (5, 10, 15, 20, 30, 45, 60)
def interval(v, n=10000):
    r = random.Random(0); k = len(v); s = sorted(sum(r.choices(v, k=k)) / k for _ in range(n)); return [round(100 * s[int(n * .025)], 1), round(100 * s[int(n * .975)], 1)]
def load(mode): return {(t, r): [json.loads(x) for x in open(HERE / "records" / mode / f"{t}_{r}.jsonl")] for t in NAMES for r in SEEDS}
def share(ok): return dict(solved=sum(ok.values()), of=len(ok), range=interval([st.mean(ok[t, r] for r in SEEDS) for t in NAMES]))
def diff(a, b): return dict(points=round(100 * (sum(a.values()) - sum(b.values())) / len(a), 1), range=interval([st.mean(a[t, r] - b[t, r] for r in SEEDS) for t in NAMES]))
class Try:
    """One record, with what is true after each call."""
    def __init__(s, key, ev):
        s.key, s.ev = key, ev; s.tools = [e for e in ev if e["kind"] == "tool"]; s.models = [e for e in ev if e["kind"] == "model"]; s.end = ev[-1]
        s.states = [ev[0]["state"]] + [e["state"] for e in s.tools]; s.ok = [SC[key[0]][h]["passed"] for h in s.states]; s.own = [SC[key[0]][h]["own"] for h in s.states]
        s.why = s.end["why"]; m = s.models[-1]; full = m["tokens_in"] + m["tokens_out"] >= 32768
        s.how = {"finished": "model", "declared": "declared", "too many calls": "calls", "window full": "window", "cut off": "window" if full else "reply length"}[s.why]
        s.n = s.end["calls"]; assert s.why == "declared" or s.n == len(s.tools), (key, s.n, len(s.tools))
        # calls made before each reply of the model
        s.before = []; c = 0
        for e in ev:
            if e["kind"] == "model": s.before.append(c)
            if e["kind"] == "tool": c += 1
        s.first = next((i for i, x in enumerate(s.ok) if x), None); seen = collections.Counter(); s.rep = []
        for i, e in enumerate(s.tools): k = (e["name"], json.dumps(e["args"], sort_keys=True), s.states[i]); seen[k] += 1; s.rep.append(seen[k])      # 1: new; 2: the first repeat
    def cut(s, most):
        """What a program with this limit would have given: (solved, how it ended, tokens read, tokens written, calls). It stops when a reply asks for call most + 1."""
        i = 0; tin = tout = 0
        for j, m in enumerate(s.models):
            tin += m["tokens_in"]; tout += m["tokens_out"]; after = s.before[j + 1] if j + 1 < len(s.models) else s.n
            asked = after + (s.why == "too many calls" and j + 1 == len(s.models))
            if asked > most: return s.ok[most], "calls", tin, tout, most
        return s.ok[s.n], s.how, tin, tout, s.n
def upto(s, stop):
    """Stopped when call number stop (from 1) is asked for: (solved, tokens read)."""
    j = max(k for k, b in enumerate(s.before) if b < stop); return s.ok[stop - 1], sum(m["tokens_in"] for m in s.models[:j + 1])
out = {}; T = {}
for mode in [m for m in ("long", "say1", "say2", "finish") if len(list((HERE / "records" / m).glob("*.jsonl"))) and all((HERE / "records" / m / f"{t}_{r}.jsonl").exists() for t in NAMES for r in SEEDS)]:
    T[mode] = {k: Try(k, e) for k, e in load(mode).items()}; X = T[mode].values(); ok = {k: x.ok[-1] for k, x in T[mode].items()}
    ends = collections.Counter((x.how, "solved" if x.ok[-1] else "not solved") for x in X)
    out[mode] = dict(**share(ok), ends={" ".join(k): v for k, v in sorted(ends.items())}, tokens_in_total=sum(m["tokens_in"] for x in X for m in x.models), tokens_in_median=st.median(sum(m["tokens_in"] for m in x.models) for x in X), calls_median=st.median(len(x.tools) for x in X), calls_total=sum(len(x.tools) for x in X),
        tries_with_a_repeat=sum(any(n > 1 for n in x.rep) for x in X), repeats=sum(n > 1 for x in X for n in x.rep), said=sum(bool(e.get("said")) for x in X for e in x.tools), asked=sum(e["kind"] == "asked" for x in X for e in x.ev), command_limit=sum("[stopped: the limit for time" in e["result"] for x in X for e in x.tools), tries_command_limit=sum(any("[stopped: the limit for time" in e["result"] for e in x.tools) for x in X))
L = T["long"]; X = list(L.values()); cuts = {}
for c in range(1, 61):
    r = {k: x.cut(c) for k, x in L.items()}; how = collections.Counter(("solved" if v[0] else "wrong") + " " + v[1] for v in r.values())
    cuts[c] = dict(solved=sum(v[0] for v in r.values()), by_model_solved=how["solved model"], by_model_wrong=how["wrong model"], cut_solved=how["solved calls"], cut_wrong=how["wrong calls"], other=sum(v for k, v in how.items() if k.split()[1] not in ("model", "calls")), other_solved=sum(v for k, v in how.items() if k in ("solved window", "solved reply length")), tokens_in=sum(v[2] for v in r.values()), calls=sum(v[4] for v in r.values()))
    if c in CUTS: ok = {k: v[0] for k, v in r.items()}; cuts[c].update(range=share(ok)["range"], less_than_60=diff({k: x.ok[-1] for k, x in L.items()}, ok), tokens_median=st.median(v[2] for v in r.values()))
for x in X: assert x.cut(60)[0] == x.ok[-1] and x.cut(60)[2] == sum(m["tokens_in"] for m in x.models), x.key
out["cuts"] = cuts; q = lambda v: [min(v), st.quantiles(v, n=4)[0], st.median(v), st.quantiles(v, n=4)[2], max(v)] if len(v) > 3 else v
out["calls of"] = {"solved": q([x.n for x in X if x.ok[-1]]), "not solved": q([x.n for x in X if not x.ok[-1]]), "ended by model, solved": q([x.n for x in X if x.ok[-1] and x.how == "model"]), "ended by model, not solved": q([x.n for x in X if not x.ok[-1] and x.how == "model"])}
once = [x for x in X if x.first is not None]; out["right at some moment"] = dict(tries=len(once), right_at_end=sum(x.ok[-1] for x in once), wrong_at_end=[[*x.key, x.first, x.n, x.how] for x in once if not x.ok[-1]], first=q([x.first for x in once if x.ok[-1]]), calls_after=q([x.n - x.first for x in once if x.ok[-1]]), calls_after_total=sum(x.n - x.first for x in once if x.ok[-1]), tokens_until=sum(upto(x, x.first + 1)[1] if x.first < x.n else sum(m["tokens_in"] for m in x.models) for x in once if x.ok[-1]), tokens_all=sum(m["tokens_in"] for x in once if x.ok[-1] for m in x.models))
for n in (2, 3):
    hit = {x.key: next(i for i, r in enumerate(x.rep, 1) if r >= n) for x in X if max(x.rep, default=0) >= n}; ok = {k: upto(x, hit[k])[0] if k in hit else x.ok[-1] for k, x in L.items()}
    out[f"stop when the same call is asked for time {n}"] = dict(tries=len(hit), of_these_solved_without_the_rule=sum(L[k].ok[-1] for k in hit), solved_with_it=sum(ok[k] for k in hit), all=share(ok), against_long=diff(ok, {k: x.ok[-1] for k, x in L.items()}), tokens_in_total=sum(upto(x, hit[k])[1] if k in hit else sum(m["tokens_in"] for m in x.models) for k, x in L.items()), first_at=q(list(hit.values())))
for m in T:
    if m != "long": out[m + " against long"] = {**diff({k: x.ok[-1] for k, x in T[m].items()}, {k: x.ok[-1] for k, x in L.items()}), "at 30 calls": diff({k: x.cut(30)[0] for k, x in T[m].items()} if m != "finish" else {k: x.ok[min(30, len(x.ok) - 1)] for k, x in T[m].items()}, {k: x.cut(30)[0] for k, x in L.items()})}
for n in (3, 5):          # say, and stop once the note was needed n times in a row
    S = T["say1"]; hit = {}
    for k, x in S.items():
        row = 0
        for i, ev in enumerate(x.tools, 1):
            row = row + 1 if ev.get("said") else 0
            if row == n: hit[k] = i; break
    ok = {k: x.ok[hit[k]] if k in hit else x.ok[-1] for k, x in S.items()}
    def paid(x, i): return sum(m["tokens_in"] for m, b in zip(x.models, x.before) if b < i)
    out[f"say, stop after {n} notes in a row"] = dict(tries=len(hit), solved_without_the_rule=sum(S[k].ok[-1] for k in hit), solved_with_it=sum(ok[k] for k in hit), solved_all=sum(ok.values()), tokens_saved=sum(sum(m["tokens_in"] for m in S[k].models) - paid(S[k], i) for k, i in hit.items()), longest_row=max((max(len(r) for r in "".join("s" if ev.get("said") else " " for ev in x.tools).split(" ")) for x in S.values())), which=[f"{k[0]}_{k[1]}" for k in hit])
own = [x for x in X if x.own[0]]; out["own tests"] = dict(pass_at_start_tries=len(own), pass_at_start_tasks=len({x.key[0] for x in own}), model_ended=sum(x.how == "model" for x in X), model_ended_own_pass=sum(x.how == "model" and x.own[-1] for x in X), model_ended_own_pass_not_solved=sum(x.how == "model" and x.own[-1] and not x.ok[-1] for x in X), model_ended_own_fail_not_solved=sum(x.how == "model" and not x.own[-1] and not x.ok[-1] for x in X))
json.dump(out, open(HERE / f"out_{SET}.json", "w"), indent=1)
for k, v in out.items():
    if k != "cuts": print(k, json.dumps(v))
for c in CUTS: print(c, json.dumps(cuts[c]))
