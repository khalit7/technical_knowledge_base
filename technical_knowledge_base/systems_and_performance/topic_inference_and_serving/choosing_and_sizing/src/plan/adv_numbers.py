"""The 70B example's numbers quoted on the Advanced tab, from plan.py. Run: python3 adv_numbers.py (writes out/adv.json)."""
import json, os, sys
sys.dont_write_bytecode = True
from plan import *
o = DEFAULT; r = plan(o); s = r["setup"]; f = lambda x, n=4: float(f"%.{n}g" % x)
s1 = step(o, s, 1, 0); s141 = step(o, s, 141, 0); s64 = step(o, s, 64, 0); op = simulate(o, s, r["lam_slo"])
lo = plan(dict(o, slo_tpot=0.1)); tw = dict(o, chip="h100", fmt="bf16", tp=2); tws = setup(tw)
A = dict(step1_ms=f(s1["t"] * 1e3), alone_tps=f(1 / s1["t"], 3), prefill_ms=f(step(o, s, 0, 2000)["t"] * 1e3), pool_gb=f(s["pool"] / 1e9, 3), fit=int(s["bmax"]),
         tps141=round(141 / s141["t"]), each141=f(1 / s141["t"], 3), x64=f(64 * s1["t"] / s64["t"], 3), t64=f(s64["t"] / s1["t"], 3),
         inside=f(r["lam_slo"], 3), p99_ttft=f(op["ttft_p99"], 3), tpot_ms=f(op["tpot"] * 1e3, 3), gpus=r["gpus"], cost_h=f(r["cost"]["cost_h"]), blend=f(r["cost"]["usd_blend"], 2),
         gpus100=lo["gpus"], cost100=f(lo["cost"]["cost_h"]), api_h=f(r["api"]["api_h"]), even=f(r["api"]["breakeven"], 2), full_mtok_h=f(141 / s141["t"] * 3600 / 1e6, 3),
         full_out=f(o["price"] / (141 / s141["t"] * 3600 / 1e6), 2), h100x2_fit=int(tws["bmax"]))
json.dump(A, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "adv.json"), "w"), indent=1); print(A)
