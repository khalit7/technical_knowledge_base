"""Trace SGLang's random-arrival gaps from first-token times (after the review's r5_gaps.py).

Reads runs/l7_trade_sgl.json, Poisson load, repeat 0 (the only repeat that keeps per-stream records).
1. Every gap over 50 ms in the kept streams (whose token times are stored): its length and how many
   other requests' first tokens fall inside it (by the pause rule, the prompts prefilled during the gap).
2. The run's longest gap: its stream's token times are not kept, so its window is placed from the
   stream's own first token plus its median gap per earlier token, and the other first tokens near it
   are listed with their spacing.
Writes runs/l7_gaps.json.
"""
import json, os, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(os.path.dirname(HERE), "runs")
r = json.load(open(os.path.join(RUNS, "l7_trade_sgl.json")))["loads"]["poisson"]["repeats"][0]
streams = r["streams"]
ft = sorted(s["sent_ms"] + s["ttft_ms"] for s in streams)

big = []
for k in r["kept_streams"]:
    c = k["chunks_ms"]
    for a, b in zip(c, c[1:]):
        if b - a > 50:
            big.append({"gap_ms": round(b - a, 2), "first_tokens_inside": sum(1 for t in ft if a < t <= b + 0.5)})

lg = max(streams, key=lambda s: s["max_gap_ms"])
start = lg["sent_ms"] + lg["ttft_ms"]
dec = r["summary"]["itl_ms"]["median"]
est = start + (lg["max_gap_at"] - 1) * dec                 # the gap's start, estimated
near = [round(t, 1) for t in ft if est - 30 < t <= est + lg["max_gap_ms"] + 30 and t != start]
out = {"repeat": 0, "kept_streams": len(r["kept_streams"]), "gaps_over_50": big,
       "longest": {"gap_ms": lg["max_gap_ms"], "at_token": lg["max_gap_at"], "sent_ms": lg["sent_ms"],
                   "window_start_est_ms": round(est, 1), "first_tokens_near": near,
                   "spacing_ms": [round(b - a, 1) for a, b in zip(near, near[1:])]}}
json.dump(out, open(os.path.join(RUNS, "l7_gaps.json"), "w"), indent=1)
print(len(big), "gaps over 50 ms,", sorted({g["first_tokens_inside"] for g in big}), "first tokens inside;",
      "longest", lg["max_gap_ms"], "near", near, out["longest"]["spacing_ms"])
