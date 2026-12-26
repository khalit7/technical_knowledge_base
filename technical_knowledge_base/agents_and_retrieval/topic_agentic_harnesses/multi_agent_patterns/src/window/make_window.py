"""Write ../parts/44_js_win_data.js (window.HCTX, for A6 in Advanced) from the four redacted recordings in recordings/ (Claude Code 2.1.290, Haiku 4.5, 6 October 2026).
Taken over from lesson 6 (context_engineering/src/extract.py) on 26 December 2026. No model is called. Run by build.sh; also checks the numbers quoted in the text."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); PARTS = os.path.join(HERE, "..", "parts")
LABELS = ("sb_none", "sb_none_r2", "sb_agent", "sb_agent_r2")

def session(label):
    seen, calls, finals = set(), [], []
    for d in map(json.loads, open(os.path.join(HERE, "recordings", label + ".jsonl"))):
        if d.get("type") == "assistant":
            m = d["message"]
            if m.get("model") == "<synthetic>" or m["id"] in seen:
                continue
            seen.add(m["id"]); u = m["usage"]
            calls.append({"w": "s" if d.get("parent_tool_use_id") else "m", "in": u["input_tokens"], "cw": u["cache_creation_input_tokens"], "cr": u["cache_read_input_tokens"]})
        elif d.get("type") == "result":
            mu = (d.get("modelUsage") or {}).values()
            finals.append({"cost": round(d.get("total_cost_usd") or 0, 6), "mu": {"in": sum(v["inputTokens"] for v in mu), "cw": sum(v["cacheCreationInputTokens"] for v in mu), "cr": sum(v["cacheReadInputTokens"] for v in mu)}})
    return {"calls": calls, "finals": finals}

S = {l: session(l) for l in LABELS}
text = open(os.path.join(PARTS, "30_tab_adv_b_window.html")).read()
tot = lambda c: c["in"] + c["cw"] + c["cr"]
want = []
for l in LABELS:
    m = [tot(c) for c in S[l]["calls"] if c["w"] == "m"]; s = [tot(c) for c in S[l]["calls"] if c["w"] == "s"]; f = S[l]["finals"][-1]
    want += [f"{m[-1]:,}", f"{tot(f['mu']):,}", f"${f['cost']:.3f}"] + ([f"{s[-1]:,}"] if s else [])
want += [f"{tot(S['sb_none']['calls'][1]):,}", f"{tot(S['sb_agent']['calls'][0]):,}", f"{[tot(c) for c in S['sb_agent']['calls'] if c['w'] == 's'][0]:,}"]
missing = [w for w in want if w not in text]
if missing:
    raise SystemExit("A6: not in the text: " + ", ".join(missing))
open(os.path.join(PARTS, "44_js_win_data.js"), "w").write("// written by window/make_window.py from window/recordings/ (A6)\nwindow.HCTX=" + json.dumps({"sessions": S}, separators=(",", ":")) + ";\n")
print("A6:", len(want), "numbers of the text recomputed")
