"""The planner's step model against the course's measured runs on the desk (vLLM 0.35.0, Qwen2.5-7B in bf16, one RTX 5090).

Two readings of the same model, both at the memory bandwidth the bench measured (1,684 of 1,792 GB/s):
  physics  the bench's matmul rate (220.7 TFLOP/s) and no engine overhead: nothing taken from a serving run
  fitted   compute share and per-step overhead from two serving numbers only: ms per token of one user, tokens a second of 256;
           for fp8 a compute share of its own, from the tokens a second of 256 users in fp8
The road between the two cards is the all-reduce lesson 11 timed (13 GB/s, 9 us; inputs/sources.json), not PCIe's 63 GB/s on paper.
Every other row is a prediction. The desk's sweeps are closed loops (a user sends the next request when the last one ends), so
closed() runs the planner's own scheduler and step() with that arrival rule; the open-loop rows run plan.simulate() itself.
Run: nice python3 desk_check.py    writes out/desk.json (about a minute, one core)
"""
import json, os, statistics as st, sys
sys.dont_write_bytecode = True
from plan import *

H = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(H, "..", "..", "..")
W = json.load(open(os.path.join(C, "src", "world", "numbers.json")))
num = lambda k: W[k]["value"]
J = lambda *p: json.load(open(os.path.join(C, *p)))
med = st.median
BW = 1684 / CHIPS["rtx5090"]["bw"]
RAW = dict(eff_c=220.7 / 209.5, tovh=0.0)
BASE = dict(model="q25", chip="rtx5090", fmt="bf16", kvb=2, tp=1, pp=1, ep=0, tb=2048, seqs=256, util=0.9, ovh=1.5, P=512, O=256, share=0.0,
            lam=1.0, avg=1.0, slo_ttft=0.5, slo_tpot=0.03, eff_m=BW, tseq=0.0, latx=1.0, overlap=0, price=0, api="min")


def closed(o, s, U, n):
    """U users, each sending its next request when the last one ends; n requests; the planner's scheduler and step()."""
    Pu, O, tb, cap = o["P"], o["O"], o["tb"], int(s["bmax"])
    now, sent, wait, run = 0.0, 0, [], []
    tt, tp, first, arr = [], [], {}, {}
    while sent < min(U, n):
        wait.append([sent, Pu]); arr[sent] = 0.0; sent += 1
    done = 0
    while done < n:
        B = len(run); budget = tb - B; c = 0; adm = B; fin = []
        for q in wait:
            if budget <= 0:
                break
            if q[1] == Pu:
                if adm >= cap:
                    break
                adm += 1
            k = min(q[1], budget); q[1] -= k; budget -= k; c += k
            if q[1] == 0:
                fin.append(q[0])
        now += step(o, s, B, c)["t"]
        nxt = []
        for r in run:
            r[1] -= 1
            if r[1] == 0:
                tp.append((now - first[r[0]]) / (O - 1)); done += 1
                if sent < n:
                    wait.append([sent, Pu]); arr[sent] = now; sent += 1
            else:
                nxt.append(r)
        run = nxt
        wait = [q for q in wait if q[1] > 0]
        for i in fin:
            first[i] = now; tt.append(now - arr[i]); run.append([i, O - 1])
    return dict(tok=n * O / now, tpot=med(tp) * 1e3, ttft=med(tt) * 1e3)


def runs(f, c):
    R = J(*f)[c]["repeats"]
    g = lambda *k: med([(r["summary"][k[0]] if len(k) == 1 else r["summary"][k[0]][k[1]]) for r in R])
    return dict(tok=g("out_tok_s"), tpot=g("tpot_ms", "median"), ttft=g("ttft_ms", "median"))


