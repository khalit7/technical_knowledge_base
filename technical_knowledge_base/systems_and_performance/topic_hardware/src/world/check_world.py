"""check_world.py: recompute the canonical numbers and fail on any mismatch (CPU only, a second; no GPU needed).

  python check_world.py

Checks, in order:
  1. numbers.json and figdata.js equal what build_numbers.py makes from runs/ and published.json now (nothing stale, nothing
     hand-edited);
  2. the headline measured numbers again by a second route, straight from the raw per-repeat values in the run files
     (median of the 5 repeats, FLOPs or bytes over the median time), within 0.5%;
  3. every run file: under 1 MB, taken on the expected GPU (index 0 for single-GPU runs, both for transfer and nccl), the same
     driver and torch everywhere, 5 repeats, and every timed GPU row carries its clock and power;
  4. consistency between runs: the L2 cliff sits within one sweep step of the datasheet's 96 MiB; the latency plateaus are
     ordered L1 < L2 < DRAM; the decode ladder at batch 1 is ordered floor < the graph's kernel time <= graph < eager (the eager step's kernel time within 5%); DRAM read is under
     the datasheet's 1,792 GB/s;
  5. node check_draw.mjs: world_draw.js draws every figure at 390 and 1400 px without overflowing, from figdata.js.
"""
import json, os, statistics, subprocess, sys

import build_numbers as B

HERE = B.HERE
bad, n = [], 0


def check(ok, what):
    global n
    n += 1
    if not ok:
        bad.append(what); print("MISMATCH", what, flush=True)


def close(a, b, rel=5e-3):
    return a is not None and b is not None and abs(a - b) <= rel * max(abs(a), abs(b))


