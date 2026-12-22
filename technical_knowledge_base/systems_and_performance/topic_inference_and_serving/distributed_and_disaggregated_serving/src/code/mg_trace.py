"""mg_trace.py: how much of DeepSeek's expert trips is hidden, from the profiler trace DeepSeek published (section 6).
Source: https://github.com/deepseek-ai/profile-data, prefill.json (17 MB, not kept here): one H800 of 32, prompts of 4K tokens, 16K tokens a GPU,
two micro-batches, "an absolutely balanced MoE routing strategy" simulated. The kernels share the GPU, so each may be stretched.
usage: python3 src/code/mg_trace.py <prefill.json>   ->  src/runs/mg_trace.json (times in ms)"""
import json, os, statistics as st, sys
g = [e for e in json.load(open(sys.argv[1]))["traceEvents"] if e.get("ph") == "X" and e.get("cat") == "kernel"]


def union(ev):                                     # ms during which at least one of these kernels runs
    s, end = 0, 0
    for a, b in sorted((e["ts"], e["ts"] + e["dur"]) for e in ev):
        s += max(0, b - max(a, end)); end = max(end, b)
    return s / 1e3


trip = lambda e: "internode" in e["name"]          # dispatch (out), combine (back) and their notices
dur = lambda w: [e["dur"] / 1e3 for e in g if "internode::" + w in e["name"]]
out, back, busy, comp = dur("dispatch<"), dur("combine<"), union(g), union([e for e in g if not trip(e)])
r = {"n": len(out), "out_ms": st.median(out), "back_ms": st.median(back), "comp_ms": sum(e["dur"] for e in g if not trip(e)) / 1e3 / (2 * 61), "busy_ms": busy, "trip_only_ms": busy - comp, "trip_only_share": (busy - comp) / busy}
# comp_ms: all computing kernels, per layer (61, of which 58 have experts) and micro-batch
assert len(out) == len(back) == 116 == 2 * 58      # 58 expert layers, two micro-batches
json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs", "mg_trace.json"), "w"), indent=1); print(r)
