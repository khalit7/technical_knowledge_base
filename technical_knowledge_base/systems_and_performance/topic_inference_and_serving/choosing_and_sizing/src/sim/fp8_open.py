"""How many fp8 requests a second the simulator lets one RTX 5090 carry inside 500 ms and 30 ms (both p99), lesson 5's load.
Compute share fitted on the tokens a second of 256 users, step overhead on one user's time per token: bf16 (lesson 3), fp8 (lesson 8).
bf16 is the test: the desk held 12 a second and failed 14. Three seeds, the middle one. Run: nice python3 fp8_open.py  (20 s, writes out/fp8_open.json)"""
import json, os, statistics as st, sys
sys.dont_write_bytecode = True
import sim
from presets import MODELS
H = os.path.dirname(os.path.abspath(__file__))
M = dict(MODELS["q25_bf16"]); M8 = dict(M, wbytes=7.62e9)                     # weights a step reads, bytes
ENG = dict(mode="cont", kv="paged", bs=64, pc=True, chunk=True, budget=2048, maxseq=256, preempt="recompute", swapbw=25e9, admit="optimistic")
HW = dict(peak=220.7e12, bw=1684e9, em=1.0, ovs=0.0)                         # the bench's matrix speed and bandwidth
CARD = {"bf16": (M, 3696, 9.713, 4128.0), "fp8": (M8, 5344, 6.108, 6245.8)}  # cache blocks; measured ms alone; measured tokens a second of 256


def go(hw, m, blocks, users=0, n=1024, rate=0, seed=7):
    w = dict(n=n, rate=rate, plo=512, phi=512, olo=256, ohi=256, maxtok=256, sys=0, share=0, groups=1, turns=1, gap=0, seed=seed, closed=users)
    r, e, _ = sim.run(dict(w=w, hw=hw, m=m, c=dict(ENG, nblocks=blocks), slo=[.5, .03]))
    return sim.metrics(r, e, [.5, .03])


out = {}
for k, (m, blocks, ms, tok) in CARD.items():
    hw = dict(HW, ec=1.0, ovh=0.0)
    hw["ovh"] = (ms - sim.step_time(hw, m, [(640, 1)]) * 1e3) / 1e3
    lo, hi = .4, 2.0
    for _ in range(10):
        hw["ec"] = (lo + hi) / 2
        lo, hi = (hw["ec"], hi) if go(hw, m, blocks, 256)["tps"] < tok else (lo, hw["ec"])
    held, rows = 0, []
    for rate in range(10, 25):
        R = [go(hw, m, blocks, 0, rate * 60, rate, s) for s in (7, 8, 9)]
        t, p = (st.median(r[x][2] for r in R) * 1e3 for x in ("ttft", "tpot"))
        rows.append([rate, round(t), round(p, 1)])
        if t > 500 or p > 30: break
        held = rate
    out[k] = dict(compute_share=round(hw["ec"], 3), overhead_ms=round(hw["ovh"] * 1e3, 2), holds=held, rows=rows)
os.makedirs(os.path.join(H, "out"), exist_ok=True)
json.dump(dict(what="simulated, not measured; rows: requests a second, first token p99 ms, time per token p99 ms", **out), open(os.path.join(H, "out", "fp8_open.json"), "w"))
print({k: (v["compute_share"], v["overhead_ms"], v["holds"], v["rows"][-2:]) for k, v in out.items()})
