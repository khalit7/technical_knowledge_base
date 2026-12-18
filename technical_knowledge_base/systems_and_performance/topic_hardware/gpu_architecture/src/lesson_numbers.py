"""lesson_numbers.py: every number lesson 2's Reading tab quotes, computed from the world's numbers.json and published.json,
this page's own runs (runs/l2_*.json, from bench/m_inside.py and bench/sass_inflight.py) and the old page's sourced chip data
(out/expected.json, from recompute.py). Stdlib only; run by build.sh.

Writes out/lesson_numbers.json and parts/22_js_l2_data.js (window.L2). Every derived number shows its formula in the
"how" field. Measured numbers keep their clock (MHz), power (W) and repeat count beside them.
"""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "../../src/world")
NUM = json.load(open(os.path.join(WORLD, "numbers.json")))
PUB = json.load(open(os.path.join(WORLD, "published.json")))
RUN = lambda n: json.load(open(os.path.join(HERE, "runs", n + ".json")))


def r(x, d=1):
    q = Decimal(1).scaleb(-d) if d > 0 else Decimal(1)
    return float(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))


L = {}
# ---------------------------------------------------------------- the bench's counts (whitepaper Appendix A, torch)
DS = PUB["bench_datasheet"]
sms = NUM["bench"]["sm_count"]
assert sms == DS["sms"] == 170
lanes_sm, tc_sm = DS["cuda_cores_per_sm"], DS["tensor_cores_per_sm"]
boost = DS["boost_clock_mhz"]
L["bench"] = {"sms": sms, "sms_full": DS["full_gb202"]["sms"], "gpcs": DS["gpcs"], "tpcs": DS["tpcs"], "lanes_per_sm": lanes_sm,
              "lanes": sms * lanes_sm, "tc_per_sm": tc_sm, "tcs": sms * tc_sm, "boost_mhz": boost,
              "regs_kib_per_sm": 256, "l1_kib_per_sm": 128, "smem_max_kib_per_sm": 100, "warps_per_sm": 48, "warps_per_scheduler": 12,
              "regs_mib_total": r(sms * 256 / 1024, 1), "l2_mib": NUM["bench"]["l2_bytes"] // 2**20,
              "how": "whitepaper Appendix A: 170 SMs (11 GPCs, 85 TPCs) of GB202's 192, 128 FP32 lanes and 4 tensor cores per SM; "
                     "256 KiB registers and 128 KiB L1/shared per SM; 48 resident warps per SM (CUDA guide, compute capability 12.0)"}

# ---------------------------------------------------------------- per-clock rates and peaks rebuilt
pk = NUM["matmul"]["peak_dense_at_boost"]
per_clk = {}
for f, v in pk.items():
    per_clk[f] = v * 1e12 / (sms * boost * 1e6)
L["flops_per_clock_per_sm"] = {k: r(v, 1) for k, v in per_clk.items()}
L["flops_per_clock_per_sm_how"] = "datasheet dense peak / (170 SMs x 2,407 MHz): fp32 lanes 256 = 128 lanes x 2; bf16 and fp16 with FP32 accumulate 512; FP16 accumulate 1,024; fp8 row with FP32 accumulate 1,024; int8 2,048"
L["peak_rebuilt"] = {"fp32": r(sms * 256 * boost * 1e6 / 1e12, 1), "bf16": r(sms * 512 * boost * 1e6 / 1e12, 1),
                     "fp16acc16": r(sms * 1024 * boost * 1e6 / 1e12, 1),
                     "how": "170 x FLOPs per clock per SM x 2,407 MHz, in TFLOP/s"}
mm = NUM["matmul"]
meas = {}
for f in ("fp32", "tf32", "bf16", "fp16", "fp16acc16", "fp8", "int8"):
    e = mm[f]["8192"]
    meas[f] = {"tflops": e["value"], "mhz": e["sm_mhz"], "w": e["power_w"], "us": e["us"], "peak_at_clock": e["peak_at_clock"],
               "frac": r(e["fraction_of_peak_at_clock"], 3), "per_clk_sm": r(e["value"] * 1e12 / (sms * e["sm_mhz"] * 1e6), 1)}