NREQ = {1: 16, 16: 128, 64: 512, 256: 1024}
o0 = BASE
one = num("vllm.one.tpot_ms.median")
best = dict(eff_c=0.0, tovh=0.0)
# overhead: what one user's 9.73 ms leaves over the bytes; compute share: bisect on the 256-user tokens a second
s0 = setup(dict(o0, **RAW))
best["tovh"] = round(one - step(dict(o0, **RAW), s0, 1, 0)["t"] * 1e3, 2)
lo, hi = 0.2, 1.2
for _ in range(20):
    mid = (lo + hi) / 2
    o = dict(o0, eff_c=mid, tovh=best["tovh"])
    if closed(o, setup(o), 256, 1024)["tok"] < num("vllm.sweep.c256.out_tok_s"):
        lo = mid
    else:
        hi = mid
best["eff_c"] = round((lo + hi) / 2, 3)
Q8 = J("quantization_for_serving", "src", "runs", "q8_fp8.json")["sweep"]
q8 = lambda U, *k: med((r["summary"][k[0]] if len(k) == 1 else r["summary"][k[0]][k[1]]) for r in Q8[str(U)]["repeats"])
one8, lo, hi = closed(dict(o0, fmt="fp8", **best), setup(dict(o0, fmt="fp8", **best)), 256, 1024)["tok"], 0.2, 1.2   # with bf16's share
for _ in range(20):
    mid = (lo + hi) / 2
    o = dict(o0, fmt="fp8", eff_c=mid, tovh=best["tovh"])
    if closed(o, setup(o), 256, 1024)["tok"] < q8(256, "out_tok_s"):
        lo = mid
    else:
        hi = mid
best["eff_c8"] = round((lo + hi) / 2, 3)
MG = ("distributed_and_disaggregated_serving", "src", "runs")
rows = []


def add(name, src, lesson, meas, pred, fitted=()):
    rows.append(dict(name=name, src=src, lesson=lesson, meas=meas, fitted_on=list(fitted), **pred))


