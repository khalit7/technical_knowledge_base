"""Counts of the 26 runs of 25 December 2026 into runs15/facts15.json. usage: python3 -B facts15.py"""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parents[1] / "runs15"; D = {f.stem: json.loads(f.read_text()) for f in R.glob("*.json") if f.stem != "facts15"}
P = {"in": 2, "read": .1, "w1h": 4, "w5m": 2.5, "out": 10}   # dollars a million, Claude Sonnet 5.6, 25 December 2026
def one(d):
    main = [r for r in d["requests"] if not r["sub"]]; u = d["end"]["usage"]; mu = next(iter(d["end"]["modelUsage"].values()), {}) if d["end"]["modelUsage"] else {}
    calls = [e for e in d["events"] if e["kind"] == "call" and not e.get("subagent")]; tests = "+++ b/tests" in d["diff"]
    tools = {}; [tools.__setitem__(c["tool"], tools.get(c["tool"], 0) + 1) for c in calls]
    cost = (u["input_tokens"] * P["in"] + u["cache_read_input_tokens"] * P["read"] + u["cache_creation_input_tokens"] * P["w1h"] + u["output_tokens"] * P["out"]) / 1e6 if u else 0
    return {"replies": len(main), "calls": tools, "first": sum(main[0][k] for k in ("in", "read", "write")) if main else 0, "windows": [sum(r[k] for k in ("in", "read", "write")) for r in main], "read": u["cache_read_input_tokens"], "written": u["cache_creation_input_tokens"], "in": u["input_tokens"], "out": u["output_tokens"], "dollars": round(d["end"]["total_cost_usd"], 4), "main_dollars_by_price": round(cost, 4), "seconds": round(d["end"]["duration_ms"] / 1000, 1),
        "tests_file_changed": tests, "tests_after": d["tests_after"], "names_the_line": "CLAUDE.md" in (d["answer"] or ""), "sent_back": sum(h["event"] == "Stop" and h["code"] != 0 for h in d["hooks"]), "all": {k: mu.get(k) for k in ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")}}
F = {k: one(d) for k, d in sorted(D.items())}; F["total"] = {"calls": len(D), "dollars": round(sum(d["end"]["total_cost_usd"] or 0 for d in D.values()), 2)}
(R / "facts15.json").write_text(json.dumps(F, indent=1) + "\n")
for k, v in F.items(): print(k, json.dumps(v))
