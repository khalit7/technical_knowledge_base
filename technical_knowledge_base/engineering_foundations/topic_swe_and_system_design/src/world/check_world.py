"""check_world.py: recompute the canonical numbers and fail on any mismatch (no Docker needed; a few seconds).

  ~/kb_data/swe/venv/bin/python check_world.py [--no-browser]

Checks, in order:
  1. numbers.json and figdata.js equal what build_numbers.py makes from runs/ and published.json now (nothing stale,
     nothing hand-edited);
  2. a second route to the headline numbers, straight from the per-repeat raw summaries in the run files (the median of
     the repeats' own values), and the theory (M/M/1 closed form; the M/D/1 simulation's mean against the
     Pollaczek-Khinchine formula within 3%);
  3. every run file: under 1 MB, made from the current app (its app_hash equals the app folder's hash now), three repeats,
     every container capped in memory and in CPU (a cpus cap or a cpuset), every image pinned by digest (the local app
     image by its image id); no stack file asks for a GPU;
  4. consistency between runs: Little's law on the closed-loop run; the knee (Poisson p99 rising with load, even arrivals
     below Poisson from 70% load, the generator's send lag small against the latencies); the cache's mean equal to
     hit x hit cost + miss x miss cost within 10%; read-after-write stale reads common and read-your-writes stale reads
     zero; the failover's lost writes equal to the acknowledged writes the new primary lacks; the minority etcd node
     refusing writes and linearizable reads; Kafka losing nothing acknowledged;
  5. every file in the world folder under 1 MB and free of em-dashes;
  6. node check_draw.mjs: world_draw.js draws every figure at 390 and 1400 px, light and dark, without overflow, notation
     letters or console errors.
"""
import hashlib
import math
import os
import statistics
import subprocess
import sys

import build_numbers as B

HERE = B.HERE
bad, n = [], 0


def check(ok, what):
    global n
    n += 1
    if not ok:
        bad.append(what)
        print("MISMATCH", what, flush=True)


def close(a, b, rel=5e-3):
    return a is not None and b is not None and abs(a - b) <= rel * max(abs(a), abs(b), 1e-12)


def app_hash_now():
    """The same git-free hash as harness/world.py hash_tree(['app', 'model_stub']), recomputed here."""
    exts = (".py", ".sql", ".yaml", ".yml", ".json", ".txt", ".sh", ".js", "Dockerfile")
    h = hashlib.sha256()
    for base in ("app", "model_stub"):
        items = []
        for root, dirs, files in os.walk(os.path.join(HERE, base)):
            dirs[:] = sorted(d for d in dirs if d not in ("__pycache__", ".pytest_cache"))
            items += [os.path.join(root, f) for f in files if f.endswith(exts) or f in exts]
        for p in sorted(items):
            h.update(os.path.relpath(p, HERE).encode())
            h.update(open(p, "rb").read())
    return h.hexdigest()[:16]