def both(o1, U, copies=1):
    out = {}
    for k, e in (("physics", RAW), ("fitted", best)):
        o = dict(o1, **e); r = closed(o, setup(o), U // copies, max(16, NREQ.get(U, 512) // copies))
        r["tok"] *= copies; out[k] = r
    return out


for U in (1, 16, 64, 256):
    m = {k: num("vllm.sweep.c%d.%s" % (U, q)) for k, q in (("tok", "out_tok_s"), ("tpot", "tpot_ms.median"), ("ttft", "ttft_ms.median"))}
    add("one card, %d user%s" % (U, "s" if U > 1 else ""), "src/world/runs/vllm_sweep.json", 3, m, both(o0, U), {1: ["tpot"], 256: ["tok"]}.get(U, ()))
for U in (1, 16, 64, 256):
    m = dict(tok=q8(U, "out_tok_s"), tpot=q8(U, "tpot_ms", "median"), ttft=q8(U, "ttft_ms", "median"))
    add("the same in fp8, %d user%s" % (U, "s" if U > 1 else ""), "quantization_for_serving/src/runs/q8_fp8.json", 8, m, both(dict(o0, fmt="fp8"), U), {256: ["tok"]}.get(U, ()))
for U in (16, 64, 256):
    add("two copies, %d users" % U, "distributed_and_disaggregated_serving/src/runs/mg_rep2.json", 11, runs(MG + ("mg_rep2.json",), "c%d" % U), both(o0, U, 2))
for U in (1, 16, 64, 256):
    add("one copy split over two (tensor parallel), %d user%s" % (U, "s" if U > 1 else ""), "distributed_and_disaggregated_serving/src/runs/mg_tp2.json", 11, runs(MG + ("mg_tp2.json",), "c%d" % U), both(dict(o0, tp=2), U))
# open loop: the planner's own simulate(), Poisson arrivals, lesson 5's rates (60 s a repeat, 3 repeats)
opens = []
for lam in (4, 8, 12, 14):
    R = [r["summary"] if "summary" in r else r for r in J("scheduling_and_latency", "src", "runs", "l5_open_r%d.json" % lam)["repeats"]]
    m = dict(tpot=med(r["tpot_ms"]["mean"] for r in R), p50=med(r["ttft_ms"]["median"] for r in R), p99=med(r["ttft_ms"]["p99"] for r in R))
    row = dict(lam=lam, meas=m)
    for k, e in (("physics", RAW), ("fitted", best)):
        o = dict(o0, **e); r = simulate(o, setup(o), lam)
        row[k] = dict(tpot=r["tpot"] * 1e3, p50=r["ttft_p50"] * 1e3, p99=r["ttft_p99"] * 1e3) if r and r["stable"] else None
    opens.append(row)
opens8 = []   # the same in fp8: this page's own runs (runs/l13_fp8_open.py); requests as [sent s, first token ms, ., ., ms per token]
F8 = lambda lam: os.path.join(H, "..", "runs", "l13_fp8_open_r%d.json" % lam)
for lam in (12, 16, 20, 22):
    if not os.path.exists(F8(lam)): continue
    R = json.load(open(F8(lam)))["repeats"]
    o = dict(o0, fmt="fp8", **best); r = simulate(o, setup(o), lam)
    opens8.append(dict(lam=lam, meas=dict(tpot=med(st.mean(x[4] for x in z["requests"]) for z in R), p99=json.load(open(F8(lam).replace("_r%d" % lam, "")))["levels"][str(lam)]["ttft_p99_ms"]["median"]),
                       fitted=dict(tpot=r["tpot"] * 1e3, p99=r["ttft_p99"] * 1e3)))
ceil = {}
for k, e in (("physics", RAW), ("fitted", best)):
    o = dict(o0, **e); s = setup(o); lo_ = max_fluid(o, s); ceil[k] = dict(offline=lo_, inside=max_rate(o, s, lo_))
for k, e in (("fp8", best), ("fp8_with_bf16_share", {a: b for a, b in best.items() if a != "eff_c8"})):   # this page's promise, 500 ms and 30 ms, in fp8
    o = dict(o0, fmt="fp8", **e); s = setup(o); lo_ = max_fluid(o, s); ceil[k] = dict(offline=lo_, inside=max_rate(o, s, lo_))
s = setup(dict(o0, **best))
mem = dict(planner_pool_gib=s["pool"] / 2 ** 30, planner_tokens=s["pool"] / s["kv_tok"], measured_tokens=num("vllm.sweep.server.kv_tokens"), measured_gib=num("vllm.sweep.server.kv_gib"))
out = dict(note="vLLM 0.35.0 on one RTX 5090 (two for the split), Qwen2.5-7B, 512 tokens in, 256 out; medians of 3 repeats",
           fp8_256_with_bf16_share=one8, bw_gbs=1684, matmul_tflops=220.7, physics=RAW, fitted=best, rows=rows, open=opens, open8=opens8, ceiling=dict(measured_offline=num("vllm.sweep.c256.req_s"), measured_inside=12, **ceil), memory=mem)
rd = lambda x: float("%.5g" % x) if isinstance(x, float) else {k: rd(v) for k, v in x.items()} if isinstance(x, dict) else [rd(v) for v in x] if isinstance(x, list) else x
json.dump(rd(out), open(os.path.join(H, "out", "desk.json"), "w"), indent=1)
if __name__ == "__main__":
    print("fitted", best, "memory", rd(mem), "ceiling", rd(out["ceiling"]))
    for r in rows:
        print("%-55s" % r["name"], " | ".join("%s %.4g: %.4g (%+.0f%%) / %.4g (%+.0f%%)" % (k, r["meas"][k], r["physics"][k], 100 * (r["physics"][k] / r["meas"][k] - 1), r["fitted"][k], 100 * (r["fitted"][k] / r["meas"][k] - 1)) for k in ("tok", "tpot", "ttft")))
    for r in opens + opens8:
        print(rd(r))
