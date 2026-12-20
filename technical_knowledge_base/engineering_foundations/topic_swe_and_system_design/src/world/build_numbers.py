"""build_numbers.py: the canonical numbers (numbers.json) and the figure data (figdata.js) from the run files and
published.json. Nothing in numbers.json is typed by hand: rerun this after any run, then check_world.py.

numbers.json: {"about": ..., "published": <published.json>, "<run>.<key>": {"value", "unit", "spread", "repeats",
"source"}, ...}. A value is the median of the repeats; spread is (max - min) / median over the repeats; repeats lists
the per-repeat values. Keys come from each run file's "summary" (see the run scripts' docstrings for what each measures)
plus a few derived numbers (marked "derived", with their formula)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
ORDER = ["request", "knee", "replica", "cache", "faults", "observe", "etcd", "kafka", "guest"]


def rj(name):
    p = os.path.join(RUNS, name + ".json")
    return json.load(open(p)) if os.path.exists(p) else None


def unit_of(key):
    for suf, u in (("_ms", "ms"), ("_ms_p50", "ms"), ("_ms_p99", "ms"), ("_msgs_s", "messages/s"), ("_s", "s"),
                   ("_rps", "requests/s"), ("_success", "fraction"), ("_per_request", "attempts per request"),
                   ("_rate", "per second"), ("_cv", "ratio (standard deviation / mean)")):
        if key.endswith(suf):
            return u
    return ""


def build():
    N = {"about": ("The SWE and system design course's canonical numbers, made by build_numbers.py from runs/*.json and "
                   "published.json; checked by check_world.py. Measured on this machine (AMD Ryzen 9 9950X, CPU only, "
                   "Docker with capped containers), rough timings on a shared machine: quote the value with its spread.")}
    pub = json.load(open(os.path.join(HERE, "published.json"))) if os.path.exists(os.path.join(HERE, "published.json")) else {}
    N["published"] = pub
    # measured but not canonical: the replica's state right after a 1 s burst is a race (catch-up 0.1 to 236 ms over
    # the repeats); kept in runs/replica.json, left out here so no page quotes it
    SKIP = {"replica.burst_replay_lag_ms", "replica.burst_catch_up_ms"}
    for name in ORDER:
        d = rj(name)
        if not d:
            continue
        for k, v in d["summary"].items():
            key = f"{name}.{k}"
            if key in SKIP:
                continue
            if isinstance(v, dict) and "median" in v:
                N[key] = {"value": v["median"], "unit": unit_of(k), "spread": v["spread"], "repeats": v["repeats"],
                          "source": f"runs/{name}.json"}
            else:
                N[key] = {"value": v, "unit": unit_of(k), "source": f"runs/{name}.json"}
    # derived numbers
    if "request.closed64_rps" in N:
        users, rps, avg = 64, N["request.closed64_rps"]["value"], N["request.closed64_avg_ms"]["value"]
        N["request.littles_law_users"] = {"value": round(rps * avg / 1000, 1), "unit": "users",
                                          "derived": "Little's law: requests in flight = throughput x mean time in system "
                                                     "(closed64_rps x closed64_avg_ms / 1000); k6 kept 64 in flight",
                                          "source": "runs/request.json"}
    kn = rj("knee")
    if kn:
        th = kn["theory"]
        N["knee.theory_S_ms"] = {"value": th["S_ms"], "unit": "ms", "derived": "1 / median capacity", "source": "runs/knee.json"}
        N["knee.theory_offset_ms"] = {"value": th["offset_ms"], "unit": "ms",
                                      "derived": "median over repeats of the single-user client time minus the server's own time (network, framework, client)",
                                      "source": "runs/knee.json"}
        for t in th["points"]:
            if t["mm1"]:
                for model in ("mm1", "md1"):
                    for k in ("mean", "p50", "p99"):
                        N[f"knee.theory_{model}_{t['util']}_{k}_ms"] = {
                            "value": round(t[model][k] + th["offset_ms"], 3), "unit": "ms", "source": "runs/knee.json",
                            "derived": ("M/M/1 closed form" if model == "mm1" else "M/D/1 simulated, Lindley recursion, 2,000,000 arrivals, seed 1")
                                       + " at the measured S, plus the offset; calculated, not measured"}
    return N


def figdata(N):
    v = lambda k: N[k]["value"] if k in N else None
    F = {}
    if "request.split_total_p50_ms" in N:
        F["request"] = {"total_p50": v("request.split_total_p50_ms"), "net_p50": v("request.split_net_p50_ms"),
                        "app_p50": v("request.split_app_p50_ms"), "db_p50": v("request.split_db_p50_ms"),
                        "pg_alone_p50": v("request.pg_alone_p50_ms"), "closed8_rps": v("request.closed8_rps"),
                        "first_token_p50": v("request.send_first_token_p50_ms"), "send_total_p50": v("request.send_total_p50_ms")}
    kn = rj("knee")
    if kn:
        U = [0.3, 0.5, 0.7, 0.8, 0.9, 0.95]
        K = {}
        for arr in ("poisson", "even"):
            for k in ("p50", "p99", "mean"):
                K[f"{arr}_{k}"] = [[u, v(f"knee.{arr}_{u}_{k}_ms")] for u in U + [1.0]]
        for model in ("mm1", "md1"):
            for k in ("p50", "p99", "mean"):
                K[f"{model}_{k}"] = [[u, v(f"knee.theory_{model}_{u}_{k}_ms")] for u in U]
        K["capacity_rps"], K["S_ms"] = v("knee.capacity_rps"), v("knee.S_ms")
        F["knee"] = K
    if "cache.hit_0.0_mean_ms" in N:
        H = [0.0, 0.5, 0.8, 0.9, 0.95, 0.99]
        F["cache"] = {k: [[h, v(f"cache.hit_{h}_{k}_ms")] for h in H] for k in ("mean", "p50", "p99")}
        F["cache"]["stampede"] = {m: {"db_queries": v(f"cache.stampede_{m}_db_queries"), "wall_ms": v(f"cache.stampede_{m}_wall_ms")}
                                  for m in ("none", "lock", "singleflight")}
    if "replica.lag_p50_ms" in N:
        F["replica"] = {k: v("replica." + k) for k in ("lag_p50_ms", "stale_reads", "ryw_stale_reads", "failover_lost", "ryw_wait_p50_ms")}
    if "etcd.kill_new_leader_s" in N:
        F["etcd"] = {k: v("etcd." + k) for k in ("kill_new_leader_s", "partition_new_leader_s", "partition_first_write_s")}
    if "faults.slow_150_retries_success" in N:
        F["faults"] = {f"{r}_{p}": v(f"faults.slow_{r}_{p}_success") for r in (40, 100, 150)
                       for p in ("timeout", "retries", "retries_budget", "breaker")}
    if "kafka.crash_duplicates" in N:
        F["kafka"] = {k: v("kafka." + k) for k in ("crash_duplicates", "crash_first_message_s", "leader_partition0_gap_s",
                                                    "eager_worst_delay_s", "cooperative_worst_delay_s")}
    return F


def dumps(N, F):
    return (json.dumps(N, indent=1, sort_keys=False) + "\n",
            "window.SWW_FIG=" + json.dumps(F, separators=(",", ":")) + ";\n")


if __name__ == "__main__":
    N = build()
    a, f = dumps(N, figdata(N))
    open(os.path.join(HERE, "numbers.json"), "w").write(a)
    open(os.path.join(HERE, "figdata.js"), "w").write(f)
    print(f"numbers.json: {len(N) - 2} numbers; figdata.js: {len(f)} bytes")