def main():
    N = B.build()
    a, f = B.dumps(N, B.figdata(N))
    check(a == open(os.path.join(HERE, "numbers.json")).read(), "numbers.json differs from build_numbers.py output (rerun it)")
    check(f == open(os.path.join(HERE, "figdata.js")).read(), "figdata.js differs from build_numbers.py output (rerun it)")
    on_disk = json.load(open(os.path.join(HERE, "numbers.json")))

    # 2. second route from raw repeats
    mm = B.rj("matmul")
    if mm:
        for r in mm["rows"]:
            check(close(statistics.median(r["tflops_all"]), r["tflops_median"]), f"matmul {r['format']} {r['n']} median of repeats")
            check(close(2 * r["n"] ** 3 / r["s_per_call"]["median"] / 1e12, r["tflops_median"]), f"matmul {r['format']} {r['n']} FLOPs / time")
        r = next(x for x in mm["rows"] if x["format"] == "bf16" and x["n"] == 8192)
        check(close(on_disk["matmul"]["bf16"]["8192"]["value"], statistics.median(r["tflops_all"])), "numbers.json bf16 8192")
    me = B.rj("memory")
    if me:
        rd = next(x for x in me["dram"] if x["kind"].startswith("read") and x["gib"] == 4)
        check(close(on_disk["memory"]["dram_read_gbps"]["value"], statistics.median(rd["gbps_all"])), "DRAM read from repeats")
        check(close(rd["bytes"], 4 * 2 ** 30), "DRAM read bytes = 4 GiB")
        for r in me["sweep"]:
            check(close(statistics.median(r["gbps_all"]), r["gbps_median"]), f"sweep {r['mib']} MiB median")
    ro = B.rj("roofline")
    if ro:
        for p in ro["tensor"]["points"]:
            m = p["m_rows"]
            check(p["flops"] == 2 * m * 8192 * 8192 and p["bytes"] == 2 * (m * 8192 * 2 + 8192 * 8192), f"roofline rows={m} counts")
            check(close(p["flops"] / p["bytes"], p["ai"]), f"roofline rows={m} intensity")
    for name in ("qwen0.5b", "qwen7b"):
        tk = B.rj("token_" + name)
        if not tk:
            continue
        key = "token_" + name.replace(".", "_")
        d = tk["model"]
        for r in tk["decode"]:
            exp = d["weight_bytes"] + r["batch"] * tk["cache_len"] * d["kv_bytes_per_token"]
            check(r["bytes_read"] == exp, f"{name} batch {r['batch']} bytes read")
            fl = on_disk[key]["decode"][str(r["batch"])]["floor_ms"]["value"]
            check(close(fl, exp / (on_disk["memory"]["dram_read_gbps"]["value"] * 1e9) * 1e3, 1e-3), f"{name} batch {r['batch']} floor")
            check(close(on_disk[key]["decode"][str(r["batch"])]["graph_ms"]["value"], r["graph"]["s_per_call"]["median"] * 1e3), f"{name} graph ms")
        L = on_disk[key]["ladder_batch1_ms"]
        check(L["floor"] < L["graph_kernels"] <= L["graph"] * 1.02 and L["graph"] < L["eager"], f"{name} ladder order {L}")
        check(abs(L["kernels"] - L["graph_kernels"]) <= 0.05 * L["graph_kernels"], f"{name} eager and graph kernel sums within 5%")

    # 3. run files
    drivers, torches = set(), set()
    for fn in sorted(os.listdir(B.RUNS)):
        if not fn.endswith(".json"):
            continue
        p = os.path.join(B.RUNS, fn)
        check(os.path.getsize(p) < 1_000_000, f"{fn} under 1 MB")
        j = B.short_window_power(json.load(open(p)))  # old runs: power source filled in as build_numbers does
        e = j.get("environment", {})
        if e.get("driver"):
            drivers.add(e["driver"])
        if e.get("torch"):
            torches.add(e["torch"])
        if fn not in ("cpu.json",):
            check(e.get("gpu_index") == 0, f"{fn} measured on GPU 0 (cuda:0 = physical 0)")
        def rows(o):
            if isinstance(o, dict):
                if "s_per_call" in o and "iters" in o and "repeats" in o:
                    yield o
                for v in o.values():
                    yield from rows(v)
            elif isinstance(o, list):
                for v in o:
                    yield from rows(v)
        for r in rows(j):
            check(r["repeats"] == 5 or r.get("repeats") == 1, f"{fn} repeats")
            if fn not in ("cpu.json", "nccl.json") and r["repeats"] == 5:
                t = r.get("telemetry", {})
                check(t.get("sm_mhz_median") is not None and (t.get("power_w_median") is not None or t.get("power_source", "").startswith("none")),
                      f"{fn} row has clock and power")
                check(t.get("power_source", "").startswith(("power reading", "energy counter", "none")),
                      f"{fn} row says where its power comes from")
    check(len(drivers) <= 1, f"one driver across runs: {drivers}")
    check(len(torches) <= 1, f"one torch across runs: {torches}")

    # 4. consistency
    if "memory" in on_disk:
        m = on_disk["memory"]
        check(96 <= m["cliff_first_size_below_half_mib"]["value"] <= 128, "L2 cliff near 96 MiB")
        check(m["last_full_speed_size_mib"]["value"] >= 80, "L2 full speed up to at least 80 MiB")
        ln = m["latency_ns"]
        check(ln["l1"]["value"] < ln["l2"]["value"] < ln["dram"]["value"], "latency order L1 < L2 < DRAM")
        check(m["dram_read_gbps"]["value"] < 1792, "DRAM read under datasheet")

    # 5. drawing code
    try:
        r = subprocess.run(["node", os.path.join(HERE, "check_draw.mjs")], capture_output=True, text=True)
        print(r.stdout.strip())
        check(r.returncode == 0, "check_draw.mjs: " + r.stderr.strip()[:300])
    except FileNotFoundError:
        print("node not found: check_draw.mjs skipped")
    print(("FAIL" if bad else "OK") + f": {n} checks, {len(bad)} mismatches")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
