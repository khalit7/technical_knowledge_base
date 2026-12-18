#!/usr/bin/env python3
"""Lesson 4's own check: every number the Reading tab quotes from the runs matches src/out/l4.json, as the page prints it.
usage: python3 src/check/check_numbers.py   (from the page folder or anywhere); exit 1 on a mismatch. CPU only, stdlib only."""
import html, json, os, re, sys
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = json.load(open(os.path.join(SRC, "out", "l4.json")))
s = open(os.path.join(SRC, "..", "index.html")).read()
s = s[s.index('id="t-read"'):s.index('id="t-adv"')]
t = html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", s, flags=re.S))
t = re.sub(r"\s+", " ", t)
v = lambda k: O[k]["value"]
row = {r["rows"]: r for r in v("rows")}
step = {x["name"]: x for x in v("steps")}
f = v("fuse")[0]
want = {
    "ridge": f"{v('ridge')} FLOPs per byte",
    "rows at the ridge": f"{v('ridge_rows')} rows",
    "1 row us": f"{row[1]['us']} µs",
    "128 rows us": f"{row[128]['us']} µs",
    "16 rows TFLOP/s": f"{row[16]['tflops']:.1f} TFLOP/s",
    "7B floor": f"{v('floor7_ms'):.2f} ms",
    "7B matmul GB/s": f"{v('mm7_gbps'):,} GB/s",
    "7B ridge batch": f"about {v('b_ridge7_160')} (calculated",
    "KV cap 32,768": f"{v('kvcap7_32768')} at 32,768",
    "0.5B rule GPU floor": f"The rule's floor {v('rule05_ms')} ",
    "0.5B fixed costs": f"1,205 kernels × 0.866 µs {v('k05_graph_floor_ms')} ",
    "0.5B layers over rule": f"reach 93% the same way {v('rule05_over')['layers']:.2f} ",
    "0.5B attention over rule": f"cause not measured {v('rule05_over')['attention']:.2f} ",
    "0.5B small over rule": f"1.005 measured − 0.876 {v('rule05_over')['small']:.2f} ",
    "7B FLOPs worked": f"{v('f07_tok_g')} GFLOP on 14.15 GB",
    "prefill activations 7B": f"at least about {v('act64_7B_gb')} GB",
    "fusion unfused": f"{f['unfused_us']:.1f} µs",
    "fusion fused": f"{f['fused_us']:.1f} µs",
    "fusion ratio": f"{f['unfused_us'] / f['fused_us']:.2f} times",
    "7B prefill %": f"{step['7B prefill, 64 prompts of 128 tokens']['pct_roof']}%",
    "0.5B graph %": f"{step['0.5B decode, batch 1, graph']['pct_roof']}%",
}
bad = [k for k, w in want.items() if w not in t]
for k in bad:
    print("NOT FOUND", k, repr(want[k]))
print(f"check_numbers: {len(want) - len(bad)} of {len(want)} found")
sys.exit(1 if bad else 0)