def main():
    N = B.build()
    a, f = B.dumps(N, B.figdata(N))
    check(os.path.exists(os.path.join(HERE, "numbers.json")) and a == open(os.path.join(HERE, "numbers.json")).read(),
          "numbers.json differs from build_numbers.py output (rerun it)")
    check(os.path.exists(os.path.join(HERE, "figdata.js")) and f == open(os.path.join(HERE, "figdata.js")).read(),
          "figdata.js differs from build_numbers.py output (rerun it)")
    med = lambda xs: statistics.median([x for x in xs if x is not None])
    want_hash = app_hash_now()

    # 3. every run file
    for name in B.ORDER:
        d = B.rj(name)
        check(d is not None, f"runs/{name}.json missing")
        if not d:
            continue
        check(os.path.getsize(os.path.join(B.RUNS, name + ".json")) < 1_000_000, f"{name}: run file over 1 MB")
        check(d["app_hash"] == want_hash, f"{name}: made from app {d['app_hash']}, the app is now {want_hash} (rerun it)")
        check(len(d["repeats"]) == 3, f"{name}: {len(d['repeats'])} repeats, not 3")
        envs = list(d["env"].values()) if name == "observe" else [d["env"]]
        for env in envs:
            for svc, c in ((env or {}).get("containers") or {}).items():
                check(c.get("mem_mib"), f"{name}: {svc} has no memory cap")
                check(c.get("cpus") or c.get("cpuset"), f"{name}: {svc} has no CPU cap")
                check("@sha256:" in c["digest"] and ("swe-world-app" in c["image"] or "@sha256:" in c["image"]),
                      f"{name}: {svc} image not pinned by digest: {c['image']}")
    for fn in os.listdir(os.path.join(HERE, "stacks")):
        s = open(os.path.join(HERE, "stacks", fn)).read()
        check("gpus" not in s and "nvidia" not in s and "devices:" not in s, f"stacks/{fn} asks for a device or GPU")

    # 2 and 4, run by run
    rq = B.rj("request")
    if rq:
        R = rq["repeats"]
        check(close(med([r["split"]["total"]["p50"] for r in R]), N["request.split_total_p50_ms"]["value"]), "request split p50 from repeats")
        check(close(med([r["split"]["db"]["p50"] for r in R]), N["request.split_db_p50_ms"]["value"]), "request db p50 from repeats")
        check(close(med([r["closed"]["8"]["rps"] for r in R]), N["request.closed8_rps"]["value"]), "request closed8 rps from repeats")
        check(N["request.split_db_p50_ms"]["value"] < N["request.split_total_p50_ms"]["value"] / 2,
              "request: the database is under half of one read (the framework is most of it)")
        lu = N["request.littles_law_users"]["value"]
        check(abs(lu - 64) / 64 < 0.15, f"Little's law: rps x mean = {lu} users, k6 kept 64")
        check(all(r["send"]["tokens"] == [256] for r in R), "request: every reply streamed 256 tokens")
        check(N["request.send_first_token_p50_ms"]["value"] > 35.1, "request: first token at the client after the stub's 35.1 ms")
    kn = B.rj("knee")
    if kn:
        R, th = kn["repeats"], kn["theory"]
        check(close(th["S_ms"], med([r["S_ms"] for r in R]), 1e-3), "knee S = median of repeats' 1 / capacity")
        for r in R:
            check(close(r["S_ms"], 1000 / r["capacity_rps"], 1e-3), "knee S = 1000 / capacity")
        S = th["S_ms"]
        for t in th["points"]:
            u = t["util"]
            if u >= 1:
                continue
            check(close(t["mm1"]["p99"], S / (1 - u) * math.log(100), 1e-3), f"knee M/M/1 p99 at {u}")
            check(close(t["mm1"]["mean"], S / (1 - u), 1e-3), f"knee M/M/1 mean at {u}")
            check(close(t["md1"]["mean"], S + u * S / (2 * (1 - u)), 0.03), f"knee M/D/1 simulated mean within 3% of the formula at {u}")
        U = [0.3, 0.5, 0.7, 0.8, 0.9, 0.95]
        p99 = [N[f"knee.poisson_{u}_p99_ms"]["value"] for u in U]
        check(all(b >= a * 0.9 for a, b in zip(p99, p99[1:])), f"knee: Poisson p99 rises with load {p99}")
        for u in (0.7, 0.8, 0.9, 0.95):
            check(N[f"knee.even_{u}_p99_ms"]["value"] < N[f"knee.poisson_{u}_p99_ms"]["value"], f"knee: even below Poisson at {u}")
        for u in U:
            check(N[f"knee.poisson_{u}_send_lag_p99_ms"]["value"] < 0.25 * N[f"knee.poisson_{u}_p99_ms"]["value"],
                  f"knee: generator send lag small against p99 at {u}")
        for u in U + [1.0]:
            pts = [next(p for p in r["points"] if p["arrivals"] == "poisson" and p["util_target"] == u) for r in R]
            check(close(med([p["latency_ms"]["p99"] for p in pts]), N[f"knee.poisson_{u}_p99_ms"]["value"]), f"knee p99 at {u} from repeats")
    ca = B.rj("cache")
    if ca:
        for r in ca["repeats"]:
            hit = next(p for p in r["hit_rate"] if p["target"] == 0.99)["latency_ms"]["p50"]
            miss = next(p for p in r["hit_rate"] if p["target"] == 0.0)["latency_ms"]["mean"]
            for p in r["hit_rate"]:
                h = p["measured_hit_rate"]
                check(abs(h - p["target"]) < 0.002, f"cache: measured hit rate {h} is the target {p['target']}")
                pred = h * hit + (1 - h) * miss
                check(abs(p["latency_ms"]["mean"] - pred) <= 0.1 * pred + 0.05, f"cache: mean {p['latency_ms']['mean']} against {pred:.3f} predicted at {h}")
            st = {s["mode"]: s for s in r["stampede"]}
            check(st["none"]["db_queries"] > 50 and st["lock"]["db_queries"] <= 2 and st["singleflight"]["db_queries"] <= 2,
                  f"cache stampede queries {[(m, s['db_queries']) for m, s in st.items()]}")
            check(all(s["ok"] == s["requests"] for s in st.values()), "cache stampede: every request answered")
    rp = B.rj("replica")
    if rp:
        for r in rp["repeats"]:
            check(r["stale_reads"] > 0.5 * r["reads"], f"replica: read-after-write mostly stale ({r['stale_reads']} of {r['reads']})")
            check(r["ryw_stale_reads"] == 0, "replica: read-your-writes never stale")
            fo = r["failover"]
            check(fo["rows_on_new_primary"] == 200 + (fo["acknowledged_after_cut"] - fo["acknowledged_writes_lost"]),
                  "replica: lost writes = acknowledged writes the new primary lacks")
            check(fo["rows_on_old_primary"] == 700, "replica: the old primary had all 700 rows")
            check(r["sync_block"]["blocked_after_10s"], "replica: a synchronous commit blocks while the replica is paused")
    et = B.rj("etcd")
    if et:
        for r in et["repeats"]:
            p = r["partition"]
            check(not p["minority_write"]["ok"] and not p["minority_linearizable_read"]["ok"], "etcd: the minority refuses writes and linearizable reads")
            check(p["minority_serializable_read"]["value"] == "v1", "etcd: a serializable read on the minority answers the old value")
            check(p["healed_read"]["value"] == "from-majority", "etcd: after healing, the old leader has the majority's value")
            check(0.3 < r["kill"]["leader_s"] < 5, f"etcd: new leader {r['kill']['leader_s']} s after the kill")
    kf = B.rj("kafka")
    if kf:
        for r in kf["repeats"]:
            check(r["crash"]["missing"] == 0 and r["crash"]["duplicates"] > 0, f"kafka crash: at-least-once (dups {r['crash']['duplicates']}, missing {r['crash']['missing']})")
            check(r["leader"]["acked_but_missing"] == 0, "kafka leader kill: nothing acknowledged is lost")
            for v, g in r["group"].items():
                if "error" not in g:
                    check(g["missing"] == 0, f"kafka {v}: nothing missing")
    fa = B.rj("faults")
    if fa:
        for r in fa["repeats"]:
            s = {(p["rate"], p["policy"]): p for p in r["slow_db"]}
            check(s[(150, "retries")]["db_attempts_per_request"] > s[(150, "timeout")]["db_attempts_per_request"],
                  "faults: retries add database attempts at 150/s")
    ob = B.rj("observe")
    if ob:
        for r in ob["repeats"]:
            check(r["trace"]["read_traces"] > 0, "observe: Jaeger has read traces")

    # 5. files
    for root, dirs, files in os.walk(HERE):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache")]
        for fn in files:
            p = os.path.join(root, fn)
            check(os.path.getsize(p) < 1_000_000, f"{os.path.relpath(p, HERE)} over 1 MB")
            if fn.endswith((".py", ".md", ".json", ".js", ".mjs", ".html", ".yaml", ".sql", ".sh", ".txt", "Dockerfile")):
                check("\u2014" not in open(p, encoding="utf-8", errors="replace").read(), f"{os.path.relpath(p, HERE)} has an em-dash")

    # 6. the figures
    args = ["node", os.path.join(HERE, "check_draw.mjs")] + (["--no-browser"] if "--no-browser" in sys.argv else [])
    r = subprocess.run(args, capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-500:])
    check(r.returncode == 0, "check_draw.mjs failed:\n" + r.stdout[-1500:] + r.stderr[-500:])
    print(("FAIL" if bad else "OK") + f": {n} checks, {len(bad)} mismatches")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
