"""build_numbers.py: write numbers.json (every number a lesson may quote, each with its unit and source, measured ones with the
SM clock and power they were taken at) and figdata.js (the small data world_draw.js draws), from runs/*.json and published.json.

  python build_numbers.py        # CPU, under a second
check_world.py rebuilds both in memory and fails if the files on disk differ (nothing stale, nothing hand-edited), then
re-derives the headline numbers from the run files by a second, independent route.
Rounding: values keep 4 significant digits here; prose rounds further, never this file.
"""
import json, math, os, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")


SHORT_WINDOW_S, ENERGY_MIN_S = 1.0, 0.2  # bench.py's thresholds


def short_window_power(o):
    """Runs taken before bench.py chose the power source itself (no telemetry.power_source): a timed window under 1 s reports
    the energy counter's average instead of the sampled reading (which lags about a second and still shows the previous
    run), and no power under 0.2 s. In those runs the sampling thread also read the counter every 20 ms, which makes this
    board's counter read low (README.md, protocol item 4), so such values are marked as lower bounds."""
    if isinstance(o, dict):
        t, e = o.get("telemetry"), o.get("energy")
        if isinstance(t, dict) and t and isinstance(e, dict) and "power_source" not in t and e.get("wall_s") is not None:
            if e["wall_s"] < SHORT_WINDOW_S:
                t["power_w_sampled"] = t.get("power_w_median")
                ok = e["wall_s"] >= ENERGY_MIN_S and e.get("avg_w") is not None
                t["power_w_median"] = round(e["avg_w"], 1) if ok else None
                t["power_source"] = ("energy counter, polled every 20 ms in this run: a lower bound" if ok
                                     else "none (window too short)")
            else:
                t["power_source"] = "power reading"
        for v in o.values():
            short_window_power(v)
    elif isinstance(o, list):
        for v in o:
            short_window_power(v)
    return o


