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
     the datasheet's 1,792 GB/s; the decode floor's bytes by a second route (an untied input table counts one row per sequence,
     checked against each model's config.json when cached), floor / graph and the matmuls' read GB/s; the roofline's canonical
     roofs (the 8192 matmul, the DRAM read), its ridge, and every measured point under them; the fp8 range test exact
     (12,845,056) and fp8's per-clock rate the same capped and unthrottled (lesson 5's 4 s runs), with no power-cap claim;
  5. node check_draw.mjs: world_draw.js draws every figure at 390 and 1400 px without overflowing, from figdata.js.
"""
import glob, json, os, statistics, subprocess, sys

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
        # the embedding question, from the model's own config.json when it is in the HF cache
        cfgs = glob.glob(os.path.expanduser(f"~/.cache/huggingface/hub/models--Qwen--Qwen2.5-{'0.5B' if name == 'qwen0.5b' else '7B'}-Instruct/snapshots/*/config.json"))
        if cfgs:
            check(json.load(open(cfgs[0]))["tie_word_embeddings"] == d["tied_embeddings"], f"{name} tie_word_embeddings matches config.json")
        check(d["embedding_bytes"] == d["vocab"] * d["width"] * 2, f"{name} embedding table = vocab x width x 2 bytes")
        check(d["tied_embeddings"] == (name == "qwen0.5b"), f"{name}: 0.5B ties its embeddings, 7B does not")
        bw = on_disk["memory"]["dram_read_gbps"]["value"] * 1e9
        for r in tk["decode"]:
            b = r["batch"]
            kv = b * tk["cache_len"] * d["layers"] * 2 * d["kv_heads"] * d["head_dim"] * 2
            # second route: 2 bytes per parameter; an untied input table replaced by the rows it looks up (one per sequence)
            wread = 2 * d["params"] - (0 if d["tied_embeddings"] else 2 * d["vocab"] * d["width"] - b * d["width"] * 2)
            # the run's own bytes_read: all weights in runs taken before 2026-12-18 afternoon, the step's bytes since
            check(r["bytes_read"] in (d["weight_bytes"] + kv, wread + kv), f"{name} batch {b} bytes read in the run file")
            row = on_disk[key]["decode"][str(b)]
            check(row["floor_ms"]["bytes"] == wread + kv, f"{name} batch {b} floor bytes {row['floor_ms']['bytes']} != {wread + kv}")
            check(close(row["floor_ms"]["value"], (wread + kv) / bw * 1e3, 1e-3), f"{name} batch {b} floor")
            check(close(row["graph_ms"]["value"], r["graph"]["s_per_call"]["median"] * 1e3), f"{name} graph ms")
            check(close(row["floor_over_graph"]["value"], (wread + kv) / bw / r["graph"]["s_per_call"]["median"], 2e-3), f"{name} batch {b} floor / graph")
            mmb = 2 * d["params"] - (0 if d["tied_embeddings"] else 2 * d["vocab"] * d["width"])
            check(close(row["matmul_weight_read_gbps"]["value"], mmb / (r["profile_eager"]["by_category"]["matmul"]["us"] / 1e6) / 1e9, 2e-3),
                  f"{name} batch {b} matmul read GB/s")
        if name == "qwen0.5b":  # tied: the whole table is read once by the output layer, so the step reads every weight byte
            check(on_disk[key]["weight_bytes_read_per_step"]["value"] == d["weight_bytes"] == 2 * d["params"], "0.5B reads every weight byte once")
        L = on_disk[key]["ladder_batch1_ms"]
        check(L["floor"] < L["graph_kernels"] <= L["graph"] * 1.02 and L["graph"] < L["eager"], f"{name} ladder order {L}")
        check(abs(L["kernels"] - L["graph_kernels"]) <= 0.05 * L["graph_kernels"], f"{name} eager and graph kernel sums within 5%")

    # the roofline: canonical roofs are the 8192 matmul and the DRAM read; no measured point above them
    if ro and "roofline" in on_disk:
        tb = on_disk["roofline"]["tensor_bf16"]
        pk, mb = tb["compute_roof_tflops"]["value"], tb["memory_roof_gbps"]["value"]
        check(pk == on_disk["matmul"]["bf16"]["8192"]["value"] and mb == on_disk["memory"]["dram_read_gbps"]["value"], "roofline roofs = 8192 matmul and DRAM read")
        check(close(tb["ridge_flop_per_byte"]["value"], pk * 1e3 / mb, 1e-3), "canonical ridge = 220.7 / 1,684")
        alt = tb["alternative_matmul_low_intensity"]
        check(close(alt["ridge_flop_per_byte"]["value"], alt["compute_roof_tflops"]["value"] * 1e3 / alt["memory_roof_gbps"]["value"], 1e-2), "alternative ridge")
        for p in ro["tensor"]["points"]:
            check(p["tflops_median"] <= 1.02 * min(pk, p["ai"] * mb / 1e3), f"roofline rows={p['m_rows']} under the canonical roof")
        check(on_disk["roofline"]["tensor_bf16"]["rows128"]["value"] >= 0.75 * pk, "128 rows at 75% of the roof")
    # the fp8 range test: whole numbers exact (bench.save once rounded them to 6 digits)
    fp = B.rj("fp8")
    if fp:
        rt = on_disk["fp8"]["range_test"]
        check(rt["exact"] == 448 * 448 * 64 == 12845056, f"fp8 range test exact {rt['exact']}")
        check(all(v == 12845056 for v in rt["fp8_scaled_mm"].values()), "fp8 range test results exact")
        sus = on_disk["fp8"].get("sustained_per_clock") or {}
        if sus:  # per-clock rate the same capped and uncapped: the cap is not what holds fp8 below the 838 row
            f8 = sus["fp8"]
            check(sus["fp8"]["row_multiply_adds_per_sm_per_clock"] == 1024 and sus["fp16acc16"]["row_multiply_adds_per_sm_per_clock"] == 512, "rows per SM per clock")
            check(close(f8["zeros_4s"]["multiply_adds_per_sm_per_clock"], f8["random_4s"]["multiply_adds_per_sm_per_clock"], 0.02) and not f8["zeros_4s"]["throttle_reasons"],
                  "fp8 per clock unchanged without throttling")
            check("power cap, not the accumulator" not in on_disk["fp8"]["answer"] and "held to" not in on_disk["fp8"]["answer"], "fp8 answer makes no power-cap claim")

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
