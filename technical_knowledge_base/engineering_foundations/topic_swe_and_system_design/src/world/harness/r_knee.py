"""Run (b): the knee. p50 and p99 latency against utilisation, with random (Poisson) and evenly spaced arrivals,
beside queueing theory (M/M/1 closed form, M/D/1 by simulation).

On the core stack, the read path with burn_ms=4: 4 ms of busy work that holds the app's only event loop after the
database read, so the app is one first-come first-served server with a service time we chose (lesson 5).
Per repeat:
  service    500 sequential requests: the server's own time per request (Server-Timing) and the client's
  capacity   k6 closed loop with 8 users for 15 s: the saturated throughput; the service time S = 1 / capacity
  sweep      open loop from the world's generator at utilisation 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.0 of that capacity,
             30 s per point after 3 s of warm-up, Poisson and then even arrivals; latency from the scheduled arrival
Three repeats, each with its own capacity. Output: runs/knee.json (theory under "theory", calculated, not measured)."""
import json
import math
import random

import numpy as np

import world as W

REPEATS = 3
UTILS = [0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.0]
DUR, WARM = 30.0, 3.0
Q = "burn_ms=4"


def mm1(S, rho, p):
    """M/M/1 time in system (wait + service), exponential with rate mu - lambda: the p-quantile is -ln(1-p) S / (1 - rho)."""
    return S / (1 - rho) * -math.log(1 - p) if rho < 1 else None


def md1_sim(S, rho, n=2_000_000, seed=1):
    """M/D/1 by Lindley's recursion: Poisson arrivals, every service exactly S. Returns mean, p50, p99 (ms)."""
    if rho >= 1:
        return None
    rng = np.random.default_rng(seed)
    gaps = rng.exponential(S / rho, n)
    w = np.empty(n)
    w[0] = 0.0
    # waiting time of customer k+1 = max(0, wait_k + S - gap)
    acc = 0.0
    for k in range(1, n):
        acc = max(0.0, acc + S - gaps[k])
        w[k] = acc
    t = w[n // 10:] + S  # drop the first 10% (start-up)
    return {"mean": round(float(t.mean()), 3), "p50": round(float(np.percentile(t, 50)), 3),
            "p99": round(float(np.percentile(t, 99)), 3)}


def main():
    W.pin_client()
    reps = []
    with W.Lab("core") as lab:
        for rep in range(REPEATS):
            W.log("repeat", rep)
            service = W.run_sequential(500, warmup=100, query=Q, seed=21 + rep)
            s = W.k6(lab, "read.js", {"MODE": "closed", "VUS": 8, "DURATION": "15s", "QUERY": Q}, "knee_cap")
            cap = s["metrics"]["http_reqs"]["rate"]
            r = {"service": service, "capacity_rps": round(cap, 2), "S_ms": round(1000 / cap, 4), "points": []}
            for arrivals in ("poisson", "even"):
                for u in UTILS:
                    rate = round(u * cap, 2)
                    p = W.run_open(rate, DUR, arrivals, seed=100 * rep + int(u * 100), query=Q, warmup=WARM)
                    p["util_target"] = u
                    r["points"].append(p)
                    W.log(arrivals, u, rate, json.dumps({k: p["latency_ms"].get(k) for k in ("mean", "p50", "p99")}),
                          "lag p99", p["send_lag_ms"].get("p99"), "ok", p["success"])
            reps.append(r)
        env = lab.env
    # theory at the median capacity, with the non-queueing part of the client's latency (client total minus the
    # server's own time, single user) added back: calculated, not measured
    S = float(np.median([r["S_ms"] for r in reps]))
    offset = float(np.median([r["service"]["net_and_framework"]["p50"] for r in reps]))
    theory = {"S_ms": round(S, 4), "offset_ms": round(offset, 4), "points": []}
    for u in UTILS:
        t = {"util": u, "mm1": None, "md1": None}
        if u < 1:
            t["mm1"] = {"mean": round(S / (1 - u), 3), "p50": round(mm1(S, u, 0.5), 3), "p99": round(mm1(S, u, 0.99), 3)}
            t["md1"] = md1_sim(S, u)
            t["md1_mean_formula"] = round(S + u * S / (2 * (1 - u)), 3)
        theory["points"].append(t)
    summary = {"capacity_rps": W.med_spread([r["capacity_rps"] for r in reps]),
               "S_ms": W.med_spread([r["S_ms"] for r in reps]),
               "service_server_p50_ms": W.med_spread([r["service"]["total"]["p50"] - r["service"]["net_and_framework"]["p50"] for r in reps])}
    for arrivals in ("poisson", "even"):
        for u in UTILS:
            pts = [next(p for p in r["points"] if p["arrivals"] == arrivals and p["util_target"] == u) for r in reps]
            for k in ("mean", "p50", "p99"):
                summary[f"{arrivals}_{u}_{k}_ms"] = W.med_spread([p["latency_ms"].get(k) for p in pts])
            summary[f"{arrivals}_{u}_send_lag_p99_ms"] = W.med_spread([p["send_lag_ms"].get("p99") for p in pts])
    W.write_run("knee", {"setup": __doc__, "env": env, "repeats": reps, "theory": theory, "summary": summary})


if __name__ == "__main__":
    main()