def decode_bytes(d, batch, cache_len):
    """DRAM bytes one decode step must read at least: every weight that is multiplied, once, plus the KV cache.
    The input embedding table is only looked up (one row per sequence), so when it is not tied to the output layer
    (Qwen2.5-7B: tie_word_embeddings false) only `batch` of its rows count, not the table. When it is tied (Qwen2.5-0.5B)
    the output layer multiplies by the whole table, which holds the looked-up rows too, so the table counts once.
    d: a run file's model block (token_lib.describe). Returns (weight bytes read, KV-cache bytes read)."""
    w = d["weight_bytes"]
    if not d["tied_embeddings"]:
        w += -d["embedding_bytes"] + batch * (d["embedding_bytes"] // d["vocab"])
    return w, batch * cache_len * d["kv_bytes_per_token"]


def matmul_bytes(d):
    """Weight bytes the step's matmuls read: every weight except an untied input table."""
    return d["weight_bytes"] - (0 if d["tied_embeddings"] else d["embedding_bytes"])


def rj(name):
    p = os.path.join(RUNS, name + ".json")
    return short_window_power(json.load(open(p))) if os.path.exists(p) else None


def sig(x, n=4):
    if x is None or isinstance(x, (bool, str)) or x == 0:
        return x
    if isinstance(x, int) and abs(x) < 1e15:
        return x
    return float(f"{x:.{n}g}")


def M(value, unit, source, tel=None, spread=None, **extra):
    """One measured number: value, unit, source, and the conditions (median SM clock, median power, max temperature)."""
    d = {"value": sig(value), "unit": unit, "source": source}
    if tel:
        d["sm_mhz"] = sig(tel.get("sm_mhz_median"))
        d["power_w"] = sig(tel.get("power_w_median"))
        if tel.get("power_source", "power reading") != "power reading":
            d["power_source"] = tel["power_source"]
        if tel.get("temp_c_max") is not None:
            d["temp_c_max"] = tel.get("temp_c_max")
    if spread is not None:
        d["spread"] = sig(spread, 2)
    for k, v in extra.items():
        d[k] = sig(v) if isinstance(v, float) else v
    return d


def C(value, unit, formula, **extra):
    """One calculated number (never call it measured)."""
    d = {"value": sig(value), "unit": unit, "calculated": formula}
    d.update({k: sig(v) if isinstance(v, float) else v for k, v in extra.items()})
    return d


def med(xs):
    return statistics.median(xs)


def fit_alpha_beta(points):
    """Fit t = a + n / B to (bytes, seconds) points, minimising the relative error (weights 1/t^2), so the small messages
    that set the latency count as much as the large ones that set the bandwidth. Returns (a seconds, B bytes per second)."""
    S = [[0.0, 0.0], [0.0, 0.0]]; R = [0.0, 0.0]
    for n, t in points:
        w = 1.0 / (t * t)
        S[0][0] += w; S[0][1] += w * n; S[1][1] += w * n * n
        R[0] += w * t; R[1] += w * n * t
    S[1][0] = S[0][1]
    det = S[0][0] * S[1][1] - S[0][1] * S[1][0]
    a = (R[0] * S[1][1] - S[0][1] * R[1]) / det
    slope = (S[0][0] * R[1] - S[1][0] * R[0]) / det
    return a, 1 / slope


def build():
    N = {"about": "Canonical numbers of the hardware course's running world, the bench (README.md). Written by build_numbers.py "
                  "from runs/*.json (measured on this machine) and published.json (vendor pages and papers); checked by check_world.py. "
                  "Measured entries carry their source run file, the median SM clock (MHz) and median board power (W) during the "
                  "timed repeats, and the spread of the 5 repeats ((max - min) / median). Timings are rough: a shared machine, one "
                  "RTX 5090 (GPU 0, 600 W board limit) unless stated. Calculated entries say how. Quote from here; round in prose."}
    N["published"] = json.load(open(os.path.join(HERE, "published.json")))
    ds = N["published"]["bench_datasheet"]
    boost = ds["boost_clock_mhz"]

    # ------------------------------------------------------------ the machine
    mm = rj("matmul")
    env = mm["environment"] if mm else {}
    N["bench"] = {"_source": "runs/*.json environment blocks (torch.cuda.get_device_properties, NVML) and published.json",
                  "gpu": env.get("gpu_name"), "gpus_in_box": 2, "sm_count": env.get("sm_count"), "l2_bytes": env.get("l2_bytes"),
                  "total_memory_bytes": env.get("total_memory_bytes"), "compute_capability": env.get("compute_capability"),
                  "driver": env.get("driver"), "torch": env.get("torch"), "cuda_runtime": env.get("cuda_runtime"),
                  "triton": env.get("triton"), "power_limit_w_gpu0": env.get("power_limit_w"), "power_limit_w_gpu1": 575,
                  "power_limit_note": "GPU 0's board allows 600 W, GPU 1's 575 W (board defaults; both accept 400 to 600 W, changing needs root): all single-GPU numbers are GPU 0's",
                  "max_sm_mhz": env.get("max_sm_mhz"), "max_mem_mhz": env.get("max_mem_mhz"),
                  "datasheet_boost_mhz": boost, "cpu": "AMD Ryzen 9 9950X, 16 cores / 32 threads", "ram_gib": 60,
                  "pcie": "each GPU PCIe Gen 5 x8 through the CPU's host bridge; no NVLink, no peer-to-peer"}

    # ------------------------------------------------------------ (a) matmul
    if mm:
        src = "runs/matmul.json"
        byf = {}
        for r in mm["rows"]:
            byf.setdefault(r["format"], {})[r["n"]] = r
        out = {"_source": src + " (square n x n x n, torch/cuBLAS, FLOPs = 2 n^3; peak_at_clock = datasheet dense peak x measured clock / 2,407 MHz)"}
        for f, rows in byf.items():
            g = {}
            for n, r in rows.items():
                g[str(n)] = M(r["tflops_median"], "TFLOP/s", src, r["telemetry"], r["s_per_call"]["spread"],
                              us=r["us_median"], peak_at_clock=r["peak_at_clock"], fraction_of_peak_at_clock=r["fraction_of_peak_at_clock"])
            out[f] = g
        out["peak_dense_at_boost"] = mm["peaks_dense_at_boost"]
        fine = mm["fine"]
        al = [r for r in fine if r["n"] % 16 == 0]
        odd = [r for r in fine if r["n"] % 8]
        ta = [r["tflops_median"] for r in al]
        out["bf16_fine_3840_4352"] = {"aligned_min": M(min(ta), "TFLOP/s", src, None, n=al[ta.index(min(ta))]["n"]),
                                      "aligned_max": M(max(ta), "TFLOP/s", src, None, n=al[ta.index(max(ta))]["n"]),
                                      "unaligned_median": M(med([r["tflops_median"] for r in odd]), "TFLOP/s", src, None, sizes=[r["n"] for r in odd]),
                                      "n4096": M(next(r["tflops_median"] for r in fine if r["n"] == 4096), "TFLOP/s", src, None),
                                      "note": ("sizes that are multiples of 16 stay within a few percent of each other (cuBLAS picks tiles well); "
                                               "sizes that are not a multiple of 8 elements (4095, 4097, ...) lose the 16-byte-aligned kernels "
                                               "and run at about half speed")}
        b = byf["bf16"][8192]
        out["unit_of_work_8192_bf16_ms"] = M(b["us_median"] / 1e3, "ms", src, b["telemetry"], b["s_per_call"]["spread"],
                                             flops=2 * 8192 ** 3)
        out["unit_of_work_flops"] = C(2 * 8192 ** 3, "FLOP", "2 x 8192^3")
        N["matmul"] = out

    fp = rj("fp8")
    if fp:
        v = fp["verdict"]
        src = "runs/fp8.json"
        fr = [r["tflops_median"] / (419.0 * r["telemetry"]["sm_mhz_median"] / boost) for k, r in fp["variants"].items() if k.startswith("fp8")]
        fr16 = [r["tflops_median"] / (838.0 * r["telemetry"]["sm_mhz_median"] / boost) for k, r in fp["variants"].items() if k.startswith("fp8")]
        rng8 = f"{min(fr):.2f} to {max(fr):.2f}"
        fv = fp["variants"]
        f16 = fv["fp16_fp16acc"]["tflops_median"] / (419.0 * fv["fp16_fp16acc"]["telemetry"]["sm_mhz_median"] / boost)
        fbf = fv["bf16"]["tflops_median"] / (209.5 * fv["bf16"]["telemetry"]["sm_mhz_median"] / boost)
        sms = ds["sms"]
        ma = lambda tflops, mhz: tflops * 1e12 / 2 / (sms * mhz * 1e6)  # multiply-adds per SM per clock
        row_ma = lambda row: ma(row, boost)                               # 838 -> 1,024; 419 -> 512; 209.5 -> 256
        # the sustained (4 s window) and all-zero-data runs of lesson 5 (number_formats_in_silicon), the evidence on the power cap
        l5dir = os.path.join(HERE, "..", "..", "number_formats_in_silicon", "src", "runs")
        l5f, l5z = (os.path.join(l5dir, x) for x in ("l5_formats.json", "l5_zeros.json"))
        sus = {}
        if os.path.exists(l5f) and os.path.exists(l5z):
            S, Z = json.load(open(l5f))["sustained"], json.load(open(l5z))["zeros"]
            for k, row in (("fp8", 838.0), ("fp16acc16", 419.0), ("bf16", 209.5)):
                s, z = S[k], Z[k]
                sus[k] = {"row_tflops_at_2407": row, "row_multiply_adds_per_sm_per_clock": sig(row_ma(row)),
                          "random_4s": {"multiply_adds_per_sm_per_clock": sig(ma(s["tflops"], s["sm_mhz_median"])),
                                        "fraction_of_row": sig(ma(s["tflops"], s["sm_mhz_median"]) / row_ma(row), 3),
                                        "tflops": sig(s["tflops"]), "sm_mhz": s["sm_mhz_median"], "power_w": s["power_w_median"],
                                        "throttle_reasons": s["throttle_reasons"]},
                          "zeros_4s": {"multiply_adds_per_sm_per_clock": sig(ma(z["tflops"], z["sm_mhz_median"])),
                                       "fraction_of_row": sig(ma(z["tflops"], z["sm_mhz_median"]) / row_ma(row), 3),
                                       "tflops": sig(z["tflops"]), "sm_mhz": z["sm_mhz_median"], "power_w": z["power_w_median"],
                                       "throttle_reasons": z["throttle_reasons"]}}
        clk_gap = {k: sus[k]["random_4s"]["sm_mhz"] - fv[v]["telemetry"]["sm_mhz_median"]
                   for k, v in (("fp8", "fp8_out_bf16"), ("fp16acc16", "fp16_fp16acc"), ("bf16", "bf16")) if k in sus}
        if sus:
            f8, h16 = sus["fp8"], sus["fp16acc16"]
            cap_text = ("It is not the 600 W cap that holds per-tensor fp8 below the 838 row: over 4 s windows (lesson 5's runs) it does "
                        f"{f8['random_4s']['multiply_adds_per_sm_per_clock']:.0f} multiply-adds per SM per clock on random data at "
                        f"{f8['random_4s']['power_w']:.0f} W ({', '.join(f8['random_4s']['throttle_reasons']) or 'no throttling'}) and "
                        f"{f8['zeros_4s']['multiply_adds_per_sm_per_clock']:.0f} on all-zero data at {f8['zeros_4s']['power_w']:.0f} W with "
                        f"{'no throttling' if not f8['zeros_4s']['throttle_reasons'] else ', '.join(f8['zeros_4s']['throttle_reasons'])}: "
                        f"{f8['zeros_4s']['multiply_adds_per_sm_per_clock'] / f8['row_multiply_adds_per_sm_per_clock']:.0%} of the row's "
                        f"{f8['row_multiply_adds_per_sm_per_clock']:,.0f} either way, a per-clock "
                        "limit of this kernel path whose cause is not known (no hardware counters here). FP16 with FP16 accumulate does "
                        f"{h16['random_4s']['fraction_of_row']:.0%} of its 419 row per clock over 4 s; this run's {f16:.0%} came from a short window's "
                        "clock reading. ")
        else:
            cap_text = "(lesson 5's sustained and zeros runs not found: no verdict on what holds fp8 below the 838 row) "
        N["fp8"] = {"_source": src + ("; the per-clock verdict from ../../number_formats_in_silicon/src/runs/l5_formats.json (sustained) "
                                      "and l5_zeros.json (all-zero data), 4 s windows" if sus else ""),
                    "fp8_over_fp32acc_row_at_clock_range": [sig(min(fr), 3), sig(max(fr), 3)],
                    "fp8_over_fp16acc_row_at_clock_range": [sig(min(fr16), 3), sig(max(fr16), 3)],
                    "short_window_note": ("this run's windows last 1.2 to 1.3 s and its median clocks are not the sustained clocks: "
                                          "under the power cap a short window's NVML clock reading differs from a 4 s window's by hundreds of MHz "
                                          "(here " + ", ".join(f"{k} {v:+.0f} MHz" for k, v in clk_gap.items()) + " from this run to lesson 5's 4 s window), "
                                          "so the *_at_clock fractions here are rough; take per-clock rates only from sustained windows (sustained_per_clock)"),
                    "answer": ("torch._scaled_mm on the RTX 5090 runs cuBLAS kernel nvjet_sm120_qqtst (read as A, B, C, compute, D with q = e4m3, t = bf16, "
                               "s = fp32: an FP32 compute type; the letter code is inferred from the names, the numerics below confirm it) and "
                               "accumulates in FP32: 448 x 448 products summed over K=64 come out exact (12,845,056, far beyond FP16's 65,504), and "
                               "2^16 + 2^-7 survives (23 fraction bits, FP32's). Yet it runs faster than the whitepaper's 'FP8 with FP32 accumulate' "
                               "dense peak allows at the measured clock (419 x clock / 2,407 MHz): " + rng8 + " times that row across the three fp8 variants "
                               "(short windows)" + (f", {f8['random_4s']['multiply_adds_per_sm_per_clock'] / 512:.2f} times its 512 multiply-adds per SM per clock over 4 s" if sus else "") +
                               ". So that row does not bind here; why is not known. " + cap_text +
                               "The half-rate GeForce restriction is real for FP16/BF16 with FP32 accumulate: bf16 never exceeds the 209.5 row at its clock" +
                               (f" ({sus['bf16']['random_4s']['fraction_of_row']:.0%} of it over 4 s)." if sus else ".")),
                    "sustained_per_clock": sus,
                    "fp16acc16_fraction_of_419_row_at_clock": sig(f16, 3), "bf16_fraction_of_209_row_at_clock": sig(fbf, 3),
                    "fp8_tflops": M(v["fp8_tflops"], "TFLOP/s", src, {"sm_mhz_median": v["sm_mhz"], "power_w_median": v["power_w"]}),
                    "fraction_of_fp32acc_row_at_clock": sig(v["fraction_of_fp32acc_peak"]),
                    "fraction_of_fp16acc_row_at_clock": sig(v["fraction_of_fp16acc_peak"]),
                    "kernels": {k: r["kernels"][-1]["name"][:90] for k, r in fp["variants"].items()},
                    "tflops_per_ghz": {k: sig(r["tflops_per_ghz"]) for k, r in fp["variants"].items()},
                    "datasheet_tflops_per_ghz": {k: sig(x) for k, x in fp["datasheet_tflops_per_ghz"].items()},
                    "range_test": fp["range_test"], "mantissa_test": fp["mantissa_test"],
                    "precision_test": fp["precision_test"]}

    # ------------------------------------------------------------ (b) CPU
    cpu = rj("cpu")
    if cpu:
        src = "runs/cpu.json"
        pick = {(r["lib"], r["dtype"], r["n"], r["threads"]): r for r in cpu["rows"]}

        def cm(lib, dt, n, th):
            r = pick[(lib, dt, n, th)]
            return M(r["gflops_median"], "GFLOP/s", src, None, r["s_per_call"]["spread"], core_mhz=r["core_mhz_median"],
                     flops_per_clock_per_core=r["flops_per_clock_per_core"], threads=th, n=n, lib=lib)
        best8 = max((r for r in cpu["rows"] if r["lib"] == "numpy" and r["threads"] == 8), key=lambda r: r["gflops_median"])
        N["cpu"] = {"_source": src + " (threads pinned to cores 0 to 7, one per physical core; at most 8 by the safety rules)",
                    "fp32_1_thread_2048": cm("numpy", "fp32", 2048, 1), "fp32_8_threads_2048": cm("numpy", "fp32", 2048, 8),
                    "fp32_8_threads_best": cm("numpy", "fp32", best8["n"], 8),
                    "fp32_torch_mkl_8_threads_2048": cm("torch", "fp32", 2048, 8),
                    "bf16_torch_onednn_8_threads_2048": cm("torch", "bf16", 2048, 8),
                    "fp32_16_cores_estimate": C(best8["gflops_median"] * 2, "GFLOP/s", "the best 8-thread fp32 rate x 2 (16 cores; scaling 1 to 8 threads measured near-linear; not measured at 16)"),
                    "fp32_peak_16_cores_at_5ghz": C(16 * 64 * 5.0, "GFLOP/s", "16 cores x 64 FLOPs per clock x 5.0 GHz")}
        if mm:
            g = N["matmul"]["bf16"]["8192"]["value"] * 1e3
            N["cpu"]["gpu_bf16_8192_over_cpu_fp32_8_threads"] = C(g / best8["gflops_median"], "x",
                                                                  "matmul.bf16.8192 / cpu.fp32_8_threads_best")

    # ------------------------------------------------------------ (c) memory
    me = rj("memory")
    if me:
        src = "runs/memory.json"
        dr = {(r["kind"], r["gib"]): r for r in me["dram"]}
        rd, cp = dr[("read (sum)", 4)], dr[("copy (read + write)", 4)]
        sw = me["sweep"]
        l2 = [r for r in sw if 8 <= r["mib"] <= 88]
        dram = [r for r in sw if r["mib"] >= 256]
        l2bw, drbw = med([r["gbps_median"] for r in l2]), med([r["gbps_median"] for r in dram])
        half = (l2bw + drbw) / 2
        cliff = next(r["mib"] for r in sw if r["mib"] > 8 and r["gbps_median"] < half)
        last_l2 = max(r["mib"] for r in sw if r["mib"] < cliff and r["gbps_median"] > 0.95 * l2bw)
        ch = me["chase"]
        lat = lambda lo, hi: [c for c in ch if lo <= c["kib"] <= hi]
        L = {"l1": lat(8, 64), "l2": lat(256, 49152), "dram": lat(131072, 1048576)}
        N["memory"] = {"_source": src,
                       "dram_read_gbps": M(rd["gbps_median"], "GB/s", src, rd["telemetry"], rd["s_per_call"]["spread"], what="x.sum() over 4 GiB"),
                       "dram_copy_gbps": M(cp["gbps_median"], "GB/s", src, cp["telemetry"], cp["s_per_call"]["spread"], what="b.copy_(a) of 4 GiB, read + write counted"),
                       "dram_read_fraction_of_datasheet": C(rd["gbps_median"] / ds["memory_bandwidth_gbps"], "", "dram_read_gbps / 1,792"),
                       "l2_plateau_gbps": M(l2bw, "GB/s", src, None, what="median read bandwidth over working sets 8 to 88 MiB"),
                       "dram_plateau_gbps": M(drbw, "GB/s", src, None, what="median read bandwidth over working sets 256 MiB to 2 GiB"),
                       "l2_over_dram": C(l2bw / drbw, "x", "l2_plateau_gbps / dram_plateau_gbps"),
                       "cliff_first_size_below_half_mib": M(cliff, "MiB", src, None),
                       "last_full_speed_size_mib": M(last_l2, "MiB", src, None, what="largest working set within 5% of the L2 plateau"),
                       "latency_ns": {k: M(med([c["ns_median"] for c in v]), "ns", src, {"sm_mhz_median": med([c["sm_mhz_median"] for c in v])},
                                           sizes_kib=[c["kib"] for c in v]) for k, v in L.items()},
                       "latency_cycles": {k: M(med([c["cycles_median"] for c in v]), "SM cycles", src, None) for k, v in L.items()}}

    # ------------------------------------------------------------ (d) roofline
    ro = rj("roofline")
    if ro:
        src = "runs/roofline.json"
        t = ro["tensor"]
        pts = {p["m_rows"]: p for p in t["points"]}
        peak, roofbw = N["matmul"]["bf16"]["8192"]["value"], N["memory"]["dram_read_gbps"]["value"]
        bend = next(p["m_rows"] for p in t["points"] if p["tflops_median"] >= 0.75 * peak)
        N["roofline"] = {"_source": src + "; the canonical roofs from runs/matmul.json (the 8192 bf16 matmul) and runs/memory.json (DRAM read)",
                         "tensor_bf16": {"compute_roof_tflops": M(peak, "TFLOP/s", "runs/matmul.json", what="the 8192 bf16 matmul (matmul.bf16.8192)"),
                                         "memory_roof_gbps": M(roofbw, "GB/s", "runs/memory.json", what="DRAM read, x.sum() over 4 GiB (memory.dram_read_gbps)"),
                                         "ridge_flop_per_byte": C(peak * 1e3 / roofbw, "FLOP/byte", "compute roof / memory roof (220.7 TFLOP/s / 1,684 GB/s)"),
                                         "alternative_matmul_low_intensity": {
                                             "note": ("not the canonical roofs: the roofline run's own best matmul rate and the matmul family's median "
                                                      "achieved bandwidth below half that rate, which a slow 16-row kernel (185 us) drags down; "
                                                      "quote only labelled as such"),
                                             "compute_roof_tflops": M(t["compute_roof_tflops"], "TFLOP/s", src, what="best point of the rows sweep"),
                                             "memory_roof_gbps": M(t["memory_roof_gbps"], "GB/s", src, what="median bandwidth of points below half the compute roof"),
                                             "ridge_flop_per_byte": C(t["ridge_flop_per_byte"], "FLOP/byte", "219.1 TFLOP/s / 1,470 GB/s")},
                                         "first_rows_at_75pct_of_roof": M(bend, "rows", src, what="first rows count at 75% of the 220.7 compute roof"),
                                         "rows1": M(pts[1]["tflops_median"], "TFLOP/s", src, pts[1]["telemetry"], us=pts[1]["us_median"], gbps=pts[1]["gbps_median"]),
                                         "rows128": M(pts[128]["tflops_median"], "TFLOP/s", src, pts[128]["telemetry"], us=pts[128]["us_median"], gbps=pts[128]["gbps_median"]),
                                         "us_rows_1_to_128": [sig(pts[m]["us_median"]) for m in (1, 2, 4, 8, 16, 32, 64, 128)]},
                         "cuda_fp32": {"compute_roof_tflops": M(ro["cuda"]["compute_roof_tflops"], "TFLOP/s", src),
                                       "memory_roof_gbps": M(ro["cuda"]["memory_roof_gbps"], "GB/s", src),
                                       "ridge_flop_per_byte": C(ro["cuda"]["ridge_flop_per_byte"], "FLOP/byte", "compute roof / memory roof")}}

    la = rj("launch")
    if la:
        N["launch"] = {"_source": "runs/launch.json",
                       "us_per_kernel_eager": M(la["us_per_kernel_eager"], "us", "runs/launch.json", la["eager"]["telemetry"]),
                       "us_per_kernel_graph": M(la["us_per_kernel_graph"], "us", "runs/launch.json", la["graph"]["telemetry"]),
                       "one_tiny_kernel_gpu_us": M(la["one_kernel_gpu_us"], "us", "runs/launch.json")}

    # ------------------------------------------------------------ (e) the token
    for name in ("qwen0.5b", "qwen7b"):
        tk = rj("token_" + name)
        if not tk:
            continue
        src = f"runs/token_{name}.json"
        bw = N["memory"]["dram_read_gbps"]["value"] * 1e9 if "memory" in N else 1.69e12
        d = tk["model"]
        g = {"_source": src + " and runs/memory.json (the floor)", "model": tk["source"], "params": d["params"],
             "weight_bytes": d["weight_bytes"], "kv_bytes_per_token": d["kv_bytes_per_token"], "layers": d["layers"],
             "width": d["width"], "cache_len": tk["cache_len"], "prompt_tokens": tk["prompt_tokens"],
             "tied_embeddings": d["tied_embeddings"], "embedding_bytes": d["embedding_bytes"],
             "weight_bytes_read_per_step": C(decode_bytes(d, 1, tk["cache_len"])[0], "bytes",
                                             "every multiplied weight once; " + ("the input table is the output layer (tied), counted once"
                                                                                  if d["tied_embeddings"] else
                                                                                  "the untied input table only looked up: one row per sequence (batch 1 here)")),
             "matmul_weight_bytes": C(matmul_bytes(d), "bytes", "weights the matmuls read: all weights" +
                                      ("" if d["tied_embeddings"] else " minus the untied input table")),
             "decode": {}, "prefill": {}}
        for r in tk["decode"]:
            b = r["batch"]
            wb, kvb = decode_bytes(d, b, tk["cache_len"])
            mms = r["profile_eager"]["by_category"]["matmul"]["us"] / 1e6
            row = {"floor_ms": C((wb + kvb) / bw * 1e3, "ms", "(weights read per step + KV cache of 160 positions x batch) / memory.dram_read_gbps; "
                                 "an untied input table counts only its looked-up rows", bytes=wb + kvb, weight_bytes=wb, kv_bytes=kvb),
                   "matmul_weight_read_gbps": C(matmul_bytes(d) / mms / 1e9, "GB/s", "matmul_weight_bytes / the eager step's summed matmul kernel time"),
                   "kernel_ms": M(r["profile_eager"]["kernel_us"] / 1e3, "ms", src, None, kernels=r["profile_eager"]["kernels"],
                                  what="summed GPU kernel time of one eager step (PyTorch profiler)"),
                   "graph_kernel_ms": M(r["profile_graph"]["kernel_us"] / 1e3, "ms", src, None, kernels=r["profile_graph"]["kernels"],
                                        what="summed GPU kernel time of one graph replay (PyTorch profiler)"),
                   "graph_ms": M(r["graph"]["us_median"] / 1e3, "ms", src, r["graph"]["telemetry"], r["graph"]["s_per_call"]["spread"]),
                   "eager_ms": M(r["eager"]["us_median"] / 1e3, "ms", src, r["eager"]["telemetry"], r["eager"]["s_per_call"]["spread"]),
                   "tokens_per_s_graph": M(r["tokens_per_s_graph"], "tokens/s", src),
                   "tokens_per_s_eager": M(r["tokens_per_s_eager"], "tokens/s", src),
                   "by_category_ms": {k: sig(v["us"] / 1e3) for k, v in r["profile_eager"]["by_category"].items()},
                   "kernels_by_category": {k: v["kernels"] for k, v in r["profile_eager"]["by_category"].items()}}
            row["floor_over_graph"] = C(row["floor_ms"]["value"] / row["graph_ms"]["value"], "",
                                        "floor_ms / graph_ms: the graphed step's fraction of the floor's DRAM bandwidth")
            if "eager_default_cache" in r:
                row["eager_default_cache_ms"] = M(r["eager_default_cache"]["us_median"] / 1e3, "ms", src, r["eager_default_cache"]["telemetry"],
                                                  r["eager_default_cache"]["s_per_call"]["spread"],
                                                  kernels=r["profile_eager_default_cache"]["kernels"],
                                                  kernel_ms=r["profile_eager_default_cache"]["kernel_us"] / 1e3,
                                                  what="transformers' default DynamicCache, eager")
            g["decode"][str(b)] = row
        for r in tk["prefill"]:
            g["prefill"][str(r["batch"])] = {"ms": M(r["us_median"] / 1e3, "ms", src, r["telemetry"], r["s_per_call"]["spread"]),
                                             "tokens_per_s": M(r["tokens_per_s"], "tokens/s", src),
                                             "matmul_tflops": M(r["tflops_matmul"], "TFLOP/s", src, None,
                                                                note="2 x body params x tokens + 2 x output-layer params x batch")}
        d1 = g["decode"]["1"]
        g["ladder_batch1_ms"] = {"floor": d1["floor_ms"]["value"], "kernels": d1["kernel_ms"]["value"],
                                 "graph_kernels": d1["graph_kernel_ms"]["value"], "graph": d1["graph_ms"]["value"],
                                 "eager": d1["eager_ms"]["value"],
                                 "eager_default_cache": d1.get("eager_default_cache_ms", {}).get("value")}
        N["token_" + name.replace(".", "_")] = g

    # ------------------------------------------------------------ (f) power
    pw = rj("power")
    if pw:
        src = "runs/power.json"
        s = pw["sustained"]["last_4s"]
        N["power"] = {"_source": src,
                      "idle_w": M(pw["idle"]["power_w_median"], "W", src, pw["idle"]),
                      "sustained_bf16_8192": M(s["tflops_median"], "TFLOP/s", src, s, reasons=s["reasons"], avg_w_from_energy_whole_run=s.get("avg_w_from_energy")),
                      "sustained_first_2s": M(None, "", src, pw["sustained"]["first_2s"], reasons=pw["sustained"]["first_2s"]["reasons"]),
                      "data": [M(x["tflops_median"], "TFLOP/s", src, x, data=x["data"], reasons=x["reasons"], avg_w_from_energy_whole_run=x.get("avg_w_from_energy"))
                               for x in pw["data"]],
                      "joules_per_token": [M(t["steady"]["power_w_median"] / t["tokens_per_s"] * 1e3, "mJ per token", src, t["steady"],
                                             batch=t["batch"], mode=t["mode"], tokens_per_s=t["tokens_per_s"],
                                             how="median board power of the last 4 s / tokens per second over the 8 s run",
                                             from_energy_counter_mj=t["joules_per_token"] * 1e3)
                                           for t in pw["token"]],
                      "energy_counter_note": ("NVML's energy counter on this board under-counts when it is read often: under a steady 600 W load "
                                              "it averages 590 to 612 W when read only at a window's ends, but 506 W when also polled every 50 ms, "
                                              "326 W every 20 ms and 83 W every 1 ms (probe, 2026-12-18). The harness reads it only at window "
                                              "ends. The power reading lags by about a second, so watts here use the reading for windows of a "
                                              "second or more and the counter for shorter ones (telemetry power_source).")}

    # ------------------------------------------------------------ (g) transfers
    tr = rj("transfer")
    if tr:
        src = "runs/transfer.json"
        def at(rows, pinned, n):
            return next(r for r in rows if r["pinned"] == pinned and r["n"] == n)
        G = 2 ** 30
        pts = [(r["n"], r["s_per_call"]["median"]) for r in tr["h2d"] if r["pinned"]]
        a, B = fit_alpha_beta(pts)
        N["transfer"] = {"_source": src, "link": tr["link"], "peer_access": tr["peer_access"],
                         "h2d_pinned_1gib_gbps": M(at(tr["h2d"], True, G)["gbps_median"], "GB/s", src),
                         "h2d_pageable_1gib_gbps": M(at(tr["h2d"], False, G)["gbps_median"], "GB/s", src),
                         "d2h_pinned_1gib_gbps": M(at(tr["d2h"], True, G)["gbps_median"], "GB/s", src),
                         "d2h_pageable_1gib_gbps": M(at(tr["d2h"], False, G)["gbps_median"], "GB/s", src),
                         "pcie5_x8_raw_gbps": C(32 * 8 / 8 * 128 / 130, "GB/s", "32 GT/s x 8 lanes / 8 bits x 128/130 encoding, one direction"),
                         "h2d_pinned_fit": C(None, "", "t = latency + size / bandwidth fitted to the pinned host-to-GPU points (relative error)",
                                             latency_us=a * 1e6, bandwidth_gbps=B / 1e9),
                         "small_16B_gpu_us": M(tr["small"]["gpu_side"]["us_median"], "us", src),
                         "small_16B_round_trip_us": M(tr["small"]["round_trip_s"]["median"] * 1e6, "us", src),
                         "gpu0_to_gpu1_1gib_gbps": M(tr["p2p"][-1]["gbps_median"], "GB/s", src, None, tr["p2p"][-1]["s_per_call"]["spread"]),
                         "gpu0_to_gpu1_1mib_gbps": M(tr["p2p"][0]["gbps_median"], "GB/s", src)}

    nc = rj("nccl")
    if nc:
        src = "runs/nccl.json"
        out = {"_source": src, "nccl_version": nc["nccl_version"], "transport_log_lines": nc.get("transport_log_lines")}
        for op in ("all_reduce", "all_gather"):
            rows = nc[op]
            floor = med([r["us_median"] for r in rows if r["bytes"] <= 16 * 2 ** 10])
            plat = med([r["busbw_gbps"] for r in rows if r["bytes"] >= 16 * 2 ** 20])
            a, B = fit_alpha_beta([(r["bytes"], r["s_per_call"]["median"]) for r in rows])
            out[op] = {"latency_floor_us": M(floor, "us", src, None, what="median time of messages up to 16 KiB"),
                       "busbw_plateau_gbps": M(plat, "GB/s", src, None, what="median bus bandwidth of messages 16 MiB to 1 GiB"),
                       "fit": C(None, "", "t = latency + size / bandwidth fitted to all sizes (relative error)", latency_us=a * 1e6, algbw_gbps=B / 1e9),
                       "at_1gib_us": M(rows[-1]["us_median"], "us", src)}
        out["vs_published"] = {"h100_nvlink_over_bench_allreduce": C(N["published"]["h100_sxm"]["nvlink_gbps"] / 2 / out["all_reduce"]["busbw_plateau_gbps"]["value"], "x",
                                                                   "H100 NVLink 450 GB/s each way / the bench's all-reduce bus bandwidth"),
                               "b200_nvlink_over_bench_allreduce": C(N["published"]["b200"]["nvlink_gbps"] / 2 / out["all_reduce"]["busbw_plateau_gbps"]["value"], "x",
                                                                   "B200 NVLink 900 GB/s each way / the bench's all-reduce bus bandwidth")}
        N["nccl"] = out
    return N


def figdata(N):
    """The small data the shared figures draw (world_draw.js reads window.HWW_FIG)."""
    F = {}
    me, ro, mm = rj("memory"), rj("roofline"), rj("matmul")
    if me:
        F["sweep"] = [[r["mib"], round(r["gbps_median"])] for r in me["sweep"]]
        F["chase"] = [[c["kib"], round(c["ns_median"], 1)] for c in me["chase"]]
    if ro:
        F["roof_tensor"] = [[round(p["ai"], 2), round(p["tflops_median"], 2), p["m_rows"]] for p in ro["tensor"]["points"]]
        F["roof_cuda"] = [[round(p["ai"], 3), round(p["tflops_median"], 2), p["k_fma"]] for p in ro["cuda"]["points"]]
        tb = N["roofline"]["tensor_bf16"]
        F["roofs"] = {"tensor": [tb["compute_roof_tflops"]["value"], round(tb["memory_roof_gbps"]["value"])],
                      "cuda": [round(ro["cuda"]["compute_roof_tflops"], 1), round(ro["cuda"]["memory_roof_gbps"])]}
    if mm:
        F["matmul"] = {f: [[r["n"], round(r["tflops_median"], 1)] for r in mm["rows"] if r["format"] == f]
                       for f in ("fp32", "tf32", "bf16", "fp16", "fp16acc16", "fp8", "int8")}
    t = N.get("token_qwen0_5b")
    if t:
        d1 = t["decode"]["1"]
        F["ladder05"] = t["ladder_batch1_ms"]
        F["cats05"] = d1["by_category_ms"]
    t7 = N.get("token_qwen7b")
    if t7:
        F["ladder7b"] = t7["ladder_batch1_ms"]
    ds = N["published"]["bench_datasheet"]
    F["card"] = {"gpu": "RTX 5090", "sms": ds["sms"], "lanes": ds["cuda_cores"], "tensor_cores": ds["tensor_cores"],
                 "l2_mib": ds["l2_kib"] // 1024, "dram": "32 GiB GDDR7", "dram_gbps": ds["memory_bandwidth_gbps"],
                 "bf16_dense": ds["peak_dense_tflops"]["bf16_tensor_fp32_accumulate"], "boost_mhz": ds["boost_clock_mhz"],
                 "power_w": 600}
    if "memory" in N:
        F["card"]["dram_read_meas"] = round(N["memory"]["dram_read_gbps"]["value"])
    if mm:
        F["card"]["bf16_meas"] = round(N["matmul"]["bf16"]["8192"]["value"])
        F["card"]["bf16_meas_mhz"] = N["matmul"]["bf16"]["8192"]["sm_mhz"]
    return F


def dumps(N, F):
    return json.dumps(N, indent=1, ensure_ascii=False) + "\n", "window.HWW_FIG=" + json.dumps(F, separators=(",", ":")) + ";\n"


def main():
    N = build()
    a, f = dumps(N, figdata(N))
    open(os.path.join(HERE, "numbers.json"), "w").write(a)
    open(os.path.join(HERE, "figdata.js"), "w").write(f)
    print(f"wrote numbers.json ({len(a)} bytes) and figdata.js ({len(f)} bytes)")


if __name__ == "__main__":
    main()
