"""How replies and tries break off, and tries that end in a wrong "done". usage: python3 -B breaks.py -> out_breaks.json (no model)"""
import collections, json, pathlib, random, statistics as st, sys
sys.path.insert(0, str(pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world")); import finch
H = pathlib.Path(__file__).resolve().parent; TK = [t["name"] for t in json.loads((pathlib.Path(finch.__file__).parent / "out/tasks.json").read_text()) if t["set"] == "test"]; SC = json.loads((H / "scores.json").read_text()); o = {}; whole = half = 0
for rec, seeds in (("records", range(11, 16)), ("records2", range(26, 31))):
    W = {}
    for m in ("long", "finish"):
        c = collections.Counter(); w = {}
        for t in TK:
            for s in seeds:
                ev = [json.loads(x) for x in open(H / rec / m / f"{t}_{s}.jsonl")]; ms = [e for e in ev if e["kind"] == "model"]; z = ms[-1]
                for e in ms:
                    if e["finish"] != "length": whole += 1; half += e["text"].count("<function=") > e["text"].count("</function>")
                if z["finish"] == "length": c["no room left, while writing" if z["tokens_in"] + z["tokens_out"] >= 32768 else "cut off"] += 1
                elif ev[-1]["why"] == "window full": c["no room left, list refused"] += 1
                w[t, s] = ev[-1]["why"] in ("finished", "declared") and not SC[t][[e["state"] for e in ev if "state" in e][-1]]["passed"]
        W[m] = w; o[f"{rec} {m}"] = {**c, "wrong done": sum(w.values())}
    v = [st.mean(W["long"][t, s] - W["finish"][t, s] for s in seeds) for t in TK]; r = random.Random(0); z = sorted(sum(r.choices(v, k=46)) / 46 for _ in range(10000)); o[rec + ": fewer wrong done with finish, points"] = [round(100 * x, 1) for x in (st.mean(v), z[250], z[9750])]
o["replies that did not break off"] = whole; o["of these with half a call"] = half; (H / "out_breaks.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o))
