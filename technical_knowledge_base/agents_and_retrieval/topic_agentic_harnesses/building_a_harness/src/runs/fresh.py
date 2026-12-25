"""The one fresh run: declared finish against plain finch, 30 calls, seeds 26 to 30 (fresh_plan.md). usage: python3 -B fresh.py  -> out_fresh.json (no model; run score.py first)"""
import collections, glob, json, os, statistics as st, sys
sys.argv = ["count.py", "test"]; src = open("count.py").read(); src = src[:src.index("out = {}; T = {}")].replace('"records"', '"records2"').replace("range(11, 16)", "range(26, 31)"); exec(src)
T = {m: {k: Try(k, e) for k, e in load(m).items()} for m in ("long", "finish")}; o = {}; OK = {m: {k: x.ok[-1] for k, x in X.items()} for m, X in T.items()}
for m, X in T.items():
    X = X.values(); end = [x for x in X if x.how in ("model", "declared")]
    o[m] = dict(**share(OK[m]), ends={" ".join(k): v for k, v in sorted(collections.Counter((x.how, "solved" if x.ok[-1] else "not solved") for x in X).items())}, tokens_in=sum(q["tokens_in"] for x in X for q in x.models), tokens_in_median=st.median(sum(q["tokens_in"] for q in x.models) for x in X), calls_median=st.median(x.n - (x.why == "declared") for x in X), ended_by_model=len(end), wrong=sum(not x.ok[-1] for x in end), asked=sum(e["kind"] == "asked" for x in X for e in x.ev), seconds=st.median(x.models[-1]["at"] for x in X))
o["finish against long"] = diff(OK["finish"], OK["long"]); tk = {m: {k: sum(q["tokens_in"] for q in x.models) for k, x in X.items()} for m, X in T.items()}
r = random.Random(0); v = [sum(tk["finish"][t, s] - tk["long"][t, s] for s in SEEDS) for t in NAMES]; z = sorted(sum(r.choices(v, k=46)) for _ in range(10000)); o["tokens finish minus long, million"] = [round(x / 1e6, 1) for x in (sum(v), z[250], z[9750])]
# the same for the first runs, cut at 30 calls, and token range of say against long is in tokens.py of the review
says = lambda p: [e["text"] for e in map(json.loads, open(p)) if e["kind"] == "model"]; A = pathlib.Path.home() / "kb_data/agents"
OLD = {"long": [str(A / "l2/records/long")] + [d for d in map(str, [A / "world/records/loop_small", A / "l3/records/test_plain", A / "l3/records/fresh_plain", *A.glob("l5/records/*plain*")]) if os.path.isdir(d)], "finish": [str(A / "l2/records/finish")]}
for m, dirs in OLD.items():
    same = n = 0; first = []
    old = collections.defaultdict(list)
    for d in dirs:
        for p in glob.glob(d + "/*.jsonl"):
            t = os.path.basename(p).rsplit("_", 1)[0]
            if t in NAMES: old[t].append(says(p)); n += 1
    for (t, s), x in T[m].items():
        me = [e["text"] for e in x.models]; lead = [next((i for i, (a, b) in enumerate(zip(me, q)) if a != b), min(len(me), len(q))) for q in old[t]]; same += any(q == me for q in old[t]); first.append(st.median(lead))
    o[m + ": equal to an older run"] = dict(older=n, folders=[d.split("/agents/")[1] for d in dirs], whole_runs_equal=same, equal_leading_replies_middle=st.median(first))
json.dump(o, open("out_fresh.json", "w"), indent=1)
for k, v in o.items(): print(k, json.dumps(v))
