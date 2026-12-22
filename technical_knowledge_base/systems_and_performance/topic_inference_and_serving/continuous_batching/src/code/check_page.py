"""Checks of lesson 3's page (run from anywhere: python3 src/code/check_page.py).
1. Every quoted code block (<pre class="code" data-src="toy/...">) has each line, byte for byte after stripping indentation, in the named world files.
2. Numbers the prose states are those of out/l3.json and the world's numbers.json (a list of (text on the page, value, rounding))."""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
WORLD = os.path.normpath(os.path.join(SRC, "../../src/world"))
page = open(os.path.join(SRC, "../index.html"), encoding="utf-8").read()
bad = 0
for m in re.finditer(r'<pre class="code" data-src="([^"]+)">(.*?)</pre>', page, re.S):
    files = [open(os.path.join(WORLD, f), encoding="utf-8").read() for f in m.group(1).split()]
    lines = [l.strip() for f in files for l in f.splitlines()]
    for ln in html.unescape(m.group(2)).splitlines():
        if ln.strip() in ("", "...") or ln.strip() in lines: continue
        print("QUOTE NOT IN WORLD FILES:", m.group(1), "|", ln.strip()); bad += 1
O = json.load(open(os.path.join(SRC, "out/l3.json")))
N = json.load(open(os.path.join(WORLD, "numbers.json")))
t = O["toy"]
nv = lambda k: N[k]["value"] if isinstance(N[k], dict) else N[k]
def fmt(v, d):
    s = f"{v:,.{d}f}"; return s
checks = [  # (value, decimals, unit text that follows on the page)
    (nv("vllm.sweep.c64.out_tok_s"), 0, ""), (nv("vllm.sweep.c256.out_tok_s"), 0, ""), (nv("vllm.sweep.c512.out_tok_s"), 0, ""),
    (nv("vllm.sweep.c512.ttft_ms.median"), 0, " ms"), (nv("vllm.cap512.c512.out_tok_s"), 0, " tokens per second"),
    (t["arrivals"]["static"]["ttft"], 0, " ms"), (t["arrivals"]["dynamic"]["ttft"], 0, " ms"), (t["arrivals"]["continuous"]["lat"], 0, " ms"),
    (t["arrivals"]["static"]["lat"], 0, " ms"), (t["arrivals"]["dynamic"]["lat"], 0, " ms"),
    (t["queue"]["continuous"]["tok_s"], 0, " useful tokens"), (t["queue"]["static"]["tok_s"], 0, ""),
    (O["desk_static"]["static_tok_s"], 0, " useful tokens"), (O["desk_static"]["cont_tok_s"], 0, ""),
    (O["flop"]["tflops_256"], 0, " TFLOP/s"), *[(O["decode"][b]["step"], 2, " ms") for b in ("1", "16", "64", "256")], (O["cross"]["B"], 0, " requests"),
]
for v, d, unit in checks:
    s = fmt(v, d) + unit
    if s not in page: print("NUMBER NOT ON PAGE:", s); bad += 1
tq = t["queue"]["continuous"]
steps = [t[sc][p]["step_ms"] for sc in t for p in t[sc]]
checks2 = [(f"{min(steps):.2f} to {max(steps):.2f} ms", True), (f"{tq['prefill_s'] / tq['prefills'] * 1000:.2f} ms on average", True),
           (f"{nv('vllm.cap512.preemptions'):.0f} preemptions per run", True),
           (f"the {O['hf64']['prefill_tflops']:.0f} TFLOP/s its own", True), (f"&asymp; {O['hf64']['step_ms']:.1f} ms (estimated)", True),
           (f"step: {O['hf64']['vs_vllm']:.1f} times", True), (f"about {O['hf64']['after_graphs']:.1f} times unexplained", True),
           (f"{O['hf64']['e2e_s']:.2f} s for 256 tokens", True), (f"Up to {nv('vllm.cap512.running_max'):.0f} requests", True),
           (f"{nv('vllm.cap512.server.kv_tokens'):,.0f} tokens instead of {nv('vllm.sweep.server.kv_tokens'):,.0f} ({(nv('vllm.cap512.server.kv_tokens') // 64 - 1) // 12:.0f} requests of 768", True),
           (f"lost {(nv('vllm.sweep.server.kv_tokens') - nv('vllm.cap512.server.kv_tokens')):,.0f} tokens", True),
           (f"{nv('vllm.sweep.server.kv_tokens'):,.0f} tokens of cache: {(nv('vllm.sweep.server.kv_tokens') // 64 - 1) // 12:.0f} requests of 768", True),
           (f"{nv('vllm.cap512.c512.tpot_ms.median'):.1f} ms", True),
           (f"256 &divide; {nv('vllm.sweep.c512.req_s'):.1f} = {256 / nv('vllm.sweep.c512.req_s'):.1f} s", True),
           (f"{nv('vllm.sweep.c256.out_tok_s') / 256:.2f} &times; 512 = {O['second']['256']['prompt_s']:,.0f}", True),
           (f"&asymp; {O['second']['256']['per_tok']:.0f} ms apart", True), (f"{O['second']['64']['per_tok']:.1f} ms per token, against", True),
           (f"&divide; 220.7 TFLOP/s &asymp; {(1800 * 13.05 + 250 * 14.14) / 220.7:.0f} ms", True),
           (f"about {round(O['second']['256']['running'], -1):.0f} requests are decoding", True),
           (f"&asymp; {O['second']['256']['nbig']:.1f}, taking", True), (f"&asymp; {O['second']['256']['ncheap']:.0f} cheap steps", True),
           (f"= {2048 * O['flop']['prefill_tok_gflop'] / 220.7:.0f} ms at the least", True) if 'prefill_tok_gflop' in O['flop'] else ("2,048 &times; 13.05 GFLOP &divide; 220.7 TFLOP/s = 121 ms", True)]
for txt, _ in checks2:
    if txt not in page: print("TEXT NOT ON PAGE:", txt); bad += 1
for k, want in [("queue steps", (t["queue"]["static"]["steps"], t["queue"]["continuous"]["steps"]))]:
    for x in want:
        if fmt(x, 0) not in page: print("NUMBER NOT ON PAGE:", k, x); bad += 1
print("check_page:", "ok" if not bad else f"{bad} problems"); sys.exit(1 if bad else 0)