L["matmul_8192"] = meas
L["matmul_8192_how"] = "world numbers.json matmul.<format>.8192 (5 repeats, median; clock and power over the timed window); per_clk_sm = TFLOP/s / (170 x measured clock)"
L["bf16_over_fp32"] = r(meas["bf16"]["tflops"] / meas["fp32"]["tflops"], 1)
L["sizes_bf16"] = {k: {"tflops": v["value"], "us": v["us"], "mhz": v["sm_mhz"], "w": v["power_w"]} for k, v in mm["bf16"].items()}
L["sizes_fp32"] = {k: {"tflops": v["value"], "us": v["us"], "mhz": v["sm_mhz"], "w": v["power_w"]} for k, v in mm["fp32"].items()}
fine = mm["bf16_fine_3840_4352"]
_fine = {x["n"]: x for x in json.load(open(os.path.join(WORLD, "runs/matmul.json")))["fine"]}
L["fine"] = {str(n): {"tflops": r(_fine[n]["tflops_median"], 1), "us": r(_fine[n]["us_median"], 1), "mhz": _fine[n]["telemetry"]["sm_mhz_median"],
                      "w": r(_fine[n]["telemetry"]["power_w_median"], 0)} for n in (4095, 4096)}
L["align"] = {"n4096": fine["n4096"]["value"], "unaligned_median": fine["unaligned_median"]["value"], "sizes": fine["unaligned_median"]["sizes"],
              "aligned_min": fine["aligned_min"]["value"], "aligned_max": fine["aligned_max"]["value"]}
# the lanes on pure FMAs (the world's fp32 lane roofline, k = 512 multiply-adds per element)
rl = json.load(open(os.path.join(WORLD, "runs/roofline.json")))
best = max(rl["cuda"]["points"], key=lambda p: p["tflops_median"])
L["lanes_fma"] = {"tflops": r(best["tflops_median"], 1), "mhz": best["telemetry"]["sm_mhz_median"], "w": r(best["telemetry"]["power_w_median"], 0),
                  "k": best["k_fma"], "peak_at_clock": r(sms * 256 * best["telemetry"]["sm_mhz_median"] * 1e6 / 1e12, 1)}
L["lanes_fma"]["frac"] = r(L["lanes_fma"]["tflops"] / L["lanes_fma"]["peak_at_clock"], 2)

# ---------------------------------------------------------------- tensor core: work per instruction
L["instr"] = {"ffma_fmas_per_warp_instr": 32, "mma_m16n8k16_fmas": 16 * 8 * 16,
              "ratio": 16 * 8 * 16 // 32, "tc_fma_per_clk_quadrant_bf16_fp32acc": 512 // 2 // 4,
              "clocks_per_mma": (16 * 8 * 16) // (512 // 2 // 4),
              "how": "an FFMA warp instruction: 32 lanes x 1 multiply-add; mma.sync m16n8k16: 16 x 8 x 16 = 2,048 multiply-adds; a quadrant's tensor "
                     "core at 512 FLOPs per clock per SM / 2 / 4 quadrants = 64 multiply-adds per clock, so one mma keeps it busy 32 clocks"}
