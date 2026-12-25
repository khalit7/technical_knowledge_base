"""The lesson's full program replayed on the kept runs of the "finish" set-up: declared finish, silence answered three times, cut reply, full window, limit on calls, tokens and time, in the printed order. The rule on repeats cannot be replayed (these tries never got its note).
usage: python3 -B replay.py <records|records2> <first seed> [most_calls=30]   No model."""
import collections, json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; SC = json.loads((H / "scores.json").read_text())
def end(ev, most=30, tokens_most=500_000, seconds=600, window=32768):
    made = tokens = silent = i = 0; state = ev[0]["state"]
    while True:
        if tokens > tokens_most: return "tokens", state, tokens, made
        if i and next((e["at"] for e in reversed(ev[:i + 1]) if "at" in e), 0) > seconds: return "time", state, tokens, made
        i += 1
        if ev[i]["kind"] == "end":
            assert ev[i]["why"] in ("window full", "too many calls"), ev[i]; return {"window full": "no room", "too many calls": "calls"}[ev[i]["why"]], state, tokens, made
        m = ev[i]; assert m["kind"] == "model", m["kind"]; used = m["tokens_in"] + m["tokens_out"]; tokens += used
        if used >= window: return "no room", state, tokens, made
        if m["finish"] == "length": return "cut", state, tokens, made
        if ev[i + 1]["kind"] == "asked":
            if silent == 3: return "silent", state, tokens, made
            silent += 1; i += 1; continue
        if ev[i + 1]["kind"] == "end":
            if ev[i + 1]["why"] == "finished": return "silent", state, tokens, made
            assert ev[i + 1]["why"] == "too many calls", ev[i + 1]
            import finch
            return ("declared" if finch.find_calls(m["text"])[0][0] == "finish" else "calls"), state, tokens, made
        while ev[i + 1]["kind"] == "tool":
            silent = 0; t = ev[i + 1]
            if t["name"] == "finish": return "declared", state, tokens, made
            if made == most: return "calls", state, tokens, made
            made += 1; i += 1; state = t["state"]
            if ev[i + 1]["kind"] == "end" and ev[i + 1]["why"] == "too many calls":
                import finch; n = len(finch.find_calls(m["text"]))
                return "calls", state, tokens, made
if __name__ == "__main__":
    W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W)); import finch
    rec, first = sys.argv[1], int(sys.argv[2]); most = int((sys.argv + [30])[3]); c = collections.Counter(); tok = 0
    for t in [t["name"] for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == "test"]:
        for r in range(first, first + 5):
            how, state, tk, made = end([json.loads(x) for x in open(H / rec / "finish" / f"{t}_{r}.jsonl")], most); tok += tk; c[how, "solved" if SC[t][state]["passed"] else "not solved"] += 1
    out = {"solved": sum(v for (a, b), v in c.items() if b == "solved"), "ends": {f"{a} {b}": v for (a, b), v in sorted(c.items())}, "tokens": tok}; assert sum(c.values()) == 230
    (H / f"out_replay_{rec}.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out))
