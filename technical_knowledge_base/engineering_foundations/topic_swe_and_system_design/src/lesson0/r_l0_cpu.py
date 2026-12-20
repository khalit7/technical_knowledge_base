"""Lesson 0's own run: which part of the app is full when its throughput stops growing?

The world's run (a) (world/runs/request.json) found 3,769 reads a second with 8 users and 3,712 with 64: the same
throughput, so some part is full. This run repeats those two closed loops (k6, the world's harness/k6/read.js, 15 s each,
on the core stack: the app v3 alone on core 14, one uvicorn worker, a pool of 10; Postgres 17.6 on cores 8 and 9; the
stub on core 10) and reads each container's CPU time from its cgroup (cpu.stat, usage_usec) before and after, so
CPU time / wall time is how busy each container was, and CPU time / requests is the CPU work per read.
Three repeats in one stack. Output: l0_cpu.json beside this file. Run with the world's venv:
  OWNER=swe-l0 ~/kb_data/swe/venv/bin/python r_l0_cpu.py
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "world", "harness"))
os.environ.setdefault("OWNER", "swe-l0")
import world as W  # noqa: E402

REPEATS = 3


def usage_usec(cid):
    out = W.docker(f"exec {cid} cat /sys/fs/cgroup/cpu.stat")
    return int(next(l.split()[1] for l in out.splitlines() if l.startswith("usage_usec")))


def main():
    W.pin_client()
    reps = []
    with W.Lab("core") as lab:
        ids = {s: lab.container(s) for s in ("app", "pg", "stub")}
        for rep in range(REPEATS):
            r = {}
            for vus in (8, 64):
                u0 = {s: usage_usec(c) for s, c in ids.items()}
                t0 = time.perf_counter()
                s = W.k6(lab, "read.js", {"MODE": "closed", "VUS": vus, "DURATION": "15s"}, f"l0_closed_{vus}")
                wall = time.perf_counter() - t0
                u1 = {s2: usage_usec(c) for s2, c in ids.items()}
                m = s["metrics"]
                n = m["http_reqs"]["count"]
                cpu_s = {k: (u1[k] - u0[k]) / 1e6 for k in ids}
                r[str(vus)] = {"users": vus, "requests": n, "rps": round(m["http_reqs"]["rate"], 1),
                               "k6_wall_s": round(wall, 2), "cpu_s": {k: round(v, 3) for k, v in cpu_s.items()},
                               "cpu_ms_per_read": {k: round(v * 1000 / n, 4) for k, v in cpu_s.items()}}
                W.log(rep, vus, json.dumps(r[str(vus)]))
            reps.append(r)
        env = lab.env
    pick = lambda f: W.med_spread([f(x) for x in reps])
    summary = {}
    for vus in ("8", "64"):
        summary[f"closed{vus}_rps"] = pick(lambda x: x[vus]["rps"])
        for k in ("app", "pg", "stub"):
            summary[f"closed{vus}_{k}_cpu_ms_per_read"] = pick(lambda x: x[vus]["cpu_ms_per_read"][k])
    out = {"setup": __doc__, "date": time.strftime("%Y-%m-%d %H:%M:%S"), "app_hash": W.app_hash(), "machine": W.machine(),
           "env": env, "repeats": reps, "summary": summary,
           "note": "k6_wall_s includes k6's container start (a second or two), so busy share = cpu_ms_per_read x rps / 1000 is the honest one"}
    json.dump(out, open(os.path.join(HERE, "l0_cpu.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