fmas = 8192 ** 3
L["unit_of_work"] = {"fmas": fmas, "flops": 2 * fmas, "mma_instr": fmas // 2048, "ffma_warp_instr": fmas // 32}

# ---------------------------------------------------------------- what cuBLAS launches (profile)
prof = RUN("l2_profile")["rows"]
P = {}
for row in prof:
    key = f"{row['format']}_{row['n']}"
    name = row["kernel"]
    import re
    t = re.search(r"_(\d+)x(\d+)_(\d+)x(\d+)_", name) or re.search(r"_(\d+)x(\d+)_(\d+)x(\d+)", name)
    tile = None
    m = re.search(r"gemm(?:_relu)?_bf16_(\d+)x(\d+)_(\d+)x(\d+)|sgemm_(\d+)x(\d+)_(\d+)x(\d+)|gemm_bf16_(\d+)x(\d+)_(\d+)x(\d+)", name)
    m2 = re.search(r"gemm_bf16_(\d+)x(\d+)_nn", name)
    if m:
        g = [x for x in m.groups() if x]
        tile = {"rows": int(g[0]), "cols": int(g[1]), "k": int(g[2]), "stages": int(g[3])}
    elif m2:
        tile = {"rows": int(m2.group(1)), "cols": int(m2.group(2))}
    grid = row["grid"]
    blocks = grid[0] * grid[1] * grid[2]
    short = re.search(r"cutlass_\d+_\w+?_(?:nn|tn|nt)(?:_align\d+)?", name)
    P[key] = {"kernel": short.group(0) if short else name[:80], "grid": grid, "blocks": blocks, "threads": row["block"][0],
              "warps_per_block": row["block"][0] // 32, "regs": row["registers_per_thread"], "smem_kib": r(row["shared_memory_bytes"] / 1024, 1),
              "kernel_us": r(row["us"], 2), "tile": tile}
L["cublas"] = P
k8 = P["bf16_8192"]
tiles8 = (8192 // k8["tile"]["rows"]) * (8192 // k8["tile"]["cols"])
tiles4 = (4096 // P["bf16_4096"]["tile"]["rows"]) * (4096 // P["bf16_4096"]["tile"]["cols"])
# resident blocks per SM for the 8192 kernel: registers rounded to 8 per thread (256 per warp) and shared memory + 1 KiB reserve
regs_w = math.ceil(k8["regs"] * 32 / 256) * 256
by_regs = 65536 // (regs_w * k8["warps_per_block"])
by_smem = int(100 // (k8["smem_kib"] + 1))
res = min(by_regs, by_smem, 48 // k8["warps_per_block"], 24)
L["kernel_8192"] = {"tiles": tiles8, "blocks": k8["blocks"], "by_regs": by_regs, "by_smem": by_smem, "resident_blocks": res,
                    "resident_warps": res * k8["warps_per_block"], "occupancy": r(res * k8["warps_per_block"] / 48, 3),
                    "waves": r(tiles8 / (sms * res), 2), "waves_ceil": math.ceil(tiles8 / (sms * res)),
                    "wave_eff": r(tiles8 / (sms * res) / math.ceil(tiles8 / (sms * res)), 3),
                    "how": "tiles = (8192/128) x (8192/64); resident blocks per SM = min(registers: 65,536 / (154 rounded up to 160 x 32 x 4 warps), "
                           "shared memory: 100 KiB / (72 + 1 KiB), warps 48/4, blocks 24) = 1; waves = tiles / (170 x 1)"}
L["kernel_4096"] = {"tiles": tiles4, "waves": r(tiles4 / sms, 2), "waves_ceil": math.ceil(tiles4 / sms), "wave_eff": r(tiles4 / sms / math.ceil(tiles4 / sms), 3),
                    "frac": r([x for x in json.load(open(os.path.join(WORLD, "runs/matmul.json")))["fine"] if x["n"] == 4096][0]["fraction_of_peak_at_clock"], 3),
                    "frac_how": "the fine sweep's 4096 row (213.9 TFLOP/s at 2,767 MHz), the row the page quotes; the main sweep's 4096 row (215.1 at 2,865 MHz) is 0.863"}
k256 = P["bf16_256"]
L["small_256"] = {"blocks": k256["blocks"], "tile": k256["tile"], "kernel_us": k256["kernel_us"], "call_us": r(mm["bf16"]["256"]["us"], 1),
                  "flops": 2 * 256 ** 3, "sms_busy_frac": r(k256["blocks"] / sms, 2),
                  "math_us_per_block": r((2 * 256 ** 3 / k256["blocks"]) / (512 * mm["bf16"]["256"]["sm_mhz"] * 1e6) * 1e6, 2)}
L["unaligned_4095"] = {"kernel": P["bf16_4095"]["kernel"], "kernel_us": P["bf16_4095"]["kernel_us"], "aligned_kernel_us": P["bf16_4096"]["kernel_us"]}

# ---------------------------------------------------------------- waves: the fixed-tile Triton kernel
wv = RUN("l2_waves")
tri = [x for x in wv["rows"] if x["impl"] == "triton_fixed_tile"]
cub = [x for x in wv["rows"] if x["impl"] == "cublas"]
W1 = [x["us_median"] for x in tri if x["tiles"] <= sms]
per_wave = sum(W1) / len(W1)
L["waves"] = {"tile": wv["tile"], "kernel": wv["kernel"], "points": [[x["tiles"], r(x["us_median"], 1), r(x["tflops_median"], 1),
                                                                     x["telemetry"]["sm_mhz_median"], r(x["telemetry"]["power_w_median"], 0)] for x in tri],
              "cublas": [[x["tiles"], r(x["us_median"], 1), r(x["tflops_median"], 1)] for x in cub],
              "one_wave_us": r(per_wave, 1),
              "mhz_range": [min(x["telemetry"]["sm_mhz_median"] for x in tri), max(x["telemetry"]["sm_mhz_median"] for x in tri)],
              "w_range": [r(min(x["telemetry"]["power_w_from_energy"] for x in tri), 0), r(max(x["telemetry"]["power_w_from_energy"] for x in tri), 0)],  # energy counter: the driver samples lag
              "how": "(M x 4096) @ (4096 x 4096), one 128 x 128 output tile per block, 64 KiB shared memory each so one block per SM: a wave is 170 tiles"}
pt = {x["tiles"]: x for x in tri}
L["waves"]["t160"] = r(pt[160]["us_median"], 1)
L["waves"]["t192"] = r(pt[192]["us_median"], 1)
L["waves"]["t32"] = r(pt[32]["us_median"], 1)
L["waves"]["t480"] = r(pt[480]["us_median"], 1)
L["waves"]["t512"] = r(pt[512]["us_median"], 1)
L["waves"]["tf_480"] = r(pt[480]["tflops_median"], 1)
L["waves"]["tf_512"] = r(pt[512]["tflops_median"], 1)
L["waves"]["tf_32"] = r(pt[32]["tflops_median"], 1)
L["waves"]["tf_160"] = r(pt[160]["tflops_median"], 1)

# ---------------------------------------------------------------- latency hiding
mem = NUM["memory"]
lat_ns = mem["latency_ns"]["dram"]["value"] if isinstance(mem["latency_ns"].get("dram"), dict) else mem["latency_ns"]["dram"]
lat_cyc = mem["latency_cycles"]["dram"]["value"] if isinstance(mem["latency_cycles"].get("dram"), dict) else mem["latency_cycles"]["dram"]
bw = mem["dram_read_gbps"]["value"]
L["little"] = {"bw_gbps": bw, "lat_ns": lat_ns, "lat_cycles": lat_cyc, "bytes_in_flight": r(bw * lat_ns, 0),
               "per_sm": r(bw * lat_ns / sms, 0), "how": "bytes in flight = bandwidth x latency: 1,684 GB/s x 323 ns (world memory.json)"}
inf = RUN("l2_inflight")["rows"]
sass = RUN("l2_inflight_sass")["rows"]
loads = {x["U_in_source"]: x["loads_in_flight_per_thread"] for x in sass}
L["inflight"] = {"series": {}, "loads_per_thread": {str(k): v for k, v in loads.items()}}
for U in (1, 4):
    pts = [[x["warps"], r(x["gbps_median"], 1)] for x in inf if x["U"] == U]
    one = [x for x in inf if x["U"] == U and x["warps"] == 1][0]
    L["inflight"]["series"][str(U)] = {"points": pts, "loads_per_thread": loads[U], "bytes_per_warp": loads[U] * 16 * 32,
                                       "one_warp_gbps": r(one["gbps_median"], 1),
                                       "round_ns": r(loads[U] * 16 * 32 / one["gbps_median"], 0),
                                       "plateau": r(max(p[1] for p in pts), 0)}
L["inflight"]["mhz"] = [min(x["telemetry"]["sm_mhz_median"] for x in inf), max(x["telemetry"]["sm_mhz_median"] for x in inf)]
L["inflight"]["w"] = [r(min(x["telemetry"]["power_w_from_energy"] for x in inf), 0), r(max(x["telemetry"]["power_w_from_energy"] for x in inf), 0)]  # energy counter
gi = {(x["U"], x["warps"]): r(x["gbps_median"], 0) for x in inf}
L["inflight"]["at"] = {"u1_340": gi[(1, 340)], "u1_680": gi[(1, 680)], "u4_85": gi[(4, 85)], "u4_170": gi[(4, 170)], "u1_170": gi[(1, 170)]}


# ---------------------------------------------------------------- the scheduler stepper on the bench's latency
FRAMES = [100, 1100, 3000, 6000]


def hide_sim(W, nload, C, lat, T, S):
    """Same model as recompute.py's hide_sim (greedy then oldest; one issue per cycle; a warp issues nload independent loads,
    waits for all of them, then C arithmetic instructions)."""
    pc = [0] * W; ready_at = [0] * W; cur = 0; issued = 0; steady = 0; at = {}; first_busy_after_wait = None
    prog = ["L"] * nload + ["C"] * C
    for t in range(T):
        if t in FRAMES:
            at[t] = issued
        if ready_at[cur] > t:
            cands = [w for w in range(W) if ready_at[w] <= t]
            if not cands:
                continue
            cur = min(cands)
        w = cur; op = prog[pc[w]]; issued += 1
        if t >= S:
            steady += 1
        if op == "L":
            ready_at[w] = t + lat if pc[w] == nload - 1 else t + 1
        else:
            ready_at[w] = t + 1
        pc[w] = (pc[w] + 1) % len(prog)
    return {"W": W, "nload": nload, "C": C, "lat": lat, "T": T, "steady_from": S, "issued": issued,
            "util_steady": r(steady / (T - S), 4), "bound": r(min(1.0, W * (nload + C) / (nload + C + lat - 1)), 4),
            "issued_by": {**{str(k): v for k, v in at.items()}, str(T): issued}}


LAT = int(round(lat_cyc))
L["hide"] = [hide_sim(2, 1, 8, LAT, 6000, 3000), hide_sim(12, 1, 8, LAT, 6000, 3000), hide_sim(12, 16, 128, LAT, 6000, 3000)]

# ---------------------------------------------------------------- at scale (published; derived where said)
h = PUB["h100_sxm"]
L["h100"] = {"bf16": h["bf16_dense_tflops"], "bf16_sparse": h["bf16_sparse_tflops"], "fp32": h["fp32_tflops"], "sms": 132, "sms_full": 144,
             "fma_per_clk_sm": 2048, "clock_ghz": r(h["bf16_dense_tflops"] * 1e12 / (132 * 4096) / 1e9, 2),
             "tc_over_lanes": 4096 // 256, "bw_tbps": h["memory_bandwidth_tbps"], "warps_per_sm": 64,
             "how": "Hopper in depth: 2,048 dense FP16/BF16 multiply-adds per clock per SM (2x A100's 1,024); clock that reproduces 989.5 = 989.5e12 / (132 x 4,096)"}
L["mi300x"] = {"bf16": PUB["mi300x"]["bf16_dense_tflops"], "cus": 304, "flops_per_clk_cu": 2048, "clock_ghz": 2.1,
               "rebuilt": r(304 * 2048 * 2.1e9 / 1e12, 1)}
L["b200"] = {"bf16": PUB["b200"]["bf16_dense_tflops"], "sms": 148}
# Little's law on an H100: HBM 3.35 TB/s x 478.8 cycles at 1,755 MHz (Luo et al. Table IV, H800 PCIe as a stand-in)
L["h100_little"] = {"ns": r(478.8 / 1.755, 0), "bytes": r(3.35e12 * 478.8 / 1.755e9, -3) if False else int(round(3.35e12 * 478.8 / 1.755e9 / 1e4) * 1e4),
                    "how": "3.35 TB/s x (478.8 cycles / 1.755 GHz); latency from an H800 PCIe as a stand-in (Luo et al. 2024, Table IV)"}
# wave quantisation at scale (calculated): 4096 x 4096 output in 128 x 128 tiles on 132 SMs
L["h100_waves"] = {"tiles": (4096 // 128) ** 2, "waves": r((4096 // 128) ** 2 / 132, 2), "waves_ceil": math.ceil((4096 // 128) ** 2 / 132)}

os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
# review round 3: the inflight run with 4 loads per thread at 340 to 680 warps (src/bench/m_inside.py sweep)
_sw = json.load(open(os.path.join(HERE, "runs/l2_inflight_sweep.json")))["rows"]
L["inflight"]["sweep"] = [[x["warps"], r(x["gbps_median"], 1)] for x in _sw]
L["inflight"]["sweep_round_ns"] = {str(x["warps"]): r(x["warps"] * 2048 / (x["gbps_median"] * 1e9) * 1e9, 0) for x in _sw}
# the 256 call is 4.4 us: NVML's sampled power and clock lag; the energy counter's average over the timed loop is the power it drew
_r256 = [x for x in json.load(open(os.path.join(WORLD, "runs/matmul.json")))["rows"] if x["n"] == 256 and x["format"] == "bf16"][0]
L["small_256"]["w_energy"] = r(_r256["energy"]["avg_w"], 1)
L["small_256"]["w_nvml_lagging"] = _r256["telemetry"]["power_w_median"]
json.dump(L, open(os.path.join(HERE, "out/lesson_numbers.json"), "w"), indent=1)
open(os.path.join(HERE, "parts/22_js_l2_data.js"), "w").write(
    "// written by src/lesson_numbers.py from the world's numbers.json and this page's runs; do not edit by hand\nwindow.L2=" +
    json.dumps(L, separators=(",", ":")) + ";\n")
if __name__ == "__main__":
    import sys
    if "-v" in sys.argv:
        print(json.dumps({k: v for k, v in L.items() if k not in ("waves", "inflight", "hide")}, indent=1))
        print(json.dumps(L["hide"]), json.dumps(L["inflight"]["series"]["1"]["round_ns"]), json.dumps(L["inflight"]["series"]["4"]["round_ns"]))
